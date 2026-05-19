"""ORM models package — imports all models so Alembic can discover them."""
from app.models.account import Account
from app.models.activity import Activity, ActivityType
from app.models.agent import (
    AgentApproval,
    AgentRun,
    AgentRunStatus,
    AgentTask,
    AgentTaskStatus,
    ApprovalActionType,
    ApprovalStatus,
)
from app.models.audit import AuditLog
from app.models.compliance import ComplianceCheck, ComplianceResult
from app.models.consent import ConsentAction, ConsentRecord, ConsentType
from app.models.contact import Contact, ContactStage
from app.models.custom_field import CustomField, CustomFieldEntityType, CustomFieldType
from app.models.deal import Deal, DealContactAssociation, DealContactRole, DealLineItem, DealStage
from app.models.document import Document
from app.models.memory import MemoryChunk
from app.models.product import Product
from app.models.property import Property, PropertyStatus
from app.models.task import Task, TaskPriority
from app.models.team import Team
from app.models.user import CalendarProviderEnum, User, UserCalendarIntegration, UserRole

__all__ = [
    # Team
    "Team",
    # User
    "User",
    "UserRole",
    "UserCalendarIntegration",
    "CalendarProviderEnum",
    # CRM
    "Account",
    "Contact",
    "ContactStage",
    "Product",
    "DealStage",
    "Deal",
    "DealContactAssociation",
    "DealContactRole",
    "DealLineItem",
    # Activity & Task
    "Activity",
    "ActivityType",
    "Task",
    "TaskPriority",
    # Document
    "Document",
    # Consent
    "ConsentRecord",
    "ConsentType",
    "ConsentAction",
    # Agent
    "AgentRun",
    "AgentRunStatus",
    "AgentTask",
    "AgentTaskStatus",
    "AgentApproval",
    "ApprovalActionType",
    "ApprovalStatus",
    # Memory
    "MemoryChunk",
    # Audit
    "AuditLog",
    # Compliance
    "ComplianceCheck",
    "ComplianceResult",
    # Custom fields
    "CustomField",
    "CustomFieldEntityType",
    "CustomFieldType",
    # Property
    "Property",
    "PropertyStatus",
]

