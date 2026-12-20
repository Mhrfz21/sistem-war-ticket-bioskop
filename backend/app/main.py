
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.audit_log import AuditLog

from app.routers.movie_router import router as movie_router
from app.routers.showtime_router import router as showtime_router
from app.routers.booking_router import router as booking_router
from app.routers.ticket_router import router as ticket_router
from app.routers.user_router import router as user_router
from app.routers.ai_evaluation_router import router as ai_evaluation_router
from app.routers.websocket_router import router as websocket_router
from app.routers.rendering_router import router as rendering_router

from app.utils.audit_log import LogEntry
from app.services.audit_log_service import audit_service

from sqlalchemy import func


# Konfigurasi aplikasi
app = FastAPI(
    title=settings.APP_NAME,
    description="API Sistem War Ticket Bioskop",
    version="1.0.0"
)


# Kompresi respons HTML, CSS, dan JavaScript.
app.add_middleware(GZipMiddleware, minimum_size=500, compresslevel=6)

# Konfigurasi frontend
PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_SOURCE = PROJECT_ROOT / "frontend" / "src"

app.mount(
    "/assets",
    StaticFiles(directory=str(FRONTEND_SOURCE)),
    name="assets"
)


# Pendaftaran router
app.include_router(movie_router)
app.include_router(showtime_router)
app.include_router(booking_router)
app.include_router(ticket_router)
app.include_router(user_router)
app.include_router(ai_evaluation_router)
app.include_router(websocket_router)
app.include_router(rendering_router)


# Konfigurasi CORS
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


# Audit Log Middleware
@app.middleware("http")
async def audit_log_middleware(request: Request, call_next):
    # File statis frontend tidak perlu dicatat sebagai aktivitas API.
    if request.url.path.startswith("/assets/"):
        response = await call_next(request)
        response.headers["Cache-Control"] = "public, max-age=3600"
        return response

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


# Root Endpoint
@app.get("/")
def root():
    return {
        "message": "Selamat datang di Sistem War Ticket Bioskop",
        "status": "running"
    }


# Health Check
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Audit Log Endpoint
@app.get("/audit-logs")
def get_audit_logs():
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
