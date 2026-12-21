
from sqlalchemy import Column, String, Integer, DateTime, Text, Float
from sqlalchemy.sql import func

from app.core.database import Base


class Document(Base):

    __tablename__ = "documents"

    document_id = Column(
        String(36),
        primary_key=True,
        index=True
    )

    filename = Column(
        String(255),
        nullable=False
    )

    storage_path = Column(
        String(500),
        nullable=False
    )

    file_size = Column(
        Integer,
        nullable=False
    )

    content_type = Column(
        String(100),
        nullable=False
    )

    status = Column(
        String(50),
        nullable=False,
        default="uploaded"
    )

    uploaded_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    extracted_text = Column(
        Text,
        nullable=True
    )

    page_count = Column(
        Integer,
        nullable=True
    )

    processed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    # AI document classification fields

    document_type = Column(
        String(100),
        nullable=True
    )

    classification_confidence = Column(
        Float,
        nullable=True
    )

    classification_reason = Column(
        Text,
        nullable=True
    )

    classification_status = Column(
        String(30),
        nullable=False,
        default="pending"
    )

    classified_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

