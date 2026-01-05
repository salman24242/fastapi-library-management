from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..models import MemberModel
from ..schemas import MemberCreate, MemberUpdate, MemberResponse
from ..dependencies import get_db

router = APIRouter(
    prefix="/library/api/members",
    tags=["Members"]
)


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_member(member: MemberCreate, db: Session = Depends(get_db)):
    #Create a new member
    existing_member = db.query(MemberModel).filter(
        MemberModel.email == member.email
    ).first()
    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Member with this email already exists"
        )

    db_member = MemberModel(**member.dict())
    db.add(db_member)
    db.commit()
    db.refresh(db_member)

    return {"message": "Member created", "id": db_member.id}


@router.get("/", response_model=List[MemberResponse])
async def list_members(db: Session = Depends(get_db)):
    #List all members
    members = db.query(MemberModel).all()
    return members


@router.get("/{member_id}/", response_model=MemberResponse)
async def get_member(member_id: int, db: Session = Depends(get_db)):
    #Get a specific member by ID
    member = db.query(MemberModel).filter(MemberModel.id == member_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )
    return member


@router.put("/{member_id}/", response_model=dict)
@router.patch("/{member_id}/", response_model=dict)
async def update_member(
        member_id: int,
        member_update: MemberUpdate,
        db: Session = Depends(get_db)
):
    #Update a member
    db_member = db.query(MemberModel).filter(MemberModel.id == member_id).first()
    if not db_member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    update_data = member_update.dict(exclude_unset=True)

    if "email" in update_data and update_data["email"] != db_member.email:
        existing = db.query(MemberModel).filter(
            MemberModel.email == update_data["email"]
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Member with this email already exists"
            )

    for key, value in update_data.items():
        setattr(db_member, key, value)

    db.commit()
    return {"message": "Member updated"}


@router.delete("/{member_id}/", response_model=dict)
async def delete_member(member_id: int, db: Session = Depends(get_db)):
    #Delete a member
    db_member = db.query(MemberModel).filter(MemberModel.id == member_id).first()
    if not db_member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    db.delete(db_member)
    db.commit()
    return {"message": "Member deleted"}