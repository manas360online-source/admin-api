from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlmodel import SQLModel, Field, Session, create_engine, select
from typing import Optional
import enum
import pathlib

DATABASE_URL = "sqlite:///./app.db"
engine = create_engine(DATABASE_URL, echo=False)

class Role(str, enum.Enum):
    admin = "admin"
    therapist = "therapist"
    user = "user"

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str
    name: str
    role: Role = Role.user
    verified: bool = False

class Subscription(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int
    plan: str
    active: bool = True

class Metrics(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    key: str
    value: int

def create_db_and_seed():
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        users = session.exec(select(User)).all()
        if users:
            return
        session.add_all([
            User(email="admin@example.com", name="Platform Admin", role=Role.admin, verified=True),
            User(email="therapist1@example.com", name="Therapist One", role=Role.therapist, verified=False),
            User(email="user1@example.com", name="Patient One", role=Role.user, verified=True),
        ])
        session.add_all([
            Subscription(user_id=3, plan="monthly", active=True),
        ])
        session.add_all([
            Metrics(key="total_users", value=3),
            Metrics(key="active_subscriptions", value=1),
        ])
        session.commit()

app = FastAPI(title="Admin API Platform (minimal)")

# serve static frontend
frontend_dir = pathlib.Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")

def get_current_user_admin(x_role: str = "admin"):
    # In real app, you would validate JWT and fetch user. Here we simulate: pass header X-Role to override.
    # For testing with curl, use: -H "X-Role: admin"
    if x_role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return {"role": "admin"}

@app.on_event("startup")
def on_startup():
    create_db_and_seed()

@app.get("/api/v1/admin/users")
def list_users(current=Depends(get_current_user_admin)):
    with Session(engine) as session:
        return session.exec(select(User)).all()

@app.get("/api/v1/admin/users/{user_id}")
def get_user(user_id: int, current=Depends(get_current_user_admin)):
    with Session(engine) as session:
        user = session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

@app.patch("/api/v1/admin/therapists/{therapist_id}/verify")
def verify_therapist(therapist_id: int, current=Depends(get_current_user_admin)):
    with Session(engine) as session:
        therapist = session.get(User, therapist_id)
        if not therapist or therapist.role != Role.therapist:
            raise HTTPException(status_code=404, detail="Therapist not found")
        therapist.verified = True
        session.add(therapist)
        session.commit()
        session.refresh(therapist)
        return {"ok": True, "therapist": therapist}

@app.get("/api/v1/admin/metrics")
def get_metrics(current=Depends(get_current_user_admin)):
    with Session(engine) as session:
        return session.exec(select(Metrics)).all()

@app.get("/api/v1/admin/subscriptions")
def list_subscriptions(current=Depends(get_current_user_admin)):
    with Session(engine) as session:
        return session.exec(select(Subscription)).all()

@app.get("/")
def root():
    index = frontend_dir / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"msg": "Admin API Platform - frontend not found"}
