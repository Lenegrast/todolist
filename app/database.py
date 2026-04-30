from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from config import load_config
from logger import logger

config = load_config()

engine = create_engine(config.db.database_url, echo=True)
SessionLocal = sessionmaker(autocommit = False, autoflush= False, bind = engine)
Base = declarative_base()


#async def get_db_connection():
#    conn = await asyncpg.connect(config.db.database_url)
#    try: 
#        yield conn
#        logger.info(f'Conecting to database{config.db.database_url}')
#    finally:
#        await conn.close()
#        logger.info(f'Close conecting to database{config.db.database_url}')