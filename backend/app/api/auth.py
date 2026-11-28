from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token
from app.models.user import User
from app.models.category import Category
from app.schemas.user import UserCreate, UserLogin, UserOut, TokenResponse
from app.api.deps import get_current_user

router = APIRouter()

DEFAULT_CATEGORIES = [
    # Receitas
    {"name": "Salário", "type": "income", "color": "#198754"},
    {"name": "Investimentos", "type": "income", "color": "#20c997"},
    {"name": "Renda Extra", "type": "income", "color": "#0dcaf0"},
    # Despesas
    {"name": "Alimentação", "type": "expense", "color": "#dc3545"},
    {"name": "Moradia", "type": "expense", "color": "#fd7e14"},
    {"name": "Transporte", "type": "expense", "color": "#ffc107"},
    {"name": "Lazer", "type": "expense", "color": "#6f42c1"},
    {"name": "Saúde", "type": "expense", "color": "#d63384"},
    {"name": "Educação", "type": "expense", "color": "#0d6efd"}
]

def set_auth_cookie(response: Response, token: str):
    """Opção B: Armazena o JWT em Cookie HttpOnly e seguro."""
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        expires=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=False  # Em produção HTTPS alterar para True
    )

@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, response: Response, db: Session = Depends(get_db)):
    """Cadastra um novo usuário no sistema."""
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe uma conta cadastrada com este e-mail."
        )
    
    new_user = User(
        name=user_in.name.strip(),
        email=user_in.email.strip().lower(),
        hashed_password=get_password_hash(user_in.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Cria categorias iniciais para o usuário
    for cat in DEFAULT_CATEGORIES:
        category = Category(
            user_id=new_user.id,
            name=cat["name"],
            type=cat["type"],
            color=cat["color"]
        )
        db.add(category)
    db.commit()

    token = create_access_token(new_user.id)
    set_auth_cookie(response, token)
    return new_user

@router.post("/login", response_model=TokenResponse)
def login(user_in: UserLogin, response: Response, db: Session = Depends(get_db)):
    """Realiza autenticação e define o cookie HttpOnly."""
    user = db.query(User).filter(User.email == user_in.email.strip().lower()).first()
    if not user or not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos."
        )

    token = create_access_token(user.id)
    set_auth_cookie(response, token)

    return TokenResponse(
        message="Login realizado com sucesso.",
        user=UserOut.model_validate(user)
    )

@router.post("/login-docs")
def login_docs(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Endpoint compatível com Swagger OpenAPI docs."""
    user = db.query(User).filter(User.email == form_data.username.strip().lower()).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Credenciais incorretas")
    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}

@router.post("/logout")
def logout(response: Response):
    """Limpa o cookie HttpOnly de sessão."""
    response.delete_cookie(key="access_token")
    return {"message": "Logout realizado com sucesso."}

@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    """Retorna os dados do usuário autenticado."""
    return current_user
