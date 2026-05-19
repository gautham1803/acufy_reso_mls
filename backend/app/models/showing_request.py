from sqlalchemy import Column, Integer, String, DateTime, ARRAY, func
from sqlalchemy.orm import relationship

from app.database import MLSBase


class ShowingRequest(MLSBase):
    __tablename__ = "showing_request"

    id = Column(Integer, primary_key=True)
    mls_id = Column(Integer, nullable=False)

    # Showing identification
    showing_id = Column(String, nullable=True)
    showing_key = Column(String, nullable=True)
    showing_request_id = Column(String, nullable=True)
    showing_request_key = Column(String, nullable=True)

    # Agent and requestor
    showing_agent_key = Column(String, nullable=True)
    showing_agent_mls_id = Column(String, nullable=True)
    showing_requestor = Column(ARRAY(String), nullable=True)

    # Showing details
    showing_request_type = Column(ARRAY(String), nullable=True)  # "Appointment", "Open House", etc.
    showing_method_request = Column(ARRAY(String), nullable=True)  # "In Person", "Virtual", etc.
    showing_request_duration = Column(String, nullable=True)

    # Dates and times
    showing_requested_date = Column(DateTime(timezone=True), nullable=True)
    showing_requested_timestamp = Column(DateTime(timezone=True), nullable=True)
    showing_request_date = Column(DateTime(timezone=True), nullable=True)
    showing_request_start_time = Column(DateTime(timezone=True), nullable=True)
    showing_request_end_time = Column(DateTime(timezone=True), nullable=True)

    # Notes
    showing_request_notes = Column(String, nullable=True)

    # Audit
    modification_timestamp = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=True)

    def __repr__(self) -> str:
        return f"<ShowingRequest(id={self.id}, showing_id='{self.showing_id}', date='{self.showing_request_date}')>"
