from fastapi import APIRouter, Depends, HTTPException, status,Query 
from sqlalchemy.orm import Session
from typing import List,Optional
from sqlalchemy import func,desc 
from database import get_db
from datetime import datetime, date 
from models import Expense,User,Category
from schemas import ExpenseCreate,ExpenseResponse,ExpenseUpdate,ExpenseSummary
from auth import get_current_user


router = APIRouter(prefix="/expenses",tags=["Expenses"])
@router.post("/",response_model=ExpenseResponse,status_code=status.HTTP_201_CREATED)
def create_expense(expense_data:ExpenseCreate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
  category = db.query(Category).filter(Category.id == expense_data.category_id).first()
  if not category:
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid category ID")
  new_expense = Expense(
    amount = expense_data.amount,
    description = expense_data.description.strip(),
    expense_date = expense_data.expense_date,
    user_id = current_user.id,
    category_id = expense_data.category_id
  )
  db.add(new_expense)
  db.commit()
  db.refresh(new_expense)
  return new_expense


@router.get("/",response_model=List[ExpenseResponse])
def get_user_expenses(db:Session=Depends(get_db),
  current_user:User=Depends(get_current_user),
  category_id: Optional[int]=Query(None,description="Filter by category ID"),start_date: Optional[date]=Query(None,description="Filter by start date (YYYY-MM-DD)"),
  end_date: Optional[date]=Query(None,description="Filter by end date (YYYY-MM-DD)"),
  min_amount: Optional[float]=Query(None,ge=0,description="Filter by minimum amount"),
  max_amount: Optional[float]=Query(None,ge=0,description="Filter by maximum amount"),
  limit:int=Query(10,ge=1,le=100,description="Number of records to return (1-100)"),
  skip:int=Query(0,ge=0,description="Number of records to skip"
  )):
  
  query = db.query(Expense).filter(Expense.user_id == current_user.id)
  if category_id:
    query = query.filter(Expense.category_id == category_id)
  if start_date:
    query = query.filter(Expense.expense_date >= start_date)
  if end_date:
    query = query.filter(Expense.expense_date <= end_date)
  if min_amount is not None:
    query = query.filter(Expense.amount >= min_amount)
  if max_amount is not None:
    query = query.filter(Expense.amount <= max_amount)
  expenses = query.order_by(desc(Expense.expense_date)).offset(skip).limit(limit).all()
  return expenses


@router.get("/{expense_id}",response_model=ExpenseResponse)
def get_expense(expense_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
  expense = db.query(Expense).filter(Expense.id == expense_id,Expense.user_id == current_user.id).first()
  if not expense:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Expense not found")
  return expense


@router.put("/{expense_id}",response_model=ExpenseResponse)
def update_expense(expense_id:int, expense_update:ExpenseUpdate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
  expense = db.query(Expense).filter(Expense.id == expense_id,Expense.user_id == current_user.id).first()
  if not expense:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Expense not found")
  update_data = expense_update.model_dump(exclude_unset=True)
  if "category_id" in update_data:
    category = db.query(Category).filter(Category.id == update_data["category_id"]).first()
    if  not category:
      raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid category ID")
  for field,value in update_data.items():
    if field == "description" and value:
      setattr(expense,field,value.strip())
    else:
      setattr(expense,field,value)
  db.commit()
  db.refresh(expense)
  return expense


@router.delete("/{expense_id}",status_code=status.HTTP_204_NO_CONTENT) 
def delete_expense(expense_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
  expense = db.query(Expense).filter(Expense.id == expense_id, Expense.user_id == current_user.id).first()
  if not expense:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Expense not found")
  db.delete(expense)
  db.commit()
  return {"message":f"Expense '{expense.description}' deleted successfully"}


@router.get("/summary/stats",response_model=ExpenseSummary)
def get_expense_summary(
  db:Session=Depends(get_db),
  current_user:User=Depends(get_current_user),
  start_date: Optional[date]=Query(None,description="Start date for the summary (YYYY-MM-DD)"),
  end_date: Optional[date]=Query(None,description="End date for the summary (YYYY-MM-DD)")
  ):
  query = db.query(Expense).filter(Expense.user_id == current_user.id)
  if start_date:
    query = query.filter(Expense.expense_date >= start_date)
  if end_date:
    query = query.filter(Expense.expense_date <= end_date)
  total_expenses = query.count()
  total_amount = query.with_entities(func.sum(Expense.amount)).scalar() or 0
  categories_used = query.with_entities(Expense.category_id).distinct().count()
  if start_date and end_date:
    date_range = f"{start_date} to {end_date}"
  elif start_date:
    date_range = f"From {start_date} onwards"
  elif end_date:
    date_range = f"Up to {end_date}"
  else:
    date_range = "All time"
  return ExpenseSummary(
    total_expenses=total_expenses,
    total_amount=round(total_amount,2),
    categories_used=categories_used,
    date_range=date_range
  )
  
  
@router.get('/by-category/{category_id}',response_model=List[ExpenseResponse])
def get_expenses_by_category(category_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user),limit:int =Query(10,ge=0,le=100)):
  category = db.query(Category).filter(Category.id == category_id).first()
  if not category:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Category not found")
  expenses = db.query(Expense).filter(Expense.user_id == current_user.id,Expense.category_id == category_id).order_by(desc(Expense.expense_date)).limit(limit).all()
  return expenses
