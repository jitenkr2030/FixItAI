from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID

class AgentBase(BaseModel):
    agent_id: str = Field(..., description="Unique identifier for the agent")
    os_type: str = Field(..., description="Operating system type")
    os_version: str = Field(..., description="Operating system version")
    capabilities: List[str] = Field(default_factory=list)
    version: Optional[str] = Field(None, description="Agent version")

class AgentCreate(AgentBase):
    pass

class AgentUpdate(BaseModel):
    status: Optional[str] = None
    last_seen: Optional[datetime] = None
    capabilities: Optional[List[str]] = None

class AgentResponse(AgentBase):
    id: UUID
    status: str
    last_seen: datetime
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class FixExecutionRequest(BaseModel):
    agent_id: str = Field(..., description="Agent ID to execute fix on")
    fix_id: str = Field(..., description="Fix package ID")
    parameters: Dict[str, Any] = Field(default_factory=dict)
    user_consent: bool = Field(True, description="User consent for execution")

class FixExecutionResponse(BaseModel):
    execution_id: str
    status: str
    message: str

class FixPackageBase(BaseModel):
    fix_id: str = Field(..., description="Unique fix package identifier")
    name: str = Field(..., description="Human-readable name")
    description: Optional[str] = Field(None, description="Detailed description")
    category: str = Field(..., description="Category of the fix")
    risk_level: str = Field(..., description="Risk level: low, medium, high")
    platforms: List[str] = Field(..., description="Supported platforms")
    steps: List[str] = Field(..., description="Execution steps")
    rollback_steps: List[str] = Field(default_factory=list)

class FixPackageCreate(FixPackageBase):
    pass

class FixPackageResponse(FixPackageBase):
    id: UUID
    version: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class DiagnosisRequest(BaseModel):
    agent_id: str = Field(..., description="Agent ID")
    issue_description: str = Field(..., description="Description of the issue")
    system_info: Dict[str, Any] = Field(default_factory=dict)
    screenshot_data: Optional[str] = Field(None, description="Base64 encoded screenshot")

class DiagnosisResponse(BaseModel):
    diagnosis_id: str
    problem: str
    root_cause: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    recommended_fixes: List[str]
    estimated_time: str
    category: str
    
    class Config:
        from_attributes = True

class SystemInfo(BaseModel):
    os: Dict[str, str]
    hardware: Dict[str, str]
    network: Dict[str, str]
    software: Dict[str, str]
    performance: Dict[str, float]

class AuditEvent(BaseModel):
    timestamp: datetime
    event_type: str
    user_id: Optional[str] = None
    source_ip: Optional[str] = None
    details: Dict[str, Any]