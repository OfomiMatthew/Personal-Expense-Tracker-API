from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime


class UserCreate(BaseModel):
  email: EmailStr
  full_name:str =Field(...,min_length=2,max_length=100)
  password: str = Field(...,min_length=6)
  
class UserLogin(BaseModel):
  email: EmailStr
  password: str 
  
class UserResponse(BaseModel):
  id:int
  email:str 
  full_name:str
  created_at:datetime
  
  
  class Config:
    from_attributes = True
    
    

class CategoryCreate(BaseModel):
  name:str = Field(...,min_length=2,max_length=50)
  description: Optional[str] = Field(None, max_length=255)
  
  
class CategoryUpdate(BaseModel):
  name:Optional[str] = Field(None,min_length=2,max_length=50)
  description: Optional[str] = Field(None, max_length=255)
  
class CategoryResponse(BaseModel):
  id:int
  name:str
  description: Optional[str]
  
  class Config:
    from_attributes = True
    
  
class ExpenseCreate(BaseModel):
  amount: float = Field(..., gt=0)
  description:str = Field(...,min_length=1,max_length=255)
  expense_date: datetime
  category_id:int
  
  
class ExpenseUpdate(BaseModel):
  amount: Optional[float] = Field(None, gt=0)
  description: Optional[str] = Field(None, min_length=1, max_length=255)
  expense_date: Optional[datetime]
  category_id: Optional[int]
  

class ExpenseResponse(BaseModel):
  id:int
  amount:float
  description:str
  expense_date:datetime
  created_at:datetime
  category: CategoryResponse
  
  class Config:
    from_attributes = True
    
    
class Token(BaseModel):
  access_token:str 
  token_type:str = "bearer"
  
  
class ExpenseSummary(BaseModel):
  total_expenses:int 
  total_amount:float 
  categories_used :int
  date_range: str
  
  
class ExpenseFilter(BaseModel):
  category_id: Optional[int] = None 
  start_date: Optional[datetime] = None
  end_date: Optional[datetime] = None
  min_amount: Optional[float] = Field(None, ge=0)
  max_amount: Optional[float] = Field(None, gt=0)
  limit:int = Field(10, gt=0, le=100)
  skip:int = Field(0, ge=0)
  
  
class PasswordChange(BaseModel):
  old_password:str 
  new_password:str=Field(...,min_length=6)