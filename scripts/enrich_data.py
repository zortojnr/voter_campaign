import os
import pandas as pd
from sqlalchemy import create_engine


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///local.db")
engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)


def enrich_voters_with_language_default():
    # Example enrichment: set language default if missing
    with engine.begin() as conn:
        conn.execute("update voters set language = 'English' where language is null")
    print("Enrichment complete: default language set to English where missing")


if __name__ == "__main__":
    enrich_voters_with_language_default()