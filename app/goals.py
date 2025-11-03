from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from . import auth, models, schemas
from .database import get_session


router = APIRouter(prefix="/goals", tags=["goals"])


def get_db() -> Session:
    with get_session() as session:
        yield session


@router.get("", response_model=List[schemas.GoalOut])
def get_goals(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
) -> List[schemas.GoalOut]:
    goals = db.query(models.Goal).filter(models.Goal.user_id == current_user.id).all()
    return [schemas.GoalOut.model_validate(goal) for goal in goals]


@router.post("", response_model=schemas.GoalOut, status_code=status.HTTP_201_CREATED)
def create_goal(
    goal_in: schemas.GoalCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
) -> schemas.GoalOut:
    goal = models.Goal(
        user_id=current_user.id,
        name=goal_in.name,
        target_amount=goal_in.target_amount,
        current_amount=goal_in.current_amount,
        deadline=goal_in.deadline
    )
    db.add(goal)
    db.flush()
    db.refresh(goal)
    return schemas.GoalOut.model_validate(goal)


@router.put("/{goal_id}", response_model=schemas.GoalOut)
def update_goal(
    goal_id: int,
    goal_update: schemas.GoalUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
) -> schemas.GoalOut:
    goal = db.query(models.Goal).filter(models.Goal.id == goal_id).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    
    if goal.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden"
        )
    
    update_data = goal_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(goal, key, value)
    
    goal.updated_at = datetime.utcnow()
    db.flush()
    db.refresh(goal)
    return schemas.GoalOut.model_validate(goal)


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(
    goal_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
) -> None:
    goal = db.query(models.Goal).filter(models.Goal.id == goal_id).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    
    if goal.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden"
        )
    
    db.delete(goal)
    db.flush()
