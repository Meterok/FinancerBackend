from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from . import auth, models, schemas
from .database import Base, engine, get_session
from .goals import router as goals_router
from .operations import router as operations_router

app = FastAPI(title="Financer API")

def get_db() -> Session:
    with get_session() as session:
        yield session

@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)

app.include_router(goals_router)
app.include_router(operations_router)

@app.post("/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)) -> schemas.UserOut:
    existing = db.query(models.User).filter(models.User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    user = models.User(email=user_in.email, hashed_password=auth.hash_password(user_in.password))
    db.add(user)
    db.flush()
    db.refresh(user)
    return schemas.UserOut.model_validate(user)


@app.post("/login", response_model=schemas.Token)
def login(credentials: schemas.LoginRequest, db: Session = Depends(get_db)) -> schemas.Token:
    user = db.query(models.User).filter(models.User.email == credentials.email).first()
    if not user or not auth.verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = auth.create_access_token({"sub": str(user.id), "email": user.email})
    return schemas.Token(access_token=token)
