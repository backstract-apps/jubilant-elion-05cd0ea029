

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-11ef18fd2f8c49d28d3970f5f1ec64a7-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzc3MTE2ODMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWRlN2RmLTc1MDEtN2VlNS1iMTg0LTdjZDQ1ZTY3YjAxYiJdfSwicnciOnsibnMiOlsiMDE5ZGU3ZGYtNzUwMS03ZWU1LWIxODQtN2NkNDVlNjdiMDFiIl19fSwicmlkIjoiOGM5YmM5NzMtYjc5OS00NTMzLWFlMjctNDcyMTg3Y2YxYTNhIn0.20SxeKF7kXB7uFyMnrEClf3J68JTRM80Y0DBxjEJ4duMtFYkmhrJ5L-DMzOr-dodrPfO2PFC8Amm5vYnCtDvCQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

