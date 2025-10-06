from sqlalchemy import Column,Integer,String,Float,ForeignKey,DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class User(Base):
  __tablename__ = 'users'
  
  
  id = Column(Integer, primary_key=True, index=True)
  email = Column(String, unique=True, index=True, nullable=False)
  full_name = Column(String, nullable=False)
  hashed_password = Column(String, nullable=False)
  created_at = Column(DateTime(timezone=True), server_default=func.now())
  expenses = relationship("Expense", back_populates="owner")
  
  
class Category(Base):
  __tablename__ = 'categories'
  
  id = Column(Integer, primary_key=True, index=True)
  name = Column(String, unique=True, index=True, nullable=False)
  description = Column(String,nullable=True)

  expenses = relationship("Expense", back_populates="category")
  
class Expense(Base):
  __tablename__ = 'expenses'
  
  id = Column(Integer, primary_key=True, index=True)
  amount = Column(Float, nullable=False)
  description = Column(String, nullable=True)
  expense_date = Column(DateTime(timezone=True), nullable=False)
  created_at = Column(DateTime(timezone=True), server_default=func.now())
  user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
  category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
  owner = relationship("User", back_populates="expenses")
  category = relationship("Category", back_populates="expenses")