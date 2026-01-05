from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..models import BookModel
from ..schemas import BookCreate, BookUpdate, BookResponse
from ..dependencies import get_db

router = APIRouter(
    prefix="/library/api/books",
    tags=["Books"]
)


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_book(book: BookCreate, db: Session = Depends(get_db)):
    #Create a new book
    existing_book = db.query(BookModel).filter(BookModel.isbn == book.isbn).first()
    if existing_book:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Book with this ISBN already exists"
        )

    db_book = BookModel(**book.dict())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)

    return {"message": "Book created", "id": db_book.id}


@router.get("/", response_model=List[BookResponse])
async def list_books(db: Session = Depends(get_db)):
    #List all books
    books = db.query(BookModel).all()
    return books


@router.get("/{book_id}/", response_model=BookResponse)
async def get_book(book_id: int, db: Session = Depends(get_db)):
    #Get a specific book by ID
    book = db.query(BookModel).filter(BookModel.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    return book


@router.put("/{book_id}/", response_model=dict)
@router.patch("/{book_id}/", response_model=dict)
async def update_book(
        book_id: int,
        book_update: BookUpdate,
        db: Session = Depends(get_db)
):

    db_book = db.query(BookModel).filter(BookModel.id == book_id).first()
    if not db_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )

    update_data = book_update.dict(exclude_unset=True)

    if "isbn" in update_data and update_data["isbn"] != db_book.isbn:
        existing = db.query(BookModel).filter(
            BookModel.isbn == update_data["isbn"]
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Book with this ISBN already exists"
            )

    for key, value in update_data.items():
        setattr(db_book, key, value)

    db.commit()
    return {"message": "Book updated"}


@router.delete("/{book_id}/", response_model=dict)
async def delete_book(book_id: int, db: Session = Depends(get_db)):
    """Delete a book"""
    db_book = db.query(BookModel).filter(BookModel.id == book_id).first()
    if not db_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )

    db.delete(db_book)
    db.commit()
    return {"message": "Book deleted"}