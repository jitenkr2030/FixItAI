from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.v1 import agents, fixes, diagnostics
from .core.security import setup_security
from .core.audit import setup_audit_logging
import structlog

logger = structlog.get_logger()

app = FastAPI(
    title="FixItAI Hub",
    description="Central orchestrator for FixItAI self-healing tech assistant",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup security and audit logging
setup_security(app)
setup_audit_logging(app)

# Include API routers
app.include_router(agents.router, prefix="/api/v1/agents", tags=["agents"])
app.include_router(fixes.router, prefix="/api/v1/fixes", tags=["fixes"])
app.include_router(diagnostics.router, prefix="/api/v1/diagnostics", tags=["diagnostics"])

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "FixItAI Hub"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "FixItAI Hub API",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)