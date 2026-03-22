import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Default to SQLite file-based DB. To use MySQL, set DATABASE_URL accordingly.
# Example MySQL URL: mysql+pymysql://user:password@localhost:3306/signlang
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./signlang.db')

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith('sqlite') else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
