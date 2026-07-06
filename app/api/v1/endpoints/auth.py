from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, create_access_token, get_current_user
from app.crud.user import get_user_by_email, get_user_by_username, create_user, update_user
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token, UserUpdate

router = APIRouter()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Registrar nuevo usuario."""
    if get_user_by_email(db, user_data.email):
        raise HTTPException(status_code=400, detail="El email ya esta registrado")
    if get_user_by_username(db, user_data.username):
        raise HTTPException(status_code=400, detail="El username ya esta en uso")
    if len(user_data.password) < 6:
        raise HTTPException(status_code=400, detail="La contrasena debe tener al menos 6 caracteres")

    user = create_user(db, user_data)
    token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer", "user": user}


@router.post("/login", response_model=Token)
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Login y obtener JWT."""
    user = get_user_by_email(db, user_data.email)
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contrasena incorrectos"
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Cuenta desactivada")

    token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer", "user": user}


@router.get("/me", response_model=UserResponse)
def get_me(current_user=Depends(get_current_user)):
    """Obtener perfil del usuario autenticado."""
    return current_user


@router.put("/me", response_model=UserResponse)
def update_me(user_update: UserUpdate, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Actualizar perfil del usuario autenticado."""
    return update_user(db, current_user, user_update)
