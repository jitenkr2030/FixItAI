import structlog
import json
from datetime import datetime
from typing import Dict, Any
from fastapi import Request

logger = structlog.get_logger()

class AuditLogger:
    """Audit logging for security and compliance"""
    
    def __init__(self):
        self.audit_logs = []
    
    def log_event(self, event_type: str, details: Dict[str, Any], user_id: str = None):
        """Log an audit event"""
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "user_id": user_id,
            "details": details,
            "source_ip": "unknown"  # Will be set from request
        }
        
        self.audit_logs.append(audit_entry)
        logger.info("audit_event", **audit_entry)
    
    def log_agent_action(self, agent_id: str, action: str, details: Dict[str, Any]):
        """Log agent-specific actions"""
        self.log_event(
            event_type="agent_action",
            details={
                "agent_id": agent_id,
                "action": action,
                **details
            }
        )
    
    def log_fix_execution(self, execution_id: str, agent_id: str, fix_id: str, status: str):
        """Log fix execution events"""
        self.log_event(
            event_type="fix_execution",
            details={
                "execution_id": execution_id,
                "agent_id": agent_id,
                "fix_id": fix_id,
                "status": status
            }
        )
    
    def log_diagnosis(self, diagnosis_id: str, agent_id: str, issue_type: str):
        """Log diagnosis events"""
        self.log_event(
            event_type="diagnosis",
            details={
                "diagnosis_id": diagnosis_id,
                "agent_id": agent_id,
                "issue_type": issue_type
            }
        )

# Global audit logger instance
audit_logger = AuditLogger()

class AuditMiddleware:
    """Middleware to capture audit events from requests"""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        
        request = Request(scope, receive)
        
        # Extract information for audit logging
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        
        # Log request
        audit_logger.log_event(
            event_type="api_request",
            details={
                "method": request.method,
                "path": request.url.path,
                "user_agent": user_agent,
                "client_ip": client_ip
            }
        )
        
        # Update audit logger with client IP
        audit_logger.audit_logs[-1]["source_ip"] = client_ip
        
        await self.app(scope, receive, send)

def setup_audit_logging(app):
    """Setup audit logging middleware"""
    app.add_middleware(AuditMiddleware)