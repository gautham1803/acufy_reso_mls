"""Background task definitions for arq."""
import asyncio
import logging
from typing import List

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.config import settings
from app.models.property import Property
from app.models.listing_embeddings import ListingEmbeddings
from app.services.embedding import embed_listing, embed_texts_batch, build_listing_text

logger = logging.getLogger(__name__)

BATCH_SIZE = 50


async def _get_app_db(ctx) -> AsyncSession:
    """Get application database session from worker context."""
    engine = ctx.get("app_engine")
    if engine is None:
        engine = create_async_engine(settings.app_database_url, echo=False)
        ctx["app_engine"] = engine
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    return session_factory()


async def _get_mls_db(ctx) -> AsyncSession:
    """Get MLS database session from worker context."""
    engine = ctx.get("mls_engine")
    if engine is None:
        engine = create_async_engine(settings.mls_database_url, echo=False)
        ctx["mls_engine"] = engine
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    return session_factory()


async def embed_all_listings(ctx):
    """
    Embed all listings that don't have embeddings yet.
    Runs in batches with rate-limiting.
    """
    logger.info("Starting embed_all_listings task")

    mls_db = await _get_mls_db(ctx)
    app_db = await _get_app_db(ctx)

    try:
        # Get IDs of listings already embedded
        embedded_ids_result = await app_db.execute(
            select(ListingEmbeddings.listing_id)
        )
        embedded_ids = set(row[0] for row in embedded_ids_result.all())

        # Get total count of listings to embed
        count_result = await mls_db.execute(
            select(func.count(Property.id)).where(Property.id.notin_(embedded_ids))
        )
        total = count_result.scalar() or 0
        logger.info(f"Found {total} listings to embed")

        offset = 0
        embedded_count = 0

        while True:
            # Fetch a batch of unembedded listings
            result = await mls_db.execute(
                select(Property)
                .where(Property.id.notin_(embedded_ids))
                .order_by(Property.id)
                .offset(offset)
                .limit(BATCH_SIZE)
            )
            batch = result.scalars().all()

            if not batch:
                break

            # Build text representations for the batch
            texts = [build_listing_text(listing) for listing in batch]
            valid_items = [(listing, text) for listing, text in zip(batch, texts) if text.strip()]

            if valid_items:
                try:
                    # Get embeddings for the batch
                    batch_texts = [text for _, text in valid_items]
                    embeddings = await embed_texts_batch(batch_texts)

                    # Store embeddings
                    for (listing, _), embedding in zip(valid_items, embeddings):
                        app_db.add(
                            ListingEmbeddings(
                                listing_id=listing.id,
                                embedding=embedding,
                            )
                        )

                    await app_db.commit()
                    embedded_count += len(valid_items)
                    logger.info(f"Embedded {embedded_count}/{total} listings")

                except Exception as e:
                    logger.error(f"Batch embedding failed: {e}")
                    await app_db.rollback()

            offset += BATCH_SIZE
            # Brief pause between batches to respect rate limits
            await asyncio.sleep(0.5)

        logger.info(f"embed_all_listings complete. Embedded {embedded_count} listings.")
        return {"embedded": embedded_count, "total": total}

    finally:
        await mls_db.close()
        await app_db.close()


async def embed_single_listing(ctx, listing_id: int):
    """Embed a single listing by ID."""
    mls_db = await _get_mls_db(ctx)
    app_db = await _get_app_db(ctx)

    try:
        # Get the listing from MLS db
        result = await mls_db.execute(
            select(Property).where(Property.id == listing_id)
        )
        listing = result.scalars().first()

        if not listing:
            logger.warning(f"Listing {listing_id} not found")
            return {"success": False, "reason": "not_found"}

        embedding = await embed_listing(listing_id, listing)
        if embedding is None:
            return {"success": False, "reason": "embedding_failed"}

        # Upsert embedding
        existing = await app_db.execute(
            select(ListingEmbeddings).where(ListingEmbeddings.listing_id == listing_id)
        )
        existing_record = existing.scalars().first()

        if existing_record:
            existing_record.embedding = embedding
        else:
            app_db.add(ListingEmbeddings(listing_id=listing_id, embedding=embedding))

        await app_db.commit()
        return {"success": True, "listing_id": listing_id}

    except Exception as e:
        logger.error(f"Failed to embed listing {listing_id}: {e}")
        await app_db.rollback()
        return {"success": False, "reason": str(e)}
    finally:
        await mls_db.close()
        await app_db.close()


async def update_user_preference_vectors(ctx, user_id: int):
    """
    Update user preference vector based on their activity history.

    Aggregates embedding vectors from viewed/favorited listings
    and stores the mean vector as the user's preference profile.
    """
    from app.models.user_activity import UserActivity
    from app.models.user_preference_vectors import UserPreferenceVectors
    import json

    app_db = await _get_app_db(ctx)

    try:
        # Get recent activity (views + favorites) with embeddings
        result = await app_db.execute(
            select(UserActivity.listing_id, UserActivity.event_type)
            .where(
                UserActivity.user_id == user_id,
                UserActivity.event_type.in_(["view", "favorite", "save_search"]),
                UserActivity.listing_id.isnot(None),
            )
            .order_by(UserActivity.created_at.desc())
            .limit(100)
        )
        activities = result.all()

        if not activities:
            logger.info(f"No activity for user {user_id}, skipping preference update")
            return {"updated": False, "reason": "no_activity"}

        # Get embeddings for the interacted listings
        listing_ids = list(set(row[0] for row in activities))
        embeddings_result = await app_db.execute(
            select(ListingEmbeddings.embedding)
            .where(ListingEmbeddings.listing_id.in_(listing_ids))
        )
        embeddings = [row[0] for row in embeddings_result.all() if row[0]]

        if not embeddings:
            return {"updated": False, "reason": "no_embeddings"}

        # Compute mean vector across all embeddings
        n = len(embeddings)
        dims = len(embeddings[0])
        mean_vector = [
            sum(embeddings[i][d] for i in range(n)) / n
            for d in range(dims)
        ]

        # Upsert user preference vector
        existing = await app_db.execute(
            select(UserPreferenceVectors).where(
                UserPreferenceVectors.user_id == user_id
            )
        )
        existing_record = existing.scalars().first()

        if existing_record:
            existing_record.preference_vector = mean_vector
        else:
            from app.models.user_preference_vectors import UserPreferenceVectors
            app_db.add(UserPreferenceVectors(user_id=user_id, preference_vector=mean_vector))

        await app_db.commit()
        logger.info(f"Updated preference vector for user {user_id} from {n} listings")
        return {"updated": True, "user_id": user_id, "listings_used": n}

    except Exception as e:
        logger.error(f"Failed to update preference vector for user {user_id}: {e}")
        await app_db.rollback()
        return {"updated": False, "reason": str(e)}
    finally:
        await app_db.close()


def _parse_redis_settings(url: str):
    from arq.connections import RedisSettings
    # url format: redis://host:port[/db]
    url = url.replace("redis://", "")
    host_port, *rest = url.split("/")
    host, *port_part = host_port.split(":")
    port = int(port_part[0]) if port_part else 6379
    database = int(rest[0]) if rest else 0
    return RedisSettings(host=host, port=port, database=database)


class WorkerSettings:
    """arq worker configuration."""
    redis_settings = _parse_redis_settings(settings.redis_url)
    functions = [embed_all_listings, embed_single_listing, update_user_preference_vectors]
    on_startup = None
    on_shutdown = None
