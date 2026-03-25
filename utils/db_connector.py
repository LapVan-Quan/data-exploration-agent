from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import Engine
from typing import Optional


class DatabaseConnector:
    def __init__(
        self,
        db_url: str,
        echo: bool = False,
        pool_size: int = 5,
        max_overflow: int = 10,
    ):
        """
        db_url examples:
        - sqlite:///data.db
        - postgresql://user:password@localhost:5432/dbname
        - mysql+pymysql://user:password@localhost:3306/dbname
        """
        self.db_url = db_url
        self.engine: Engine = create_engine(
            db_url,
            echo=echo,
            pool_size=pool_size,
            max_overflow=max_overflow,
            future=True,
        )
        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
            future=True,
        )

    def get_engine(self) -> Engine:
        return self.engine

    def get_session(self):
        return self.SessionLocal()

    def test_connection(self) -> bool:
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT * from sales_customers"))
                print(result.fetchone())
            return True
        except Exception as e:
            print("Connection failed:", e)
            return False
