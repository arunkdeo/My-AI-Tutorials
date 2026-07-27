import os
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, Session

#CREATE USER aiuser WITH PASSWORD 'PG@i4s3r';
# GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO aiuser;
# PostgreSQL connection settings. Override with environment variables if needed.

DB_USER = os.getenv("POSTGRES_USER", "aiuser")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "PG%40i4s3r")
DB_HOST = os.getenv("POSTGRES_HOST", "127.0.0.1")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "sakiladb")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
)

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def get_session() -> Session:
    return SessionLocal()

def get_schema(*args, schema: str = "public", **kwargs) -> str:
    """Return a text description of the database schema for a SQLAlchemy session.
    RunnablePassthrough.assign passes the current input through to this callable,
    so this function must accept arbitrary args/kwargs and ignore them.
    """
    with get_session() as session:
        inspector = inspect(session.bind or engine)
        table_names = inspector.get_table_names(schema=schema)
        if not table_names:
            return f"No tables found in schema '{schema}'."

        lines = []
        for table_name in sorted(table_names):
            lines.append(f"Table: {table_name}")
            pk_columns = inspector.get_pk_constraint(table_name, schema=schema).get("constrained_columns", [])
            if pk_columns:
                lines.append(f"  Primary key: {', '.join(pk_columns)}")

            for column in inspector.get_columns(table_name, schema=schema):
                col_name = column.get("name")
                col_type = column.get("type")
                nullable = "NULL" if column.get("nullable", False) else "NOT NULL"
                default = column.get("default")
                default_clause = f" DEFAULT {default}" if default is not None else ""
                lines.append(f"  - {col_name} {col_type}{default_clause} {nullable}")

            for fk in inspector.get_foreign_keys(table_name, schema=schema):
                constrained = ", ".join(fk.get("constrained_columns", []))
                referred_table = fk.get("referred_table")
                referred_schema = fk.get("referred_schema") or schema
                referred_columns = ", ".join(fk.get("referred_columns", []))
                lines.append(
                    f"  Foreign key: {constrained} -> {referred_schema}.{referred_table}({referred_columns})"
                )
            lines.append("")

    return "\n".join(lines).strip()

"""
Execute the query on database.
"""
def run_database_query(query):
    print(f"************************SQL To be executed: {query}")
    with get_session() as session:
        result = session.execute(text(query))
        if result.returns_rows:
            rows = result.fetchall()
            #bprint(f"Query Result: {rows}")
            if len(rows) == 1 and len(rows[0]) == 1:
                return rows[0][0]
            return [tuple(row) for row in rows]
        return None

