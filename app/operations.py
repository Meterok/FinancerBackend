from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from . import auth, models, schemas
from .database import get_session


router = APIRouter(prefix="/operations", tags=["operations"])


def get_db() -> Session:
    with get_session() as session:
        yield session


@router.get("", response_model=List[schemas.OperationOut])
def get_operations(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
    type: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    from_date: Optional[datetime] = Query(None),
    to_date: Optional[datetime] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
) -> List[schemas.OperationOut]:
    query = db.query(models.Operation).filter(models.Operation.user_id == current_user.id)
    
    if type:
        query = query.filter(models.Operation.type == type)
    if category:
        query = query.filter(models.Operation.category == category)
    if from_date:
        query = query.filter(models.Operation.date >= from_date)
    if to_date:
        query = query.filter(models.Operation.date <= to_date)
    
    operations = query.order_by(models.Operation.date.desc()).offset(offset).limit(limit).all()
    return [schemas.OperationOut.model_validate(op) for op in operations]


@router.post("", response_model=schemas.OperationOut, status_code=status.HTTP_201_CREATED)
def create_operation(
    operation_in: schemas.OperationCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
) -> schemas.OperationOut:
    operation = models.Operation(
        user_id=current_user.id,
        type=operation_in.type,
        category=operation_in.category,
        amount=operation_in.amount,
        comment=operation_in.comment,
        date=operation_in.date
    )
    db.add(operation)
    db.flush()
    db.refresh(operation)
    return schemas.OperationOut.model_validate(operation)


@router.put("/{operation_id}", response_model=schemas.OperationOut)
def update_operation(
    operation_id: int,
    operation_update: schemas.OperationUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
) -> schemas.OperationOut:
    operation = db.query(models.Operation).filter(models.Operation.id == operation_id).first()
    
    if not operation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Operation not found"
        )
    
    if operation.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden"
        )
    
    update_data = operation_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(operation, key, value)
    
    operation.updated_at = datetime.utcnow()
    db.flush()
    db.refresh(operation)
    return schemas.OperationOut.model_validate(operation)


@router.delete("/{operation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_operation(
    operation_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
) -> None:
    operation = db.query(models.Operation).filter(models.Operation.id == operation_id).first()
    
    if not operation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Operation not found"
        )
    
    if operation.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden"
        )
    
    db.delete(operation)
    db.flush()
