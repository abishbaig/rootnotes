# Dependency to get DB session
from core.database import SessionLocal

# This function is a FastAPI dependency that provides a database session to route handlers. It creates a new session, yields it for use in the route, and ensures that the session is closed after the request is processed, preventing potential database connection leaks.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()