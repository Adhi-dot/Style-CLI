import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Date
from sqlalchemy.orm import declarative_base, sessionmaker

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wardrobe.db")
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class ClothingItem(Base):
    __tablename__ = "clothing_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    category = Column(String(50), nullable=False)  # atasan, bawahan, outer, sepatu, aksesoris
    color = Column(String(50), nullable=False)     # hitam, putih, navy, dll.
    style = Column(String(50), nullable=False)     # kasual, formal, streetwear, vintage
    status = Column(String(20), default="available") # available, dirty, laundry
    last_worn = Column(String(20), nullable=True)  # YYYY-MM-DD

class Outfit(Base):
    __tablename__ = "outfits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    item_ids = Column(Text, nullable=False)  # comma separated IDs, e.g., "1,3,5"
    occasion = Column(String(50), nullable=False) # kasual, formal, olahraga, pesta, kerja

class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(String(20), nullable=False, unique=True) # YYYY-MM-DD
    outfit_id = Column(Integer, nullable=False)
    notes = Column(String(200), nullable=True)

def init_db():
    Base.metadata.create_all(engine)

def get_session():
    return SessionLocal()
