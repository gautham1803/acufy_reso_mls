#!/usr/bin/env python3
"""
Database introspection script to map schema and generate db_schema_report.md
"""
import asyncio
import sys
from datetime import datetime

from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import create_async_engine

# Load env vars
import os
from dotenv import load_dotenv

load_dotenv()

db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_name = os.getenv("DB_NAME")
db_username = os.getenv("DB_USERNAME")
db_password = os.getenv("DB_PASSWORD")

database_url = f"postgresql+asyncpg://{db_username}:{db_password}@{db_host}:{db_port}/{db_name}"


async def introspect_database():
    """Connect to database and introspect schema."""
    engine = create_async_engine(database_url, echo=False)

    report_lines = [
        "# Database Schema Report",
        "",
        f"Generated: {datetime.now().isoformat()}",
        f"Database: {db_name}@{db_host}:{db_port}",
        "",
        "---",
        "",
    ]

    try:
        # Test connection
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT version()"))
            version = result.scalar()
            report_lines.append(f"## PostgreSQL Version\n\n{version}\n\n---\n")

        # 1. List all tables
        report_lines.append("## 1. Tables\n\n")
        async with engine.begin() as conn:
            result = await conn.execute(text("""
                SELECT table_name, table_type
                FROM information_schema.tables
                WHERE table_schema = 'public'
                ORDER BY table_name
            """))
            rows = result.fetchall()
            if rows:
                report_lines.append("| Table Name | Type |\n|---|---|\n")
                for row in rows:
                    report_lines.append(f"| {row[0]} | {row[1]} |\n")
            else:
                report_lines.append("*No tables found*\n")
            report_lines.append("\n---\n\n")

        # 2. Full column inventory
        report_lines.append("## 2. Columns\n\n")
        async with engine.begin() as conn:
            result = await conn.execute(text("""
                SELECT
                  t.table_name,
                  c.column_name,
                  c.data_type,
                  c.character_maximum_length,
                  c.is_nullable,
                  c.column_default,
                  c.udt_name
                FROM information_schema.tables t
                JOIN information_schema.columns c ON t.table_name = c.table_name
                WHERE t.table_schema = 'public'
                ORDER BY t.table_name, c.ordinal_position
            """))
            rows = result.fetchall()
            if rows:
                report_lines.append("| Table | Column | Type | Max Len | Nullable | Default | UDT |\n")
                report_lines.append("|---|---|---|---|---|---|---|\n")
                for row in rows:
                    table, col, dtype, max_len, nullable, default, udt = row
                    max_len_str = str(max_len) if max_len else ""
                    default_str = str(default) if default else ""
                    report_lines.append(
                        f"| {table} | {col} | {dtype} | {max_len_str} | {nullable} | {default_str} | {udt} |\n"
                    )
            else:
                report_lines.append("*No columns found*\n")
            report_lines.append("\n---\n\n")

        # 3. Indexes
        report_lines.append("## 3. Indexes\n\n")
        async with engine.begin() as conn:
            result = await conn.execute(text("""
                SELECT
                  indexname,
                  tablename,
                  indexdef
                FROM pg_indexes
                WHERE schemaname = 'public'
                ORDER BY tablename, indexname
            """))
            rows = result.fetchall()
            if rows:
                report_lines.append("| Index Name | Table | Definition |\n|---|---|---|\n")
                for row in rows:
                    report_lines.append(f"| {row[0]} | {row[1]} | `{row[2]}` |\n")
            else:
                report_lines.append("*No indexes found*\n")
            report_lines.append("\n---\n\n")

        # 4. Foreign keys
        report_lines.append("## 4. Foreign Keys\n\n")
        async with engine.begin() as conn:
            result = await conn.execute(text("""
                SELECT
                  tc.table_name,
                  kcu.column_name,
                  ccu.table_name AS foreign_table,
                  ccu.column_name AS foreign_column
                FROM information_schema.table_constraints tc
                JOIN information_schema.key_column_usage kcu ON tc.constraint_name = kcu.constraint_name
                JOIN information_schema.constraint_column_usage ccu ON ccu.constraint_name = tc.constraint_name
                WHERE tc.constraint_type = 'FOREIGN KEY'
            """))
            rows = result.fetchall()
            if rows:
                report_lines.append("| Table | Column | References | Foreign Column |\n|---|---|---|---|\n")
                for row in rows:
                    report_lines.append(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} |\n")
            else:
                report_lines.append("*No foreign keys found*\n")
            report_lines.append("\n---\n\n")

        # 5. pgvector/embedding columns
        report_lines.append("## 5. Vector & Embedding Columns\n\n")
        async with engine.begin() as conn:
            result = await conn.execute(text("""
                SELECT table_name, column_name, udt_name
                FROM information_schema.columns
                WHERE udt_name IN ('vector','halfvec','sparsevec')
                   OR column_name LIKE '%embed%'
                   OR column_name LIKE '%vector%'
            """))
            rows = result.fetchall()
            if rows:
                report_lines.append("| Table | Column | Type |\n|---|---|---|\n")
                for row in rows:
                    report_lines.append(f"| {row[0]} | {row[1]} | {row[2]} |\n")
            else:
                report_lines.append("*No vector/embedding columns found yet*\n")
            report_lines.append("\n---\n\n")

        # 6. Row counts
        report_lines.append("## 6. Row Counts\n\n")
        async with engine.begin() as conn:
            result = await conn.execute(text("""
                SELECT relname AS table_name, n_live_tup AS row_count
                FROM pg_stat_user_tables
                ORDER BY n_live_tup DESC
            """))
            rows = result.fetchall()
            if rows:
                report_lines.append("| Table | Row Count |\n|---|---|\n")
                for row in rows:
                    report_lines.append(f"| {row[0]} | {row[1]:,} |\n")
            else:
                report_lines.append("*No tables with stats found*\n")

        report = "".join(report_lines)

        # Write report to file
        with open("db_schema_report.md", "w") as f:
            f.write(report)

        print("✅ Database introspection complete!")
        print("📄 Report written to: db_schema_report.md")
        print("\n" + "=" * 60)
        print(report[:500] + "\n...(see db_schema_report.md for full output)")

    except Exception as e:
        print(f"❌ Error connecting to database: {e}", file=sys.stderr)
        print(f"   Database URL: {database_url}", file=sys.stderr)
        sys.exit(1)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(introspect_database())
