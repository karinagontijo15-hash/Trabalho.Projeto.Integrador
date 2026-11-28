from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.goal import Goal
from app.schemas.goal import GoalCreate, GoalUpdate, GoalOut
from app.api.deps import get_current_user

router = APIRouter()

def serialize_goal(goal: Goal) -> GoalOut:
    pct = 0.0
    if goal.target_amount > 0:
        pct = round(min(100.0, (goal.current_amount / goal.target_amount) * 100), 1)
    return GoalOut(
        id=goal.id,
        user_id=goal.user_id,
        name=goal.name,
        target_amount=round(goal.target_amount, 2),
        current_amount=round(goal.current_amount, 2),
        deadline=goal.deadline,
        created_at=goal.created_at,
        progress_percentage=pct
    )

@router.get("", response_model=List[GoalOut])
def list_goals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista todas as metas financeiras do usuário com indicador de progresso."""
    goals = db.query(Goal).filter(Goal.user_id == current_user.id).order_by(Goal.deadline.asc().nullslast()).all()
    return [serialize_goal(g) for g in goals]

@router.post("", response_model=GoalOut, status_code=status.HTTP_201_CREATED)
def create_goal(
    goal_in: GoalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cria uma nova meta financeira."""
    goal = Goal(
        user_id=current_user.id,
        name=goal_in.name.strip(),
        target_amount=round(goal_in.target_amount, 2),
        current_amount=round(goal_in.current_amount, 2),
        deadline=goal_in.deadline
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return serialize_goal(goal)

@router.put("/{id}", response_model=GoalOut)
def update_goal(
    id: int,
    goal_in: GoalUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualiza dados ou progresso da meta."""
    goal = db.query(Goal).filter(Goal.id == id, Goal.user_id == current_user.id).first()
    if not goal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meta não encontrada.")

    if goal_in.name is not None:
        goal.name = goal_in.name.strip()
    if goal_in.target_amount is not None:
        goal.target_amount = round(goal_in.target_amount, 2)
    if goal_in.current_amount is not None:
        goal.current_amount = round(goal_in.current_amount, 2)
    if goal_in.deadline is not None:
        goal.deadline = goal_in.deadline

    db.commit()
    db.refresh(goal)
    return serialize_goal(goal)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Exclui uma meta financeira."""
    goal = db.query(Goal).filter(Goal.id == id, Goal.user_id == current_user.id).first()
    if not goal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meta não encontrada.")

    db.delete(goal)
    db.commit()
    return None
