

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-88e4eb43a83446d38eca065820a98b8e-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzc5NzE5NDksInAiOnsicm9hIjp7Im5zIjpbIjAxOWRmNzYyLWU1MDEtNzA5NC04ZTEyLWIyOWVkYzA2ZjE4MiJdfSwicnciOnsibnMiOlsiMDE5ZGY3NjItZTUwMS03MDk0LThlMTItYjI5ZWRjMDZmMTgyIl19fSwicmlkIjoiMjM3MDYxNDMtMTg2ZS00ODhiLTlhNjEtMDZlYTIxZjZjMzk1In0.9156mmojpFhqAe068oblNh7JIU1r65Fw37uzEjNEM2ofmNNL3OslSSFieQF9F1fzUSN7qPI2EQZfjM6LJENoCg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

