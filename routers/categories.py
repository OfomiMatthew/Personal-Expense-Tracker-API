from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Category,User 
from schemas import CategoryCreate,CategoryResponse,CategoryUpdate
from auth import get_current_user


router = APIRouter(prefix="/categories",tags=["Categories"])


@router.post("/",response_model=CategoryResponse,status_code=status.HTTP_201_CREATED)
def create_category(category_data:CategoryCreate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
  existing_category = db.query(Category).filter(Category.name.ilike(category_data.name)).first()
  if existing_category:
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Category with this name already exists")
  new_category = Category(
    name=category_data.name.strip().title(),
    description = category_data.description)
  db.add(new_category)
  db.commit()
  db.refresh(new_category)
  return new_category


@router.get('/',response_model=List[CategoryResponse])
def get_all_categories(
  db:Session = Depends(get_db),
  current_user:User = Depends(get_current_user)
  ):
  categories = db.query(Category).order_by(Category.name).all()
  return categories

@router.get('/{category_id}',response_model=CategoryResponse)
def get_category(category_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
  category = db.query(Category).filter(Category.id == category_id).first()
  if not category:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Category not found")
  return category


@router.put('/{category_id}',response_model=CategoryResponse)
def update_category(category_id:int,category_update:CategoryUpdate,db:Session = Depends(get_db),current_user:User = Depends(get_current_user)):
  category= db.query(Category).filter(Category.id == category_id).first()
  if not category:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Category not found")
  update_data = category_update.model_dump(exclude_unset=True)
  for field,value in update_data.items():
    if field == "name" and value:
      existing =  db.query(Category).filter(Category.name.ilike(value),Category.id != category_id).first()
      if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Category with this name already exists")
      setattr(category,field,value.strip().title())
    else:
      setattr(category,field,value)
  db.commit()
  db.refresh(category)
  return category


@router.delete('/{category_id}',status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
  category = db.query(Category).filter(Category.id == category_id).first()
  if not category:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Category not found")
  from models import Expense
  expenses_count = db.query(Expense).filter(Expense.category_id == category_id).count()
  if expenses_count > 0:
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Cannot delete category with associated expenses")
  db.delete(category)
  db.commit()
  return {"message":"Category deleted successfully"}



@router.post('/create-defaults')
def create_default_categories(db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
  default_categories = [
    {"name":"Food & Dining","description":"Expenses related to food and dining"},
    {"name":"Transportation","description":"Expenses related to transportation"},
    {"name":"Utilities","description":"Expenses related to utilities like electricity, water, internet"},
    {"name":"Entertainment","description":"Expenses related to entertainment and leisure activities"},
    {"name":"Healthcare","description":"Expenses related to health and medical care"},
    {"name":"Education","description":"Expenses related to education and learning"},
    {"name":"Shopping","description":"Expenses related to shopping and personal items"},
    {"name":"Travel","description":"Expenses related to travel and vacations"},
    {"name":"Miscellaneous","description":"Other expenses that do not fit into the above categories"}
  ]
  created_categories = []
  for cat_data in default_categories:
    existing = db.query(Category).filter(Category.name.ilike(cat_data['name'])).first()
    if not existing:
      new_category = Category(name=cat_data['name'],description=cat_data['description'])
      db.add(new_category)
    
      created_categories.append(cat_data['name'])
  db.commit()
  if created_categories:
    return {"message":"Default categories created","categories":created_categories}
  else:
    return {"message":"Default categories already exist"}
