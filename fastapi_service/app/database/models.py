from sqlalchemy import Column, Integer, String, Text, DateTime, UniqueConstraint,Boolean,ForeignKey
from sqlalchemy.sql import func
from app.database.base import Base

#this class represent a mysql tabel


class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    # Django authenticated user's ID
    user_id = Column(
        Integer,
        nullable=True,
        index=True
    )

    disease = Column(
        String(255),
        nullable=True
    )

    medicine = Column(
        String(255),
        nullable=True
    )

    review = Column(
        Text,
        nullable=False
    )

    cleaned_review = Column(
        Text,
        nullable=True
    )

    prediction = Column(
        String(100),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    human_assessment = Column(
    String(100),
    nullable=True
    )

    assessment_notes = Column(
        Text,
        nullable=True
    )

    assessed_by = Column(
        Integer,
        nullable=True
    )
    assessed_by_name = Column(
        String(255),
         nullable=True)

    assessed_at = Column(
        DateTime,
        nullable=True
    )



#to store medicine data
class MedicineNames(Base):
    __tablename__="medicine_names"

    __table_args__=(
        UniqueConstraint(
            "source",
            "external_id",
            name="uq_medicine_source_external_id"
            ),
        )
    id = Column(
            Integer,
            primary_key=True,
            index=True,
            autoincrement=True
        )
    medicine_name = Column(
            String(255),
            nullable=False,
            index=True
        )

    generic_name = Column(
            String(255),
            nullable=True
        )

    aliases = Column(
            Text,
            nullable=True
        )
    external_id = Column(
            String(100),
            nullable=True
        )
    
    source = Column(
            String(100),
            nullable=False,
            default="manual"
        )
    manufacturer=Column(
        String(255),
        nullable=True
        )
    dosage_form=Column(String(100),nullable=True)
    is_active = Column(
            Boolean,
            default=True,
            nullable=False
        )
    
    created_at = Column(
            DateTime(timezone=True),
            server_default=func.now()
        )

#table to store symptoms
class SymptomNames(Base):
    __tablename__ = "symptom_names"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    symptom_name = Column(String(255), nullable=False, unique=True, index=True)

    aliases = Column(Text, nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    


# Table to store entities extracted from each review
class ExtractedEntity(Base):
    __tablename__ = "extracted_entities"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    # The review this entity was extracted from
    review_id = Column(
        Integer,
        ForeignKey("prediction_history.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    entity_text = Column(
        String(255),
        nullable=False
    )

    entity_label = Column(
        String(100),
        nullable=False
    )

    context = Column(
        String(50),
        nullable=False,
        default="not_applicable"
    )

    start = Column(Integer, nullable=False)
    end = Column(Integer, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )



# User table for FastAPI authentication
class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    username = Column(
        String(150),
        nullable=False,
        unique=True
    )

    email = Column(
        String(254),
        nullable=False,
        unique=True
    )

    password = Column(
        String(255),
        nullable=False
    )

    first_name = Column(
        String(150),
        nullable=False,
        default=""
    )

    last_name = Column(
        String(150),
        nullable=False,
        default=""
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    is_staff = Column(
        Boolean,
        default=False,
        nullable=False
    )

    is_superuser = Column(
        Boolean,
        default=False,
        nullable=False
    )

    date_joined = Column(
        DateTime,
        nullable=False
    )
