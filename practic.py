from fastapi import FastAPI , Request, HTTPException , Depends , Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app= FastAPI()
todos=[]
class Todo(BaseModel):
    id:int
    title:str

@app.post("/todo")
def create_todo(todo:Todo):
    todos.append(todo)
    return{"massage":"data creted",
           "data":todo}

@app.get("/todos")
def read_todos():
    return{"data":todos}

@app.get("/todos/{user_id}")
def read_todo(user_id):
    for todo in todos:
        if todo.id == user_id:
            return{"todo":todo}
    return {"error":"Todo not found"}    

@app.put("/todos/{user_id}")        
def update_todo(user_id:int, updated_todo:Todo):
    for index,todo in enumerate(todos):
            if todo.id == user_id:
                todo[index]=updated_todo

                return{
                    "massage":"todo is updated",
                    "updated_todo": updated_todo
                }
    return {"error":"Todo not found"} 


@app.put("/todos/{user_id}") 
def delete_todo(user_id:int):
     for index,todo in enumerate(todos):
        if todo.id == user_id:
            todos.pop(index)
            return{"masage":"Todo is deleted"}
     return {"error":"Todo not found"} 

@app.put("/todos")
def updatad_todo(user_id:int, user:Todo, notify:bool=False):
    if user_id < len(todos):
        todos[user_id]= user
        return{"massage":"todo is updated",
               "data": user,
               "notify":notify}




class UserNotFound(Exception):
    def __init__(self, name:str):
        self.name=name


@app.exception_handler(UserNotFound)
def user_not_found_handler(request:Request, exc:UserNotFound):
    return JSONResponse(
        status_code=404,
        content={
            "status":"error",
            "massage": f"User {exc.name} is not found"
        }
    )
@app.get("/users/{name}")
def get_user(name):
    if name != "ali":
        raise UserNotFound(name)
    return{
        "name":name
    }


@app.get("/todo")
def verify_token(token: str =Header(None)):
    if token != "mytokken":
        raise HTTPException(
            status_code="401",
            detail="Unauthrized User"
        )
    return{
        "massage":"Authrized user"
    }

@app.get("/scusre")
def secure(user = Depends(verify_token)):
    return{
        "massage": "You have assecc to the private area",
        "user": user
    }

@app.middleware("http")
async def get_midlware(request:Request, call_next):
    print("request recived")

    response= await call_next(request)

    print("responce sent")

    return response

import time
@app.middleware("http")
async def log_midlware(request:Request, call_next):
    start= time.time()

    responce= await call_next(request)

    process_time= time.time()- start

    print("Path : ",request.url.path ,"Time:", process_time)

    return responce
    
