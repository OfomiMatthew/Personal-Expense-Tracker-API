from fastapi import FastAPI
from database import Base, engine
from routers import users
from routers import categories
from routers import expenses

app = FastAPI(
  title="Personal Expense Tracker API",
  description="API for managing personal expenses",
  version="1.0.0"
)

Base.metadata.create_all(bind=engine)

app.include_router(users.router)
app.include_router(categories.router)
app.include_router(expenses.router)

@app.get('/')
def read_root():
  return {"message":"Welcome to the Personal Expense Tracker API"}

@app.get('/health')
def health_check():
  return {"status":"healthy","message":"API is working fine"}

if __name__ == "__main__":
  import uvicorn
  uvicorn.run(app, host="0.0.0.0",port=8000,reload=True)