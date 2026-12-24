from sqlalchemy import Column, Integer, String
from db import Base


class TestItem(Base):
    __tablename__ = "test_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)