# =============================================================================
# Configuration Module
# =============================================================================
#
# DECISION: Environment-based Configuration
# Configuration is loaded from environment variables with sensible defaults.
#
# ALTERNATIVES CONSIDERED:
# - Config file (YAML/TOML): More structured but harder to override per env
# - Pydantic Settings: Type-safe config loading. We use this approach via
#   a simple class since we already depend on Pydantic through FastAPI.
# - python-dotenv: Auto-loads .env files. We skip this dependency since
#   we can document manual .env sourcing and keep deps minimal.
#
# SECURITY NOTE: In production, SECRET_KEY and DATABASE_URL should always
# come from environment variables or a secrets manager (e.g., AWS Secrets
# Manager, HashiCorp Vault). Never commit real secrets to version control.
# =============================================================================

import os


class Settings:
    """
    Application settings loaded from environment variables.

    DECISION: Class-based settings vs module-level constants
    A class allows us to:
    1. Override settings in tests by creating a new instance
    2. Add validation logic in __init__ if needed
    3. Group related settings together
    Module-level constants would be simpler but harder to override in tests.
    """

    # --- Application ---
    APP_NAME: str = "ClaudeRocks"
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"

    # --- Security ---
    # DECISION: JWT Secret Key
    # In production, this MUST be a long random string from an env variable.
    # Using os.urandom(32).hex() to generate one is recommended.
    # The default here is ONLY for development convenience.
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

    # DECISION: JWT Algorithm
    # HS256 (HMAC-SHA256) is symmetric — same key signs and verifies.
    # ALTERNATIVE: RS256 (RSA) is asymmetric — separate public/private keys.
    # RS256 is better for microservices where verifiers shouldn't have the
    # signing key. HS256 is simpler for monolithic apps like this one.
    ALGORITHM: str = "HS256"

    # DECISION: Token Expiration
    # 60 minutes balances security (short-lived tokens) with UX (not logging
    # in constantly). Production apps often use refresh tokens for longer
    # sessions, but that adds complexity we don't need for learning.
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # --- Database ---
    # DECISION: SQLite for Development
    # SQLite requires zero setup — no server, no credentials, just a file.
    # ALTERNATIVE: PostgreSQL would be better for production (concurrent writes,
    # full-text search, JSONB). The SQLAlchemy ORM makes switching databases
    # a one-line change (just update this URL).
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./clauderocks.db")

    # --- Matching ---
    # DECISION: Similarity Threshold
    # 0.15 is intentionally low because Big Rock descriptions are short texts.
    # TF-IDF cosine similarity on short texts produces lower scores than on
    # longer documents. We'd rather show a few false positives than miss
    # genuine matches. Users can visually filter irrelevant suggestions.
    SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.15"))


settings = Settings()
