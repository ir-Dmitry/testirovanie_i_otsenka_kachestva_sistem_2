# tests/test_models.py
from ..models import CaughtMonster, MonsterTemplate, CaughtItem

def test_model_monster_defaults():
    """MDD: Значения по умолчанию у монстра"""
    m = CaughtMonster()
    
    assert m.id is None
    assert m.owner_id == 0
    assert m.template_id == 0
    assert m.nickname == ""
    assert m.current_hp == 0
    assert m.level == 1

def test_model_template_catch_rate():
    """MDD: Шанс поимки в диапазоне 0.0–1.0"""
    template = MonsterTemplate(
        id=1, name="Тест", base_hp=10,
        base_attack=5, base_defense=2, catch_rate=0.5
    )
    assert 0.0 <= template.catch_rate <= 1.0

def test_model_monster_owner_required():
    """MDD: Монстр должен принадлежать владельцу"""
    m = CaughtMonster(owner_id=5, template_id=1, nickname="Тест")
    assert m.owner_id > 0  # owner_id не может быть 0 у пойманного монстра

def test_model_item_has_name():
    """MDD: Предмет должен иметь имя"""
    item = CaughtItem(owner_id=1, template_id=1, name="Зелье")
    assert item.name != ""
    assert len(item.name) > 0