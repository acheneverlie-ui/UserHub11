from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pathlib import Path

import crud
import models
import schemas
from database import engine, SessionLocal

# Create tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------- HTML pages ----------

@app.get("/", response_class=HTMLResponse)
def list_users_page(request: Request, db: Session = Depends(get_db)):
    users = crud.get_users(db)
    return templates.TemplateResponse(
        request, "users_list.html", {"users": users}
    )


@app.get("/users/new", response_class=HTMLResponse)
def new_user_page(request: Request):
    return templates.TemplateResponse(
        request,
        "user_form.html",
        {"title": "New User", "user": None, "error": None},
    )


@app.post("/users/new")
def create_user_form(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db),
):
    try:
        crud.create_user(db, schemas.UserCreate(name=name, email=email))
    except Exception:
        return templates.TemplateResponse(
            request,
            "user_form.html",
            {
                "title": "New User",
                "user": None,
                "error": "Could not create user (email may already exist).",
            },
            status_code=400,
        )
    return RedirectResponse(url="/", status_code=303)


@app.get("/users/{user_id}", response_class=HTMLResponse)
def user_detail_page(user_id: int, request: Request, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return templates.TemplateResponse(
        request, "user_detail.html", {"user": user}
    )


@app.get("/users/{user_id}/edit", response_class=HTMLResponse)
def edit_user_page(user_id: int, request: Request, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return templates.TemplateResponse(
        request,
        "user_form.html",
        {"title": "Edit User", "user": user, "error": None},
    )


@app.post("/users/{user_id}/edit")
def update_user_form(
    user_id: int,
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db),
):
    try:
        updated = crud.update_user(
            db, user_id, schemas.UserUpdate(name=name, email=email)
        )
    except Exception:
        user = crud.get_user(db, user_id)
        return templates.TemplateResponse(
            request,
            "user_form.html",
            {
                "title": "Edit User",
                "user": user,
                "error": "Could not update user (email may already exist).",
            },
            status_code=400,
        )

    if updated is None:
        raise HTTPException(status_code=404, detail="User not found")
    return RedirectResponse(url=f"/users/{user_id}", status_code=303)


@app.post("/users/{user_id}/delete")
def delete_user_form(user_id: int, db: Session = Depends(get_db)):
    user = crud.delete_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return RedirectResponse(url="/", status_code=303)