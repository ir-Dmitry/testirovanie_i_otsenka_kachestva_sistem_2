from service import MonsterService
from repositories import IMonsterRepository
from repositories import SQLiteMonsterRepository
from fastapi import FastAPI, Depends, HTTPException
from models import CaughtMonsterSchema, CaughtItemSchema, MonsterTemplate, ItemTemplate
from contextlib import asynccontextmanager

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     app.state.repo = InMemoryMonsterRepository()
#     yield

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.repo = SQLiteMonsterRepository()
    yield

app = FastAPI(lifespan=lifespan)

def get_repo() -> IMonsterRepository:
    return app.state.repo

def get_service(repo: IMonsterRepository = Depends(get_repo)) -> MonsterService:
    return MonsterService(repo)

# === Шаблоны ===
@app.get("/templates/monsters", response_model=list[MonsterTemplate], tags=["Шаблоны"])
def get_monster_templates(svc: MonsterService = Depends(get_service)):
    """Выводит шаблоны всех доступных монстров."""
    return svc.repo.get_all_templates()

@app.get("/templates/items", response_model=list[ItemTemplate], tags=["Шаблоны"])
def get_item_templates(svc: MonsterService = Depends(get_service)):
    """Выводит шаблоны всех доступных предметов."""
    return svc.repo.get_all_item_templates()

# === Поиск и поимка ===
@app.get("/search/{owner_id}", tags=["Поиск"])
def search(owner_id: int, svc: MonsterService = Depends(get_service)):
    """Проводит поиск монстра/предмета."""
    return svc.search_encounter(owner_id)

@app.post("/search/find-item/{owner_id}", response_model=CaughtItemSchema, tags=["Поиск"])
def find_item(owner_id: int, template_id: int, svc: MonsterService = Depends(get_service)):
    """Получает предмет аватару."""
    try:
        return svc.find_item(owner_id, template_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.post("/catch/", response_model=CaughtMonsterSchema, tags=["Поиск"])
def catch_monster(owner_id: int, template_id: int, nickname: str = "", svc: MonsterService = Depends(get_service)):
    """Получает монстра аватару."""
    try:
        return svc.catch_monster(owner_id, template_id, nickname)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# === Инвентарь ===
@app.get("/inventory/{owner_id}", response_model=list[CaughtItemSchema], tags=["Инвентарь"])
def get_inventory(owner_id: int, svc: MonsterService = Depends(get_service)):
    """Проверяет инвентарь."""
    return svc.get_inventory(owner_id)

@app.post("/inventory/{item_id}/use/", tags=["Инвентарь"])
def use_item(item_id: int, owner_id: int, svc: MonsterService = Depends(get_service)):
    """Использует предмет инвентаря."""
    try:
        return svc.use_item(item_id, owner_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

# === Монстры ===
@app.get("/monsters/{owner_id}", response_model=list[CaughtMonsterSchema], tags=["Монстры"])
def list_monsters(owner_id: int, svc: MonsterService = Depends(get_service)):
    """Выводит всех монстров аватара."""
    return svc.repo.get_all_monsters(owner_id)

@app.get("/monsters/{monster_id}/details/", response_model=CaughtMonsterSchema, tags=["Монстры"])
def get_monster_details(monster_id: int, owner_id: int, svc: MonsterService = Depends(get_service)):
    """Выводит детальное описание монстра аватара."""
    try:
        return svc.get_monster(monster_id, owner_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.put("/monsters/{monster_id}/level-up/", response_model=CaughtMonsterSchema, tags=["Монстры"])
def level_up(monster_id: int, owner_id: int, svc: MonsterService = Depends(get_service)):
    """Повышает уровень монстра аватара."""
    try:
        return svc.level_up(monster_id, owner_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.put("/monsters/{monster_id}/rename/", response_model=CaughtMonsterSchema, tags=["Монстры"])
def rename(monster_id: int, owner_id: int, new_name: str, svc: MonsterService = Depends(get_service)):
    """Переименовывает монстра аватара."""
    try:
        return svc.rename_monster(monster_id, owner_id, new_name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.delete("/monsters/{monster_id}/", tags=["Монстры"])
def release(monster_id: int, owner_id: int, svc: MonsterService = Depends(get_service)):
    """Отпускает монстра аватара."""
    try:
        if svc.release_monster(monster_id, owner_id):
            return {"status": "deleted"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"status": "failed"}