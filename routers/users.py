from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from sqlalchemy.exc import IntegrityError
from database import get_db
from models import User
from schemas import UserCreate,UserLogin,UserResponse,Token,PasswordChange
from auth import (
  authenticate_user,
  create_user,
  create_access_token,
  get_current_user,
  verify_password,
  ACCESS_TOKEN_EXPIRE_MINUTES,
  hash_password,
  
)
from models import User

router = APIRouter(prefix="/auth",tags=["Authentication"])


@router.post('/register',response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def register_user(user_data:UserCreate,db:Session = Depends(get_db)):
  try:
    new_user = create_user(db=db,email=user_data.email,full_name=user_data.full_name,password=user_data.password)
    return new_user
  except IntegrityError:
    db.rollback()
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Email already registered")
  except Exception as e:
    db.rollback()
    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="Failed to create user account")
  
  
@router.post('/login',response_model=Token)
def login_user(user_credentials:UserLogin,db:Session=Depends(get_db)):
  user = authenticate_user(db=db,email=user_credentials.email,password=user_credentials.password)
  if not user:
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid email or password",headers={"WWW-Authenticate":"Bearer"})
  access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
  access_token = create_access_token(data={"sub":user.email},expires_delta=access_token_expires)
  return {"access_token":access_token,"token_type":"bearer"}


@router.get('/me',response_model=UserResponse)
def get_user_profile(current_user:User=Depends(get_current_user)):
  return current_user

@router.put('/change-password')
def change_password(password_data:PasswordChange,current_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
  user = db.query(User).filter(User.id == current_user.id).first()
  if not verify_password(
    password_data.old_password,
    user.hashed_password
  ):
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Current password is incorrect")
  user.hashed_password = hash_password(password_data.new_password)
  db.commit()
  return {"message":"Password updated successfully"}
  