import uvicorn
from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from database import SessionLocal, Base, engine
from models import Task
from schemas import TaskCreate, TaskRead, UpdateTask
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import delete
from datetime import date

from auth import auth_set
from config import load_config
from logger import logger
from pydantic import BaseModel


app = FastAPI()
# Переменная app ссылается на класс FastAPI

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Разрешаем все источники для разработки
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

config = load_config()
# Загрузка параметров из venv

app.debug = config.debug
# Устанавливаем уровень дебага

def get_db():
    db = SessionLocal()
    # SessionLocal — это фабрика сессий SQLAlchemy. Здесь мы создаём новую сессию с базой данных — это как открыть новое соединение/транзакцию для текущего HTTP-запроса.
    try:
        yield db
    # yield db означает: «отдай эту сессию тому, кто меня вызвал (то есть эндпоинту, например create_task), и подожди, пока он закончит работу»    
    finally:
        db.close()
    # Это гарантированно выполнится, даже если в эндпоинте произошла ошибка!

@app.get("/")
async def read_root():
    return FileResponse("templates/index.html")

@app.post("/tasks/", response_model=TaskRead) 
# app.post - это декоратор Fast api, который говорит что это post запрос. "/tasks/" - это URL, по которому доступна данная функция
# response_model=TaskRead проверит, что возвращаемые данные соответствуют схеме TaskRead. превратит ответ в JSON согласно этой модели, в документации Swagger 
# покажет схему ответа
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """
    Описание создание таски:
    """

    # task: TaskCreate параметр, который придёт в теле POST-запроса (JSON), FastAPI автоматически распарсит JSON и проверит его по модели TaskCreate 
    # db: Session = Depends(get_db) зависимость (dependency injection) Depends(get_db) — говорит FastAPI: «перед вызовом функции возьми результат 
    # работы функции get_db и передай его сюда» get_db создаёт/возвращает сессию базы данных для текущего запроса
    db_task = Task(title = task.title, description= task.descriprion)
    # Создаём новый объект модели SQLAlchemy Task (это таблица в базе данных).
    db.add(db_task)
    # Добавляем новый объект в сессию (в «черновик» изменений). Пока ещё ничего не отправлено в базу данных — это просто подготовка.
    db.commit()
    #Фактически сохраняем изменения в базу данных: отправляется INSERT-запрос, создаётся новая запись в таблице, если был автоинкремент — у объекта db_task появляется .id
    db.refresh(db_task)
    #Перезагружаем объект из базы данных. После commit() у нас может не быть всех полей, которые база сама заполнила
    logger.info(f"Создана новая задача! Название: {task.title}, Описание: {task.descriprion}")
    return db_task
    # FastAPI автоматически: превратит его в Pydantic-модель TaskRead (согласно response_model), уберёт лишние поля, 
    # если они есть в TaskRead, превратит в JSON, отправит клиенту с правильным статусом 200 OK
    

@app.get("/tasks/", response_model=list[TaskRead])
def read_tasks(db: Session = Depends(get_db)):
    return db.query(Task).all()

@app.delete("/deleteTask/{task_id}")
def delete_tasks(task_id: int, db: Session = Depends(get_db)):
    stmt = delete(Task).where(Task.id == task_id)
    db.execute(stmt)
    db.commit()

@app.patch("/change_task/{task_id}", response_model=TaskRead)
def change_task(task_id: int, 
                update_data: UpdateTask, 
                db: Session = Depends(get_db)):
    task = db.query(Task).where(Task.id == task_id).first()
    if task is None:
        raise HTTPException(404, "Task not found")
    
    task_update = update_data.model_dump(exclude_unset=True)
    for key, value in task_update.items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task

@app.get("/sum/")
def calcilate_sum(a: int, b: int):
    return {"result": a + b}


#@app.get("/")
#def read_root():
#    logger.info("Handling request to root endpoint")
#    return {"message": "Hello, World!"}
#
#@app.get("/db")
#def get_db_info():
#    logger.info(f"Connecting to database: {config.db.database_url}")
#    return {"database_url": config.db.database_url}
#
#
#@app.get("/password/")
#def get_protectd_resource (user: auth_set.User = auth_set.Depends(auth_set.auth_user)):
#    return {"message": "You have access to the protected resource!"}

#@app.post("/add_task")
#def add_user(tast: Task):
    

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", reload=True)
