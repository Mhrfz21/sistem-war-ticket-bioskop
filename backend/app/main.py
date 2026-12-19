from app.routers.movie_router import router as movie_router
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.utils.audit_log import LogEntry
from app.services.audit_log_service import audit_service

app = FastAPI(
    title=settings.APP_NAME,
    description="API Sistem War Ticket Bioskop",
    version="1.0.0"
)
app.include_router(movie_router)

origins = [
    origin.strip()
    for origin in settings.CORS_ORIGINS.split(",")
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)



@app.middleware("http")
async def audit_log_middleware(request: Request, call_next):
    ip_address = request.client.host if request.client else "unknown"

    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception:
        audit_service.record_request(
            LogEntry(ip_address, request.url.path, 500)
        )
        raise

    audit_service.record_request(
        LogEntry(ip_address, request.url.path, status_code)
    )

    return response



@app.get("/")
def root():
    return {
        "message": "Selamat datang di Sistem War Ticket Bioskop",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }



@app.get("/audit-logs")
def get_audit_logs():
    from sqlalchemy import func
    from app.core.database import SessionLocal
    from app.models.audit_log import AuditLog

    db = SessionLocal()

    try:
        total_requests = db.query(AuditLog).count()

        requests_by_status = audit_service.get_frequency_by_status()

        unique_ip_count = db.query(
            func.count(func.distinct(AuditLog.ip_address))
        ).scalar()

        history = db.query(AuditLog).order_by(
            AuditLog.id.desc()
        ).all()

        return {
            "total_requests": total_requests,
            "requests_by_status": requests_by_status,
            "unique_ip_count": unique_ip_count,
            "history": [
                {
                    "ip_address": entry.ip_address,
                    "endpoint": entry.endpoint,
                    "status_code": entry.status_code
                }
                for entry in history
            ]
        }

    finally:
        db.close()
