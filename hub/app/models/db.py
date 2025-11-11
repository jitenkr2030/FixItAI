from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

Base = declarative_base()

class Agent(Base):
    __tablename__ = "agents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(String, unique=True, index=True, nullable=False)
    os_type = Column(String, nullable=False)
    os_version = Column(String, nullable=False)
    status = Column(String, default="offline")
    last_seen = Column(DateTime, default=datetime.utcnow)
    capabilities = Column(JSON)
    version = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class FixExecution(Base):
    __tablename__ = "fix_executions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    execution_id = Column(String, unique=True, index=True, nullable=False)
    agent_id = Column(String, nullable=False)
    fix_id = Column(String, nullable=False)
    status = Column(String, default="pending")
    parameters = Column(JSON)
    progress = Column(Float, default=0.0)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime)
    error_message = Column(Text)
    rollback_available = Column(Boolean, default=False)
    rollback_time = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

class Diagnosis(Base):
    __tablename__ = "diagnoses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    diagnosis_id = Column(String, unique=True, index=True, nullable=False)
    agent_id = Column(String, nullable=False)
    issue_description = Column(Text, nullable=False)
    system_info = Column(JSON)
    screenshot_path = Column(String)
    analysis_result = Column(JSON)
    confidence = Column(Float)
    category = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class FixPackage(Base):
    __tablename__ = "fix_packages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    fix_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    category = Column(String, nullable=False)
    risk_level = Column(String, nullable=False)
    platforms = Column(JSON)
    steps = Column(JSON)
    rollback_steps = Column(JSON)
    version = Column(String)
    signature = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime, nullable=False)
    event_type = Column(String, nullable=False)
    user_id = Column(String)
    source_ip = Column(String)
    details = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)