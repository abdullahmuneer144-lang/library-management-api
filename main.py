from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List
from datetime import date, timedelta

from databases import engine, get_db
import models
from sechema import (
    BookCreate,
    BookResponse,
    UserCreate,
    UserResponse,
    TokkenResponce,
    IssuedbookCreated,
    IssuedbookReponce,
    ReturendbookReponce,
)
from auth import verify_passward, hashed_passward, create_access_token, verify_token

models.Base.metadata.create_all(bind=engine)
app = FastAPI()


def check_admin(token_data: dict = Depends(verify_token)):
    if token_data.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin only",
        )
    return token_data


@app.post("/sign_up", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def sign_up(user_data: UserCreate, db: Session = Depends(get_db)):
    existing_user = (
        db.query(models.User)
        .filter(models.User.username == user_data.username)
        .first()
    )
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already existing",
        )

    hash_pwd = hashed_passward(user_data.passward)
    new_user = models.User(
        username=user_data.username,
        passward=hash_pwd,
        role=user_data.role,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/login", response_model=TokkenResponce)
def login(
    login_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = (
        db.query(models.User)
        .filter(models.User.username == login_data.username)
        .first()
    )
    if not user or not verify_passward(login_data.password, user.passward):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token: str = create_access_token(
        data={"sub": user.username, "role": user.role}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


@app.post("/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def book_add(
    book_data: BookCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(check_admin),
):
    book = models.Book(
        **book_data.model_dump(exclude={"price"}),
        available_copies = book_data.total_copies,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@app.get("/books", response_model=List[BookResponse])
def get_books(db: Session = Depends(get_db)):
    books = db.query(models.Book).all()
    return books


@app.get("/books/search/{keyword}", response_model=List[BookResponse])
def search(keyword: str, db: Session = Depends(get_db)):
    books = db.query(models.Book).filter(models.Book.title.contains(keyword)).all()
    if not books:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="book not found",
        )
    return books


@app.get("/books/{id}", response_model=BookResponse)
def get_book(id: int, db: Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="book not found",
        )
    return book


@app.put("/books/{id}", response_model=BookResponse)
def update_book(
    id: int,
    book_data: BookCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(check_admin),
):
    book = db.query(models.Book).filter(models.Book.id == id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="book not found",
        )

    book.title = book_data.title
    book.author = book_data.author
    book.total_copies = book_data.total_copies
    if hasattr(book_data, "price") and hasattr(book, "price"):
        book.price = book_data.price

    db.commit()
    db.refresh(book)
    return book


@app.delete("/books/{id}")
def delete_book(
    id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(check_admin),
):
    book = db.query(models.Book).filter(models.Book.id == id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="book not found",
        )

    active_issue = (
        db.query(models.Issued_Book)
        .filter(
            models.Issued_Book.book_id == id,
            models.Issued_Book.is_returned == False,
        )
        .first()
    )
    if active_issue:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At this time this book is occupied by some person. So it can't be deleted....",
        )
    db.query(models.Issued_Book).filter(
        models.Issued_Book.book_id == id,
        models.Issued_Book.is_returned == True,
    ).delete(synchronize_session=False)

    db.delete(book)
    db.commit()
    return {"message": "Book is been deleted"}


@app.post(
    "/issue",
    response_model=IssuedbookReponce,
    status_code=status.HTTP_201_CREATED,
)
def issue(
    issue_data: IssuedbookCreated,
    db: Session = Depends(get_db),
    admin: dict = Depends(check_admin),
):
    book = db.query(models.Book).filter(models.Book.id == issue_data.book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found",
        )

    user = db.query(models.User).filter(models.User.id == issue_data.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if book.available_copies <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="NO more copies of this book are available",
        )

    new_issue = models.Issued_Book(
        book_id=issue_data.book_id,
        user_id=issue_data.user_id,
        issue_date=date.today(),
        return_date=date.today() + timedelta(days=14),
        is_returned=False,
    )
    book.available_copies -= 1
    db.add(new_issue)
    db.commit()
    db.refresh(new_issue)
    return new_issue


@app.post("/return", response_model=ReturendbookReponce)
def return_book(
    book_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(check_admin),
):
    issued_record = (
        db.query(models.Issued_Book)
        .filter(
            models.Issued_Book.book_id == book_id,
            models.Issued_Book.user_id == user_id,
            models.Issued_Book.is_returned == False,
        )
        .first()
    )
    if not issued_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Koi active issued record nahi mila!",
        )

    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    issued_record.is_returned = True
    book.available_copies += 1

    db.commit()
    db.refresh(issued_record)

    return {
        "message": "Book returned successfully!",
        "issued_id": issued_record.id,
        "book_id": issued_record.book_id,
        "user_id": issued_record.user_id,
        "is_returned": issued_record.is_returned,
    }


@app.get("/my_book", response_model=list[IssuedbookReponce])
def get_my_book(
    db: Session = Depends(get_db),
    current_user: dict = Depends(verify_token),
):
    username = current_user.get("sub")
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    my_issued_books = (
        db.query(models.Issued_Book)
        .filter(
            models.Issued_Book.user_id == user.id,
            models.Issued_Book.is_returned == False,
        )
        .all()
    )
    return my_issued_books
