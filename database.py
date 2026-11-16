from pathlib import Path
from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import sessionmaker, declarative_base

#Locating database folder
BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "mama_plus.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

#enabling foreign key relations 
@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



from . import models

Base.metadata.create_all(bind=engine)

if "patients" in inspect(engine).get_table_names():
    patient_columns = {
        column["name"] for column in inspect(engine).get_columns("patients")
    }
    if "full_name" not in patient_columns:
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE patients ADD COLUMN full_name VARCHAR(150)")
            )