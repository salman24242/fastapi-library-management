from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date

#Books Schema
class BookBase(BaseModel):
    title: str = Field(..., max_length=200)
    author: str = Field(..., max_length=100)
    isbn: str = Field(..., max_length=13, min_length=10)
    copies_available: int = Field(default=1, ge=0)


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    author: Optional[str] = Field(None, max_length=100)
    isbn: Optional[str] = Field(None, max_length=13, min_length=10)
    copies_available: Optional[int] = Field(None, ge=0)


class BookResponse(BookBase):
    id: int

    class Config:
        from_attributes = True


#Members Schema
class MemberBase(BaseModel):
    name: str = Field(..., max_length=100)
    email: EmailStr


class MemberCreate(MemberBase):
    pass


class MemberUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None


class MemberResponse(MemberBase):
    id: int
    membership_date: date

    class Config:
        from_attributes = True


#Borrow Schemas
class BorrowCreate(BaseModel):
    book_id: int
    member_id: int


class BorrowResponse(BaseModel):
    id: int
    book_id: int
    member_id: int
    borrow_date: date
    return_date: Optional[date] = None

    class Config:
        from_attributes = True
