from datetime import date, datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.models.user import User
from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionOut,
    FinancialSummary
)
from app.api.deps import get_current_user

router = APIRouter()

def get_date_range(period: str):
    """Calcula o intervalo de datas para filtros de período (RF06)."""
    today = date.today()
    if period == "week":
        start_date = today - timedelta(days=today.weekday()) # Início da semana (Segunda)
        end_date = start_date + timedelta(days=6)
        return start_date, end_date
    elif period == "month":
        start_date = date(today.year, today.month, 1)
        # Último dia do mês
        if today.month == 12:
            end_date = date(today.year, 12, 31)
        else:
            end_date = date(today.year, today.month + 1, 1) - timedelta(days=1)
        return start_date, end_date
    elif period == "year":
        start_date = date(today.year, 1, 1)
        end_date = date(today.year, 12, 31)
        return start_date, end_date
    return None, None

@router.get("/summary", response_model=FinancialSummary)
def get_financial_summary(
    period: str = Query("all", regex="^(all|week|month|year)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calcula o resumo financeiro (RF07, RN02, RN03, RN04).
    Saldo = Total Receitas - Total Despesas.
    """
    query = db.query(Transaction).filter(Transaction.user_id == current_user.id)
    
    start_date, end_date = get_date_range(period)
    if start_date and end_date:
        query = query.filter(Transaction.transaction_date >= start_date, Transaction.transaction_date <= end_date)

    transactions = query.all()

    total_income = sum(t.amount for t in transactions if t.type == "income")
    total_expense = sum(t.amount for t in transactions if t.type == "expense")
    balance = total_income - total_expense

    return FinancialSummary(
        total_income=round(total_income, 2),
        total_expense=round(total_expense, 2),
        balance=round(balance, 2),
        period=period,
        total_transactions=len(transactions)
    )

@router.get("", response_model=List[TransactionOut])
def list_transactions(
    period: str = Query("all", regex="^(all|week|month|year)$"),
    type: Optional[str] = Query(None, regex="^(income|expense)$"),
    category_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista as movimentações cadastradas com opções de filtros (RF03, RF05, RF06)."""
    query = db.query(Transaction).filter(Transaction.user_id == current_user.id)

    start_date, end_date = get_date_range(period)
    if start_date and end_date:
        query = query.filter(Transaction.transaction_date >= start_date, Transaction.transaction_date <= end_date)

    if type:
        query = query.filter(Transaction.type == type)

    if category_id:
        query = query.filter(Transaction.category_id == category_id)

    return query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).all()

@router.post("", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(
    tx_in: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cadastra uma nova receita ou despesa (RF01, RF02, RN01).
    Valida obrigatoriedade de valor, data, descrição e categoria.
    """
    # RN01: Valida se categoria existe e pertence ao usuário
    if tx_in.category_id is not None:
        category = db.query(Category).filter(
            Category.id == tx_in.category_id,
            Category.user_id == current_user.id
        ).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A categoria informada não foi encontrada ou não pertence a este usuário."
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A categoria é obrigatória antes de cadastrar a movimentação (RN01)."
        )

    transaction = Transaction(
        user_id=current_user.id,
        category_id=tx_in.category_id,
        type=tx_in.type,
        amount=round(tx_in.amount, 2),
        transaction_date=tx_in.transaction_date,
        description=tx_in.description.strip()
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction

@router.get("/{id}", response_model=TransactionOut)
def get_transaction(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtém detalhes de uma movimentação."""
    tx = db.query(Transaction).filter(Transaction.id == id, Transaction.user_id == current_user.id).first()
    if not tx:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movimentação não encontrada.")
    return tx

@router.put("/{id}", response_model=TransactionOut)
def update_transaction(
    id: int,
    tx_in: TransactionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Edita uma receita ou despesa cadastrada (RF04)."""
    tx = db.query(Transaction).filter(Transaction.id == id, Transaction.user_id == current_user.id).first()
    if not tx:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movimentação não encontrada.")

    if tx_in.category_id is not None:
        category = db.query(Category).filter(
            Category.id == tx_in.category_id,
            Category.user_id == current_user.id
        ).first()
        if not category:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Categoria inválida.")
        tx.category_id = tx_in.category_id

    if tx_in.type is not None:
        tx.type = tx_in.type
    if tx_in.amount is not None:
        tx.amount = round(tx_in.amount, 2)
    if tx_in.transaction_date is not None:
        tx.transaction_date = tx_in.transaction_date
    if tx_in.description is not None:
        tx.description = tx_in.description.strip()

    db.commit()
    db.refresh(tx)
    return tx

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Exclui uma movimentação (RF04, RN05).
    O valor excluído deixa de ser considerado nos saldos e totalizadores.
    """
    tx = db.query(Transaction).filter(Transaction.id == id, Transaction.user_id == current_user.id).first()
    if not tx:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movimentação não encontrada.")

    db.delete(tx)
    db.commit()
    return None
