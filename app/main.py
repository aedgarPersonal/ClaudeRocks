# =============================================================================
# ClaudeRocks — Main Application Entry Point
# =============================================================================
#
# DECISION: FastAPI as a Pure JSON API + SPA Static File Server
# This application serves two roles:
# 1. JSON API backend (all /api/* routes)
# 2. Static file server for the React SPA (in production)
#
# ARCHITECTURE (SPA + API on same origin):
# - Development: Vite dev server (port 5173) proxies /api/* to FastAPI (port 8000)
# - Production: FastAPI serves the built React app from frontend/dist/
#
# ALTERNATIVES CONSIDERED:
# - Separate frontend/backend deployments: More scalable but requires CORS
#   configuration and separate hosting. Better for large teams.
# - Nginx reverse proxy: Nginx serves static files, proxies /api to FastAPI.
#   More performant but adds infrastructure complexity.
# - CDN for static files: Best performance (edge caching) but requires
#   build pipeline integration (S3 + CloudFront, Vercel, Netlify).
#
# Same-origin serving is simplest: one process, one port, no CORS issues
# in production. CORS middleware is added for development (different ports).
# =============================================================================

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import settings
from app.database import create_tables
from app.routes import auth_routes, rocks_routes, notification_routes


# =============================================================================
# Application Lifespan
# =============================================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    await create_tables()
    print(f"  {settings.APP_NAME} is ready!")
    print(f"  Database: {settings.DATABASE_URL}")
    print(f"  Debug mode: {settings.DEBUG}")
    yield


# =============================================================================
# Create the FastAPI Application
# =============================================================================
app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "An application for executives to track their 3 daily Big Rock "
        "priorities, discover similar initiatives across the organization, "
        "and collaborate to reduce duplicated effort."
    ),
    version="2.0.0",
    lifespan=lifespan,
)


# =============================================================================
# CORS Middleware
# =============================================================================
# DECISION: Allow Cross-Origin Requests from Vite Dev Server
# During development, the React app runs on http://localhost:5173 and the
# FastAPI server runs on http://localhost:8000. These are different origins,
# so the browser blocks cross-origin requests by default (Same-Origin Policy).
#
# CORSMiddleware adds headers that tell the browser to allow requests from
# the Vite dev server:
# - Access-Control-Allow-Origin: http://localhost:5173
# - Access-Control-Allow-Credentials: true (required for cookies!)
# - Access-Control-Allow-Methods: * (GET, POST, PUT, DELETE, etc.)
#
# SECURITY NOTE: In production, both the API and SPA are served from the
# same origin, so CORS is not needed. The allowed origins list should be
# restricted to known development URLs only.
#
# CRITICAL: allow_credentials=True is required because we use HTTP-only
# cookies for authentication. Without it, the browser will not send cookies
# in cross-origin requests, and authentication will fail in development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",   # Vite dev server
        "http://localhost:3000",   # Alternative dev port
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# Register Route Modules
# =============================================================================
app.include_router(auth_routes.router)
app.include_router(rocks_routes.router)
app.include_router(notification_routes.router)


# =============================================================================
# SPA Static File Serving (Production)
# =============================================================================
# DECISION: Serve React Build from FastAPI in Production
# After running `npm run build` in the frontend/ directory, the built files
# are placed in frontend/dist/. FastAPI serves these as static files.
#
# The catch-all route ensures that React Router's client-side routing works:
# when a user navigates to /dashboard or /my-rocks directly (or refreshes),
# the server returns index.html, and React Router handles the routing.
#
# WITHOUT the catch-all: Visiting /dashboard directly would return 404 because
# there's no server-side route for /dashboard (it's a React route).

FRONTEND_DIR = Path(__file__).parent.parent / "frontend" / "dist"

if FRONTEND_DIR.exists():
    # Serve static assets (JS, CSS, images) from the build directory
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="spa-assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """
        SPA catch-all route.

        DECISION: Serve index.html for All Non-API Routes
        This enables client-side routing. The React app's JavaScript handles
        the URL and renders the appropriate component.

        ORDER MATTERS: This catch-all is registered AFTER all API routes,
        so /api/* routes take priority. Only unmatched paths fall through here.
        """
        # Try to serve the exact file (for favicon.ico, robots.txt, etc.)
        file_path = FRONTEND_DIR / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        # For all other paths, serve index.html (React Router handles routing)
        return FileResponse(FRONTEND_DIR / "index.html")
