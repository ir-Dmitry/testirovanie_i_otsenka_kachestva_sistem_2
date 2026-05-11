from fastapi import FastAPI, Depends, HTTPException, Request, Form, Cookie
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from models import CaughtMonsterSchema, CaughtItemSchema, MonsterTemplate, ItemTemplate, UserSchema
from repositories.sqlite import SQLiteMonsterRepository
from repositories.interfaces import IMonsterRepository
from service import MonsterService
from contextlib import asynccontextmanager
from fastapi.staticfiles import StaticFiles
from typing import Optional

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.repo = SQLiteMonsterRepository()
    yield

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# === DI ===
def get_repo() -> IMonsterRepository:
    return app.state.repo

def get_service(repo: IMonsterRepository = Depends(get_repo)) -> MonsterService:
    return MonsterService(repo)

# === AUTH DEPENDENCY ===
def get_current_user(request: Request, session_user_id: Optional[int] = Cookie(None)) -> Optional[dict]:
    if session_user_id is None:
        return None
    svc = MonsterService(get_repo())
    user = svc.repo.get_user(session_user_id)
    if not user:
        return None
    return {"id": user.id, "username": user.username}

# === AUTH PAGES ===
@app.get("/", response_class=HTMLResponse)
async def home(request: Request, user: Optional[dict] = Depends(get_current_user)):
    if user:
        return RedirectResponse(url=f"/search", status_code=303)
    return templates.TemplateResponse(request, "login.html", {"request": request})

@app.post("/register")
async def register(
    request: Request,
    username: str = Form(...), 
    password: str = Form(...), 
    svc: MonsterService = Depends(get_service)
):
    try:
        result = svc.register_user(username, password)
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(key="session_user_id", value=str(result["id"]))
        return response
    except ValueError as e:
        return templates.TemplateResponse(request, "login.html", {"request": request, "error": str(e)})

@app.post("/login")
async def login(
    request: Request,
    username: str = Form(...), 
    password: str = Form(...), 
    svc: MonsterService = Depends(get_service)
):
    result = svc.login_user(username, password)
    if result:
        response = RedirectResponse(url=f"/search", status_code=303)
        response.set_cookie(key="session_user_id", value=str(result["id"]))
        return response
    return templates.TemplateResponse(request, "login.html", {"request": request, "error": "Неверный логин или пароль"})

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("session_user_id")
    return response

# === MONSTERS PAGE ===
@app.get("/monsters/{user_id}", response_class=HTMLResponse)
async def monsters_page(request: Request, user_id: int, user: Optional[dict] = Depends(get_current_user), svc: MonsterService = Depends(get_service)):
    if not user or user["id"] != user_id:
        raise HTTPException(403, "Доступ запрещен")
    monsters = svc.repo.get_all_monsters(user_id)
    return templates.TemplateResponse(request, "monsters.html", {"monsters": monsters, "user": user})

@app.post("/monsters/{monster_id}/level-up/")
async def level_up_action(monster_id: int, user: Optional[dict] = Depends(get_current_user), svc: MonsterService = Depends(get_service)):
    if not user: raise HTTPException(403, "Не авторизован")
    try:
        svc.level_up(monster_id, user["id"])
    except ValueError: pass
    return RedirectResponse(url=f"/monsters/{user['id']}", status_code=303)

@app.post("/monsters/{monster_id}/rename/")
async def rename_action(monster_id: int, new_name: str = Form(...), user: Optional[dict] = Depends(get_current_user), svc: MonsterService = Depends(get_service)):
    if not user: raise HTTPException(403, "Не авторизован")
    try:
        svc.rename_monster(monster_id, user["id"], new_name)
    except ValueError: pass
    return RedirectResponse(url=f"/monsters/{user['id']}", status_code=303)

@app.post("/monsters/{monster_id}/release/")
async def release_action(monster_id: int, user: Optional[dict] = Depends(get_current_user), svc: MonsterService = Depends(get_service)):
    if not user: raise HTTPException(403, "Не авторизован")
    try:
        svc.release_monster(monster_id, user["id"])
    except ValueError: pass
    return RedirectResponse(url=f"/monsters/{user['id']}", status_code=303)

# === SEARCH PAGE ===
@app.get("/search", response_class=HTMLResponse)
async def search_page(request: Request, user: Optional[dict] = Depends(get_current_user)):
    if not user: return RedirectResponse(url="/", status_code=303)

    return templates.TemplateResponse(request, "search.html", {"user": user, "encounter": None})

@app.post("/search/action", response_class=HTMLResponse)
async def search_action(request: Request, user: Optional[dict] = Depends(get_current_user), svc: MonsterService = Depends(get_service)):
    if not user: return RedirectResponse(url="/", status_code=303)
    encounter = svc.search_encounter(user["id"])

    return templates.TemplateResponse(request, "search.html", {"user": user, "encounter": encounter, "toast": None})

@app.post("/search/catch", response_class=HTMLResponse)
async def catch_from_search(request: Request, template_id: int = Form(...), nickname: str = Form(""), user: Optional[dict] = Depends(get_current_user), svc: MonsterService = Depends(get_service)):
    if not user: return RedirectResponse(url="/", status_code=303)
    try:
        svc.catch_monster(user["id"], template_id, nickname)
        toast = "✅ Монстр пойман!"
        encounter = None
    except ValueError as e:
        toast = f"❌ {str(e)}"
        encounter = None
    
    return templates.TemplateResponse(request, "search.html", {"user": user, "encounter": encounter, "toast": toast})

@app.post("/search/pickup-item", response_class=HTMLResponse)
async def pickup_item_from_search(request: Request, template_id: int = Form(...), user: Optional[dict] = Depends(get_current_user), svc: MonsterService = Depends(get_service)):
    if not user: return RedirectResponse(url="/", status_code=303)
    try:
        svc.find_item(user["id"], template_id)
        toast = "✅ Предмет подобран!"
        encounter = None
    except ValueError as e:
        toast = f"❌ {str(e)}"
        encounter = None
    
    return templates.TemplateResponse(request, "search.html", {"user": user, "encounter": encounter, "toast": toast})

# === INVENTORY PAGE ===
@app.get("/inventory", response_class=HTMLResponse)
async def inventory_page(request: Request, user: Optional[dict] = Depends(get_current_user), svc: MonsterService = Depends(get_service)):
    if not user: return RedirectResponse(url="/", status_code=303)
    items = svc.get_inventory(user["id"])
    return templates.TemplateResponse(request, "inventory.html", {"user": user, "items": items, "toast": None})

@app.post("/inventory/{item_id}/use/", response_class=HTMLResponse)
async def use_item_action(item_id: int, request: Request, user: Optional[dict] = Depends(get_current_user), svc: MonsterService = Depends(get_service)):
    if not user: return RedirectResponse(url="/", status_code=303)
    try:
        svc.use_item(item_id, user["id"])
        toast = "✅ Предмет использован!"
    except ValueError as e:
        toast = f"❌ {str(e)}"
    items = svc.get_inventory(user["id"])
    return templates.TemplateResponse(request, "inventory.html", {"user": user, "items": items, "toast": toast})

# === API (для Swagger) ===
@app.get("/api/templates/monsters", response_model=list[MonsterTemplate], tags=["Шаблоны"])
def get_monster_templates(svc: MonsterService = Depends(get_service)):
    return svc.repo.get_all_templates()

@app.get("/api/monsters/{user_id}", response_model=list[CaughtMonsterSchema], tags=["Монстры"])
def list_monsters_api(user_id: int, svc: MonsterService = Depends(get_service)):
    return svc.repo.get_all_monsters(user_id)