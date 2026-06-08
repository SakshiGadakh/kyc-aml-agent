from sqlalchemy import create_engine, Column, String, Float, JSON, DateTime
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

ENGINE = create_engine("sqlite:///kyc.db", echo=False)
Base = declarative_base()

class CaseDB(Base):
    __tablename__ = "cases"

    case_id = Column(String, primary_key=True)
    application_id = Column(String, nullable=False)
    status = Column(String, default="CREATED")
    application_data = Column(JSON, nullable=True)
    identity_check = Column(JSON, nullable=True)
    screening_hits = Column(JSON, nullable=True)
    hit_verdicts = Column(JSON, nullable=True)
    risk_assessment = Column(JSON, nullable=True)
    narrative = Column(String, nullable=True)
    disposition = Column(String, nullable=True)
    human_decision = Column(String, nullable=True)
    human_notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

Base.metadata.create_all(ENGINE)

SessionLocal = sessionmaker(bind=ENGINE)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()