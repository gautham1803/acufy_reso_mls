#!/usr/bin/env python3
"""Seed database with demo data using SQLAlchemy models."""
import asyncio
import sys
sys.path.insert(0, '/app')

from app.core.db import engine, AsyncSession, Base
from app.models import Contact, Account, Deal, Product, Activity, AgentApproval, ApprovalActionType, ApprovalStatus
from sqlalchemy import select
import uuid
from datetime import datetime, timedelta


async def create_all_tables():
    """Create all tables from models."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Tables created/verified")


async def seed_db():
    """Seed database with demo data."""
    # Note: Tables should already exist from migrations
    # await create_all_tables()
    
    async with AsyncSession(engine) as session:
        print("\n🌱 Seeding database with demo data...\n")
        
        # Seed accounts
        account_ids = []
        accounts_data = [
            {"name": "Acme Corp", "industry": "Manufacturing", "website": "acme.com", "annual_revenue": 50000000, "employee_count": 500},
            {"name": "TechFlow Inc", "industry": "Software", "website": "techflow.io", "annual_revenue": 25000000, "employee_count": 150},
            {"name": "Global Solutions Ltd", "industry": "Consulting", "website": "global-solutions.com", "annual_revenue": 100000000, "employee_count": 1000},
        ]
        
        for data in accounts_data:
            stmt = select(Account).where(Account.name == data["name"])
            existing = await session.scalar(stmt)
            if not existing:
                acc = Account(
                    id=uuid.uuid4(),
                    name=data["name"],
                    industry=data["industry"],
                    website=data["website"],
                    annual_revenue=data["annual_revenue"],
                    employee_count=data["employee_count"],
                )
                session.add(acc)
                account_ids.append(acc.id)
            else:
                account_ids.append(existing.id)
        
        await session.commit()
        print("✅ Seeded 3 accounts")
        
        # Seed contacts
        contact_ids = []
        contacts_data = [
            {"first_name": "John", "last_name": "Doe", "email": "john.doe@acme.com", "phone": "+1-555-0101", "title": "VP Sales", "stage": "qualified", "lead_score": 85},
            {"first_name": "Jane", "last_name": "Smith", "email": "jane.smith@techflow.io", "phone": "+1-555-0102", "title": "CTO", "stage": "proposal", "lead_score": 90},
            {"first_name": "Bob", "last_name": "Johnson", "email": "bob.johnson@global.com", "phone": "+1-555-0103", "title": "CFO", "stage": "new", "lead_score": 60},
            {"first_name": "Alice", "last_name": "Williams", "email": "alice.williams@acme.com", "phone": "+1-555-0104", "title": "Director of Ops", "stage": "qualifying", "lead_score": 75},
        ]
        
        for data in contacts_data:
            stmt = select(Contact).where(Contact.email == data["email"])
            existing = await session.scalar(stmt)
            if not existing:
                cont = Contact(
                    id=uuid.uuid4(),
                    first_name=data["first_name"],
                    last_name=data["last_name"],
                    email=data["email"],
                    phone=data["phone"],
                    title=data["title"],
                    stage=data["stage"],
                    lead_score=data["lead_score"],
                )
                session.add(cont)
                contact_ids.append(cont.id)
            else:
                contact_ids.append(existing.id)
        
        await session.commit()
        print("✅ Seeded 4 contacts")
        
        # Seed deals
        deals_data = [
            {"title": "Enterprise Platform License", "amount": 250000, "stage": "proposal", "probability": 70},
            {"title": "Implementation Services", "amount": 75000, "stage": "negotiation", "probability": 50},
            {"title": "Support & Maintenance", "amount": 50000, "stage": "won", "probability": 100},
            {"title": "Training Program", "amount": 30000, "stage": "qualified", "probability": 60},
        ]
        
        for i, data in enumerate(deals_data):
            stmt = select(Deal).where(Deal.title == data["title"])
            existing = await session.scalar(stmt)
            if not existing:
                deal = Deal(
                    id=uuid.uuid4(),
                    title=data["title"],
                    amount=data["amount"],
                    stage=data["stage"],
                    probability=data["probability"],
                    account_id=account_ids[i % len(account_ids)] if account_ids else None,
                )
                session.add(deal)
        
        await session.commit()
        print("✅ Seeded 4 deals")
        
        # Seed products
        products_data = [
            {"name": "CRM Pro", "description": "Full-featured CRM platform", "category": "Software", "price": 99000, "sku": "CRM-PRO-2024"},
            {"name": "Implementation", "description": "Professional services package", "category": "Services", "price": 75000, "sku": "IMPL-SVC-2024"},
            {"name": "Premium Support", "description": "24/7 support with dedicated engineer", "category": "Support", "price": 50000, "sku": "SUPP-PREM-2024"},
            {"name": "Training Package", "description": "On-site or remote training", "category": "Services", "price": 30000, "sku": "TRAIN-PKG-2024"},
            {"name": "API License", "description": "Additional API calls and integrations", "category": "Software", "price": 25000, "sku": "API-LIC-2024"},
        ]
        
        for data in products_data:
            stmt = select(Product).where(Product.sku == data["sku"])
            existing = await session.scalar(stmt)
            if not existing:
                prod = Product(
                    id=uuid.uuid4(),
                    name=data["name"],
                    description=data["description"],
                    category=data["category"],
                    price=data["price"],
                    sku=data["sku"],
                )
                session.add(prod)
        
        await session.commit()
        print("✅ Seeded 5 products")
        
        # Seed activities
        activities_data = [
            {"type": "call", "title": "Discovery Call", "description": "Initial conversation about needs", "status": "completed"},
            {"type": "email", "title": "Proposal Sent", "description": "Emailed proposal for review", "status": "completed"},
            {"type": "meeting", "title": "Demo Session", "description": "Product demo with stakeholders", "status": "scheduled"},
            {"type": "task", "title": "Follow-up Call", "description": "Check in on proposal feedback", "status": "pending"},
        ]
        
        for i, data in enumerate(activities_data):
            activity = Activity(
                id=uuid.uuid4(),
                type=data["type"],
                title=data["title"],
                description=data["description"],
                status=data["status"],
                contact_id=contact_ids[i % len(contact_ids)] if contact_ids else None,
            )
            session.add(activity)
        
        await session.commit()
        print("✅ Seeded 4 activities")
        
        # Seed approvals
        approvals_data = [
            {"action_type": ApprovalActionType.large_discount, "description": "Request for 20% discount on enterprise deal", "status": ApprovalStatus.pending},
            {"action_type": ApprovalActionType.contract_modification, "description": "Extended payment terms (Net 60 instead of Net 30)", "status": ApprovalStatus.approved},
            {"action_type": ApprovalActionType.special_pricing, "description": "Custom pricing for multi-year commitment", "status": ApprovalStatus.pending},
        ]
        
        for data in approvals_data:
            approval = AgentApproval(
                id=uuid.uuid4(),
                action_type=data["action_type"],
                description=data["description"],
                status=data["status"],
            )
            session.add(approval)
        
        await session.commit()
        print("✅ Seeded 3 approvals")
        
        print("\n✅ Database seeding complete!")


if __name__ == "__main__":
    asyncio.run(seed_db())
