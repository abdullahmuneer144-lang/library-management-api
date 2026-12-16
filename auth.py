from fastapi.security import OAuth2PasswordBearer
from fastapi import HTTPException, Depends
from datetime import datetime, timedelta , timezone
from jose import jwt , JWTError
from passlib.context import CryptContext 



SECRET_KEY = "my_key"
Algorithum = "HS256"
Expiring_time = 30

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hashed_passward(passward:str):
    return pwd_context.hash(passward)

def verify_passward(plain_passward:str,hashed_passward:str):
    return pwd_context.verify(plain_passward,hashed_passward)

def create_access_token(data:dict):
    to_encode = data.copy()

    expire= datetime.now(timezone.utc) + timedelta(minutes = Expiring_time)

    to_encode.update({"exp":expire})

    return jwt.encode(to_encode,SECRET_KEY,algorithm = Algorithum)

def verify_token(tokken:str= Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(tokken,SECRET_KEY,algorithms= [Algorithum])
        return payload
    except JWTError:
        raise HTTPException( status_code= 401, detail="Invalid tokken")