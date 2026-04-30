from pydantic import BaseModel

class TaskCreate(BaseModel):
    title: str
    descriprion: str | None = None

class TaskRead(BaseModel):
    id: int
    title: str
    description: str | None = None

    class Configuration:
        from_attributes =True

class UpdateTask(BaseModel):
    title: str
    description: str | None = None