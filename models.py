from sqlalchemy import Column , INTEGER , VARCHAR , Boolean , ForeignKey
from databases import Base
from sqlalchemy import Date, DateTime

class User(Base):
    __tablename__="users"

    id=Column(INTEGER, primary_key=True,)
    username = Column(VARCHAR(100), nullable=False)
    passward=Column(VARCHAR(255))
    role=Column(VARCHAR(50))

class Book(Base):
    __tablename__="books"

    id=Column(INTEGER, primary_key=True,)
    title=Column(VARCHAR(100), nullable=True)
    author=Column(VARCHAR(100))
    total_copies=Column(INTEGER)
    available_copies=Column(INTEGER)

class Issued_Book(Base):
    __tablename__="Issued_Book"

    id=Column(INTEGER, primary_key=True,)
    book_id = Column(INTEGER, ForeignKey("books.id"))
    user_id= Column(INTEGER, ForeignKey("users.id"))
    issue_date=Column(Date)
    return_date=Column(Date)
    is_returned=Column(Boolean)


class Returned_Book(Base):
    __tablename__="Returned_Book"

    id=Column(INTEGER, primary_key=True,)
    book_id = Column(INTEGER, ForeignKey("books.id"))
    user_id= Column(INTEGER, ForeignKey("users.id"))
    issue_date=Column(Date)
    return_date=Column(Date)
    is_returned=Column(Boolean)

