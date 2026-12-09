from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import Session

from app.config import settings


#  MySQL connection URL
DATABASE_URL = (
    f"mysql+pymysql://"
    f"{settings.DB_USER}:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/"
    f"{settings.DB_NAME}"
)


# Create database engine
# Creates the SQLAlchemy engine, which manages database connectivity and connection pooling.
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False
)


# Create session factory
#  sessionmaker()Creates a factory for database sessions.
# sessionlocal Creates an actual database session when you need to perform database operations.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Engine Manages database connections
# SessionLocal Creates database sessions
# Session Performs database operations
def get_db():
    db=SessionLocal()

    try:
        yield db # create databse session provide session to api endpoint
    finally:
        db.close()