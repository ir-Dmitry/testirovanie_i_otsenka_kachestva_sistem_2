# tests/test_features.py

from ..repositories import InMemoryMonsterRepository
from ..service import MonsterService

def test_feature_catch_monster():
    """FDD: Поимка монстра"""
    repo = InMemoryMonsterRepository()
    service = MonsterService(repo)
    
    monster = service.catch_monster(owner_id=1, template_id=1, nickname="Бобик")
    
    assert monster.id == 1
    assert monster.owner_id == 1
    assert monster.nickname == "Бобик"
    assert monster.level == 1

def test_feature_level_up():
    """FDD: Прокачка монстра"""
    repo = InMemoryMonsterRepository()
    service = MonsterService(repo)
    
    monster = service.catch_monster(1, 1, "Тест")
    old_hp = monster.current_hp
    updated = service.level_up(monster.id)
    
    assert updated.level == 2
    assert updated.current_hp > old_hp

def test_feature_release_monster():
    """FDD: Отпуск монстра"""
    repo = InMemoryMonsterRepository()
    service = MonsterService(repo)
    
    monster = service.catch_monster(1, 1, "Тест")
    result = service.release_monster(monster.id)
    
    assert result == True
    assert service.repo.get_monster_by_id(monster.id) is None

def test_feature_search_encounter():
    """FDD: Поиск встречи (монстр или предмет)"""
    repo = InMemoryMonsterRepository()
    service = MonsterService(repo)
    
    encounter = service.search_encounter(owner_id=1)
    
    assert "type" in encounter
    assert encounter["type"] in ["monster", "item"]
    assert "template" in encounter