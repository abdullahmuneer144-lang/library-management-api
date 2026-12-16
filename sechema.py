from pydantic import BaseModel
from typing import Optional
from datetime import date

class BookBase(BaseModel):
    title: str
    author: str
    total_copies:int

class IssuedBookCreate(BaseModel):
    book_id: int
    user_id: int
    issue_date:int
    return_date:int

class BookCreate(BookBase):
    price : float


class BookResponse(BookBase):
    id: int
    available_copies: int

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    username:str
    passward:str
    role:str

class Userlogin(BaseModel):
    username:str
    passward: str

class UserResponse(BaseModel):
    id: int
    username:str
    role:str

    class Config:
        from_attributes = True

class TokkenResponce(BaseModel):
    access_token:str
    token_type:str = "bearer" 

class IssuedbookCreated(BaseModel):
    book_id:int
    user_id:int

class IssuedbookReponce(BaseModel):
    id:int
    book_id:int
    user_id:int
    issue_date:date
    return_data:Optional[date]=None
    is_returned:bool

    class Config:
        from_attributes = True



class ReturendbookCreated(BaseModel):
    book_id:int
    user_id:int

class ReturendbookReponce(BaseModel):
    message: str
    book_id:int
    user_id:int
    issued_id:int
    is_returned:bool

    class Config:
        from_attributes = True
