from sqlalchemy import create_engine, text
from src.config import pg_url


def run_sql_file(sql_path: str):
    engine = create_engine(pg_url(), future=True)
    with engine.begin() as conn:
        sql = open(sql_path, "r", encoding="utf-8").read()
        conn.execute(text(sql))
