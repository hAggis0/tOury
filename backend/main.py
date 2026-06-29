"""
tOury Tourism API - Main Application Entry Point
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config import settings
from app.database import engine, Base, test_connection, ensure_auth_columns
from app.routes import places, reviews, favorites, categories, events, place_tags, profiles, auth
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Location-based tourism discovery API for Zambia",
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== HEALTH CHECK ====================

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": f"{settings.APP_NAME} v{settings.APP_VERSION}",
        "status": "running",
        "environment": settings.ENVIRONMENT,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    db_status = test_connection()
    return {
        "status": "healthy" if db_status else "database error",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "database": "connected" if db_status else "disconnected"
    }


# ==================== INCLUDE ROUTERS ====================

app.include_router(auth.router)
app.include_router(places.router)
app.include_router(reviews.router)
app.include_router(favorites.router)
app.include_router(categories.router)
app.include_router(events.router)
app.include_router(place_tags.router)
app.include_router(profiles.router)


# ==================== ERROR HANDLERS ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Return JSON error responses for HTTP exceptions."""
    detail = exc.detail
    if isinstance(detail, (list, dict)):
        error = detail
    else:
        error = str(detail)

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": error,
            "status_code": exc.status_code,
        },
    )


# ==================== STARTUP & SHUTDOWN ====================

@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    ensure_auth_columns()
    print(f"🚀 {settings.APP_NAME} started")
    print(f"📍 Environment: {settings.ENVIRONMENT}")
    print(f"🗄️  Database: {'Connected' if test_connection() else 'Error'}")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    print(f"🛑 {settings.APP_NAME} shut down")


# ==================== RUN APPLICATION ====================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )