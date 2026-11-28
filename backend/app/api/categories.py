from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryOut
from app.api.deps import get_current_user

router = APIRouter()

@router.get("", response_model=List[CategoryOut])
def list_categories(
    type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista as categorias do usuário."""
    query = db.query(Category).filter(Category.user_id == current_user.id)
    if type in ["income", "expense"]:
        query = query.filter(Category.type == type)
    return query.order_by(Category.name.asc()).all()

@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(
    cat_in: CategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cria uma nova categoria personalizada."""
    existing = db.query(Category).filter(
        Category.user_id == current_user.id,
        Category.name.ilike(cat_in.name.strip()),
        Category.type == cat_in.type
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Categoria com este nome já existe para esse tipo."
        )

    category = Category(
        user_id=current_user.id,
        name=cat_in.name.strip(),
        type=cat_in.type,
        color=cat_in.color or "#EF9235"
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return category
