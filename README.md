# ClaudeRocks

A web application for executives to track their **3 daily Big Rock priorities**, discover similar initiatives across the organization, and collaborate to reduce duplicated effort.

Built as a **learning tool** — every critical architectural decision is documented inline with alternatives considered and trade-offs explained.

## The Big Rocks Concept

The "Big Rocks" metaphor comes from Stephen Covey's time management method: if you put big rocks in a jar first, small pebbles and sand fill in around them. But if you start with sand, the big rocks won't fit. This app forces you to identify your **3 most important priorities** each day.

## Features

- **Daily Big Rocks**: Set up to 3 prioritized tasks per day with public/private visibility
- **Organization-Wide Discovery**: Explore what others in your organization are focused on
- **Similarity Matching**: TF-IDF powered detection of similar Big Rocks across users
- **In-App Notifications**: Automatic alerts when someone posts a rock similar to yours
- **Audit Trail**: Every create, update, and delete is logged for accountability
- **JWT Authentication**: Secure, stateless authentication with bcrypt password hashing

## Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| **Framework** | FastAPI | Async, type-safe, auto-generated API docs |
| **Database** | SQLite + SQLAlchemy | Zero-config, with migration path to PostgreSQL |
| **Auth** | JWT (python-jose) + bcrypt | Stateless, widely understood |
| **Matching** | scikit-learn TF-IDF | No API costs, works offline, good accuracy |
| **Frontend** | Jinja2 + Bootstrap 5 | No build step, server-rendered |
| **Testing** | pytest + httpx | Async test support, FastAPI integration |

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/ClaudeRocks.git
cd ClaudeRocks

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
uvicorn app.main:app --reload

# 5. Open http://localhost:8000 in your browser
```

## Project Structure

```
ClaudeRocks/
├── app/
│   ├── main.py              # FastAPI app entry point and configuration
│   ├── config.py            # Environment-based settings
│   ├── database.py          # SQLAlchemy async engine and session setup
│   ├── models.py            # Database models (User, BigRock, AuditLog, Notification)
│   ├── auth.py              # JWT authentication and password hashing
│   ├── routes/
│   │   ├── auth_routes.py   # Login, register, logout endpoints
│   │   ├── rocks_routes.py  # Big Rocks CRUD and explore page
│   │   └── notification_routes.py  # Notification viewing and management
│   ├── services/
│   │   ├── audit_service.py      # Audit log recording
│   │   ├── matching_service.py   # TF-IDF similarity matching
│   │   └── notification_service.py  # Match detection and notification creation
│   ├── templates/           # Jinja2 HTML templates
│   └── static/              # CSS and JavaScript assets
├── tests/
│   ├── conftest.py          # Test fixtures (in-memory DB, test client)
│   ├── test_auth.py         # Authentication tests
│   ├── test_matching.py     # TF-IDF matching unit tests
│   └── test_rocks.py        # Big Rocks API integration tests
├── requirements.txt         # Python dependencies with decision documentation
└── README.md
```

## Documented Decisions

Every file contains inline documentation explaining **why** each choice was made and what alternatives were considered. Key decisions include:

1. **FastAPI vs Flask vs Django** — `requirements.txt`
2. **JWT vs Sessions vs OAuth** — `app/auth.py`
3. **SQLite vs PostgreSQL** — `app/config.py`
4. **TF-IDF vs Embeddings vs Claude API** — `app/services/matching_service.py`
5. **Polling vs WebSocket vs SSE** — `app/services/notification_service.py`
6. **Application-level audit vs DB triggers** — `app/services/audit_service.py`
7. **Server-side rendering vs SPA** — `app/templates/base.html`
8. **Cookie vs localStorage for JWT** — `app/auth.py`
9. **Hard delete vs Soft delete** — `app/routes/rocks_routes.py`
10. **bcrypt vs Argon2 vs SHA** — `app/auth.py`

## Running Tests

```bash
python -m pytest tests/ -v
```

## API Documentation

When the app is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Production Considerations

This is a learning application. For production use, consider:

- [ ] Switch to PostgreSQL for concurrent write support
- [ ] Add Alembic for database migrations
- [ ] Implement refresh token rotation
- [ ] Add rate limiting and CSRF protection
- [ ] Use a CDN for static assets
- [ ] Add email verification for registration
- [ ] Implement WebSocket or SSE for real-time notifications
- [ ] Add OAuth2 social login (Google, Microsoft)
- [ ] Deploy behind a reverse proxy (Nginx)
- [ ] Set up monitoring and structured logging
