from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date

from ..models import BorrowModel, BookModel, MemberModel
from ..schemas import BorrowCreate, BorrowResponse
from ..dependencies import get_db

router = APIRouter(
    prefix="/library/api/borrows",
    tags=["Borrows"]
)


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_borrow(borrow: BorrowCreate, db: Session = Depends(get_db)):
    #Borrow a book
    book = db.query(BookModel).filter(BookModel.id == borrow.book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )

    member = db.query(MemberModel).filter(MemberModel.id == borrow.member_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    if book.copies_available <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No copies available"
        )

    db_borrow = BorrowModel(
        book_id=borrow.book_id,
        member_id=borrow.member_id,
        borrow_date=date.today()
    )
    db.add(db_borrow)

    book.copies_available -= 1

    db.commit()
    return {"message": "Book borrowed"}


@router.get("/", response_model=List[BorrowResponse])
async def list_borrows(db: Session = Depends(get_db)):
    """List all borrow records"""
    borrows = db.query(BorrowModel).all()
    return borrows


@router.post("/{borrow_id}/return/", response_model=dict)
async def return_book(borrow_id: int, db: Session = Depends(get_db)):
    #Return a borrowed book
    borrow = db.query(BorrowModel).filter(BorrowModel.id == borrow_id).first()
    if not borrow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Borrow record not found"
        )

    if borrow.return_date is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Book already returned"
        )

    borrow.return_date = date.today()

    book = db.query(BookModel).filter(BookModel.id == borrow.book_id).first()
    book.copies_available += 1

    db.commit()
    return {"message": "Book returned"}