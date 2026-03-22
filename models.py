from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Sign(Base):
    __tablename__ = 'signs'
    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String, unique=True, nullable=False)
    label = Column(String, nullable=False)
    phash = Column(String, nullable=True)
