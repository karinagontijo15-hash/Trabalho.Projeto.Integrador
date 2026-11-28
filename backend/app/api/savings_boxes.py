from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.savings_box import SavingsBox
from app.schemas.savings_box import (
    SavingsBoxCreate,
    SavingsBoxUpdate,
    SavingsBoxOperation,
    SavingsBoxOut
)
from app.api.deps import get_current_user

router = APIRouter()

@router.get("", response_model=List[SavingsBoxOut])
def list_savings_boxes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista todas as caixinhas de economia do usuário."""
    return db.query(SavingsBox).filter(SavingsBox.user_id == current_user.id).order_by(SavingsBox.id.desc()).all()

@router.post("", response_model=SavingsBoxOut, status_code=status.HTTP_201_CREATED)
def create_savings_box(
    box_in: SavingsBoxCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cria uma nova caixinha para reservar valores."""
    box = SavingsBox(
        user_id=current_user.id,
        name=box_in.name.strip(),
        description=box_in.description.strip() if box_in.description else None,
        saved_amount=round(box_in.saved_amount, 2)
    )
    db.add(box)
    db.commit()
    db.refresh(box)
    return box

@router.put("/{id}", response_model=SavingsBoxOut)
def update_savings_box(
    id: int,
    box_in: SavingsBoxUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualiza o nome ou descrição da caixinha."""
    box = db.query(SavingsBox).filter(SavingsBox.id == id, SavingsBox.user_id == current_user.id).first()
    if not box:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Caixinha não encontrada.")

    if box_in.name is not None:
        box.name = box_in.name.strip()
    if box_in.description is not None:
        box.description = box_in.description.strip()

    db.commit()
    db.refresh(box)
    return box

@router.post("/{id}/deposit", response_model=SavingsBoxOut)
def deposit_to_box(
    id: int,
    op: SavingsBoxOperation,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Realiza um aporte financeiro na caixinha."""
    box = db.query(SavingsBox).filter(SavingsBox.id == id, SavingsBox.user_id == current_user.id).first()
    if not box:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Caixinha não encontrada.")

    box.saved_amount = round(box.saved_amount + op.amount, 2)
    db.commit()
    db.refresh(box)
    return box

@router.post("/{id}/withdraw", response_model=SavingsBoxOut)
def withdraw_from_box(
    id: int,
    op: SavingsBoxOperation,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Realiza um resgate de valor da caixinha."""
    box = db.query(SavingsBox).filter(SavingsBox.id == id, SavingsBox.user_id == current_user.id).first()
    if not box:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Caixinha não encontrada.")

    if op.amount > box.saved_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Saldo insuficiente na caixinha. Valor guardado: R$ {box.saved_amount:.2f}"
        )

    box.saved_amount = round(box.saved_amount - op.amount, 2)
    db.commit()
    db.refresh(box)
    return box

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_savings_box(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Exclui uma caixinha."""
    box = db.query(SavingsBox).filter(SavingsBox.id == id, SavingsBox.user_id == current_user.id).first()
    if not box:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Caixinha não encontrada.")

    db.delete(box)
    db.commit()
    return None
