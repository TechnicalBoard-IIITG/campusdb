from functools import lru_cache
from pathlib import Path

from psycopg.conninfo import make_conninfo
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "campusdb"
    db_user: str = "campus_app"
    db_password: str = ""

    test_db_name: str = "campusdb_test"
    test_db_user: str = "campus_test"
    test_db_password: str = ""

    postgres_port: int = 5432
    mongo_port: int = 27017
    mongo_user: str = "admin"
    mongo_password: str = ""
    redis_port: int = 6379
    redis_password: str = ""
    neo4j_http_port: int = 7474
    neo4j_bolt_port: int = 7687
    neo4j_password: str = ""
    qdrant_port: int = 6333
    qdrant_api_key: str = ""
    pgadmin_port: int = 5050

    def conninfo(self, test: bool = False) -> str:
        return make_conninfo(
            host=self.db_host,
            port=self.db_port,
            dbname=self.test_db_name if test else self.db_name,
            user=self.test_db_user if test else self.db_user,
            password=self.test_db_password if test else self.db_password,
            connect_timeout=3,
            application_name="campusdb",
        )

    def describe(self, test: bool = False) -> str:
        user = self.test_db_user if test else self.db_user
        name = self.test_db_name if test else self.db_name
        return f"{user}@{self.db_host}:{self.db_port}/{name}"


@lru_cache
def get_settings() -> Settings:
    return Settings()


def env_file_exists() -> bool:
    return (ROOT / ".env").exists()
