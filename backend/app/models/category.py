from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True) # None para categorias padrão
    name = Column(String(50), nullable=False)
    type = Column(String(20), nullable=False) # 'income' ou 'expense'
    color = Column(String(20), default="#EF9235")

    user = relationship("User", back_populates="categories")
    transactions = relationship("Transaction", back_populates="category")
