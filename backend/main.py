"""
CFB Power Index - Main Application
World-class college football predictions across all divisions
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import routers
from app.api import predictions, rankings, teams, narratives, analytics
try:
    from app.api import conferences, compare
    has_new_routers = True
except ImportError:
    has_new_routers = False

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    logger.info("🚀 CFB Power Index starting up...")
    logger.info("📊 Initializing statistical models...")
    # TODO: Load models, initialize caches
    yield
    logger.info("👋 CFB Power Index shutting down...")

# Create FastAPI app
app = FastAPI(
    title="CFB Power Index API",
    description="World-class college football predictions with sophisticated statistical modeling",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware - Allow frontend development
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "CFB Power Index API",
        "version": "1.0.0"
    }

# Root endpoint
@app.get("/")
async def root():
    """API root with welcome message"""
    return {
        "message": "Welcome to CFB Power Index API",
        "docs": "/docs",
        "version": "1.0.0",
        "features": [
            "Universal power rankings across all divisions",
            "Sophisticated statistical modeling",
            "AI-generated narratives and insights",
            "Playoff probability simulations",
            "Historical cross-division analysis"
        ]
    }

# Include routers
app.include_router(predictions.router, prefix="/predictions", tags=["predictions"])
app.include_router(rankings.router, prefix="/rankings", tags=["rankings"])
app.include_router(teams.router, prefix="/teams", tags=["teams"])
app.include_router(narratives.router, prefix="/narratives", tags=["narratives"])
app.include_router(analytics.router, prefix="/analytics", tags=["analytics"])

# Include new routers if available
if has_new_routers:
    app.include_router(conferences.router, prefix="/conferences", tags=["conferences"])
    app.include_router(compare.router, prefix="/compare", tags=["compare"])

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal error occurred. Please try again later."}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 8000)),
        reload=os.getenv("DEBUG", "False").lower() == "true"
    )
