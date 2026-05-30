from sqlalchemy import Boolean, Column, Float, Integer, String
from .base import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    count = Column(Integer, nullable=False, default=0)
    description = Column(String, nullable=False, server_default="No description provided")
    check = Column(Boolean, nullable=False, server_default="False")

    def __repr__(self) -> str:
        return f"<Product id={self.id} title={self.title!r}>"