# =============================================================================
# ClaudeRocks — Main Application Entry Point
# =============================================================================
#
# This is the FastAPI application factory. It creates and configures the
# application, registers routes, and sets up middleware.
#
# DECISION: Application Factory Pattern
# We create the app in a module-level variable rather than inside a function.
# FastAPI convention is to have `app = FastAPI()` at module level so that
# uvicorn can find it: `uvicorn app.main:app`
#
# ALTERNATIVE: Factory function (create_app()). Common in Flask, useful when
# you need different configurations (testing vs production). We could add
# this later if needed, but for learning purposes, the simpler approach
# is clearer.
#
# TO RUN THIS APPLICATION:
#   1. pip install -r requirements.txt
#   2. uvicorn app.main:app --reload
#   3. Open http://localhost:8000 in your browser
#
# The --reload flag watches for file changes and restarts the server
# automatically. Remove it in production for better performance.
# =============================================================================

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import create_tables
from app.routes import auth_routes, rocks_routes, notification_routes


# =============================================================================
# Application Lifespan
# =============================================================================
# DECISION: Lifespan Context Manager (FastAPI 0.95+)
# The lifespan function runs code on startup and shutdown.
#
# ALTERNATIVE: @app.on_event("startup") / @app.on_event("shutdown") decorators.
# These are deprecated in newer FastAPI versions. The lifespan context manager
# is the modern approach and allows sharing resources between startup/shutdown.
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifecycle management.

    Startup: Create database tables if they don't exist.
    Shutdown: (cleanup would go here — close connections, flush caches, etc.)
    """
    # --- Startup ---
    await create_tables()
    print(f"  {settings.APP_NAME} is ready!")
    print(f"  Database: {settings.DATABASE_URL}")
    print(f"  Debug mode: {settings.DEBUG}")
    yield
    # --- Shutdown ---
    # Nothing to clean up for now. In production, you might:
    # - Close database connection pools
    # - Flush pending audit logs
    # - Send shutdown notification to monitoring


# =============================================================================
# Create the FastAPI Application
# =============================================================================
# DECISION: FastAPI Configuration
#
# title, description, version: Shown in auto-generated API docs (/docs)
# docs_url="/docs": Swagger UI for interactive API testing
#   ALTERNATIVE: Set to None to disable in production (security)
# redoc_url="/redoc": ReDoc alternative API documentation
app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "An application for executives to track their 3 daily Big Rock "
        "priorities, discover similar initiatives across the organization, "
        "and collaborate to reduce duplicated effort."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


# =============================================================================
# Static Files
# =============================================================================
# DECISION: Serve Static Files via FastAPI
# FastAPI can serve CSS, JS, and images directly. This is simple and works
# great for development and small-scale deployment.
#
# ALTERNATIVE: Use a CDN (CloudFront, Cloudflare) or reverse proxy (Nginx)
# to serve static files. More performant for production because:
# 1. CDNs cache files at edge locations worldwide
# 2. Nginx handles static files without hitting Python
# 3. Reduces load on the application server
#
# For learning and small teams, FastAPI's built-in static serving is fine.
app.mount("/static", StaticFiles(directory="app/static"), name="static")


# =============================================================================
# Register Route Modules
# =============================================================================
# DECISION: Router Modules (not inline routes)
# Each feature area has its own router module. This keeps the main file
# clean and makes it easy to find routes by feature.
#
# ALTERNATIVE: Define all routes in main.py. Works for tiny apps but
# becomes unmanageable past ~10 routes.
app.include_router(auth_routes.router)
app.include_router(rocks_routes.router)
app.include_router(notification_routes.router)


# =============================================================================
# Root Route
# =============================================================================
@app.get("/")
async def root():
    """
    Redirect the root URL to the dashboard (or login if not authenticated).

    DECISION: Redirect vs Landing Page
    We redirect to /dashboard which itself redirects to /login if not
    authenticated. This two-step redirect is simple and ensures the
    authentication check happens in one place (get_current_user dependency).

    ALTERNATIVE: A public landing page explaining the app with login/register
    buttons. Better for public-facing apps but unnecessary for an internal
    organizational tool.
    """
    return RedirectResponse(url="/dashboard")
