from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from database import Base

class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key= True,  index= True)
    title: Mapped[str] = mapped_column(String(200),  nullable= False)
    description: Mapped[str] = mapped_column(Text,  nullable= True)
