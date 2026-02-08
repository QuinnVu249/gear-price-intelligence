import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _env(key: str, default: str | None = None) -> str:
    v = os.getenv(key, default)
    if v is None:
        raise RuntimeError(f"Missing env var: {key}")
    return v


def _env_int(key: str, default: int) -> int:
    v = os.getenv(key)
    return int(v) if v else default


def _env_bool(key: str, default: bool = False) -> bool:
    v = os.getenv(key)
    if v is None:
        return default
    return v.strip() in ("1", "true", "True", "yes", "YES")


@dataclass(frozen=True)
class Settings:
    # Postgres
    PGHOST: str = _env("PGHOST", "localhost")
    PGPORT: int = int(_env("PGPORT", "5432"))
    PGDATABASE: str = _env("PGDATABASE", "gear_price")
    PGUSER: str = _env("PGUSER", "postgres")
    PGPASSWORD: str = _env("PGPASSWORD", "postgres")

    # Crawl
    SOURCE: str = _env("SOURCE", "gearvn")
    CATEGORY: str = _env("CATEGORY", "mouse")
    START_URL: str = _env("START_URL", "https://gearvn.com/collections/chuot")
    MAX_PAGES: int = _env_int("MAX_PAGES", 3)

    # Playwright
    HEADLESS: bool = _env_bool("HEADLESS", True)


SETTINGS = Settings()


def pg_url() -> str:
    return (
        f"postgresql+psycopg2://{SETTINGS.PGUSER}:{SETTINGS.PGPASSWORD}"
        f"@{SETTINGS.PGHOST}:{SETTINGS.PGPORT}/{SETTINGS.PGDATABASE}"
    )
