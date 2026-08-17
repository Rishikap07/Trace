from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# Fallback to local SQLite for easy local development without Docker
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    # Check if we should default to postgres or sqlite
    # If we are in docker, postgres will be the host
    DATABASE_URL = "postgresql://trace_user:trace_pass@localhost:5432/trace_db"

# Create engine with support for SQLite and Postgres
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    try:
        # Test postgres connection, fallback to SQLite if fails
        engine = create_engine(DATABASE_URL, connect_timeout=3)
        with engine.connect():
            pass
    except Exception:
        print("PostgreSQL connection failed. Falling back to local SQLite database...")
        db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "trace.db")
        DATABASE_URL = f"sqlite:///{db_path}"
        engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()