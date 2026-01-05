from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship
from datetime import date
from .database import Base


class BookModel(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    author = Column(String(100), nullable=False)
    isbn = Column(String(13), unique=True, nullable=False)
    copies_available = Column(Integer, default=1)

    borrows = relationship("BorrowModel", back_populates="book")


class MemberModel(Base):
    __tablename__ = "members"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String, unique=True, nullable=False)
    membership_date = Column(Date, default=date.today)

    borrows = relationship("BorrowModel", back_populates="member")


class BorrowModel(Base):
    __tablename__ = "borrows"

    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    member_id = Column(Integer, ForeignKey("members.id"), nullable=False)
    borrow_date = Column(Date, default=date.today)
    return_date = Column(Date, nullable=True)

    book = relationship("BookModel", back_populates="borrows")
    member = relationship("MemberModel", back_populates="borrows")
