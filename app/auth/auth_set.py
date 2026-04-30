from fastapi import FastAPI, Depends, status, HTTPException
from pydantic import BaseModel
from fastapi.security import HTTPBasic, HTTPBasicCredentials

app = FastAPI()
security = HTTPBasic()

class User(BaseModel):
    username: str
    password: str

USER_DATA = [
    User(**{"username": "user1", "password": "123"})
]

def Get_user_from_DB(username: str):
    for user in USER_DATA:
        if user.username == username:
            return user
        return None

def auth_user(credentials: HTTPBasicCredentials = Depends(security)):
    user = Get_user_from_DB(credentials.username)
    if user is None or user.password != credentials.password:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

@app.get("/password/")
def get_protectd_resource (user: User = Depends(auth_user)):
    return {"message": "You have access to the protected resource!"}
