from sqlalchemy import create_engine, text
from src.config import pg_url


def run(sql_path: str = "sql/03_quality.sql"):
    engine = create_engine(pg_url(), future=True)
    with engine.begin() as conn:
        sql = open(sql_path, "r", encoding="utf-8").read()
        # file contains multiple statements
        for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
            conn.execute(text(stmt))
    print("✅ Quality checks OK")
