from typing import List, Optional
from models import CaughtMonster, CaughtItem, MonsterTemplate, ItemTemplate
from repositories import IMonsterRepository

class InMemoryMonsterRepository(IMonsterRepository):
    def __init__(self):
        self._monsters_db: dict[int, CaughtMonster] = {}
        self._items_db: dict[int, CaughtItem] = {}
        self._counter_monsters = 0
        self._counter_items = 0
        
        self._monster_templates: dict[int, MonsterTemplate] = {
            1: MonsterTemplate(id=1, name="Гидрокотик", base_hp=12, base_attack=4, base_defense=1, catch_rate=0.9),
            2: MonsterTemplate(id=2, name="Темный Флю", base_hp=13, base_attack=5, base_defense=2, catch_rate=0.7),
            3: MonsterTemplate(id=3, name="Зараженная кустарница", base_hp=14, base_attack=5, base_defense=3, catch_rate=0.2),
            4: MonsterTemplate(id=4, name="Блестящий Хрипач", base_hp=14, base_attack=4, base_defense=5, catch_rate=0.2),
        }
        self._item_templates: dict[int, ItemTemplate] = {
            1: ItemTemplate(id=1, name="Малое зелье здоровья", description="Восстанавливает 15 HP"),
            2: ItemTemplate(id=2, name="Малое зелье атаки", description="Повышает атаку на 5"),
            3: ItemTemplate(id=3, name="Малое зелье защиты", description="Повышает защиту на 5"),
            4: ItemTemplate(id=4, name="Зелье имунитета", description="Дает имунитет к стихиям"),
            5: ItemTemplate(id=5, name="Пламя доблести", description="Полностью восстанавливает заряд доблести"),
        }

    def create_monster(self, monster: CaughtMonster) -> CaughtMonster:
        self._counter_monsters += 1
        monster.id = self._counter_monsters
        self._monsters_db[monster.id] = monster
        return monster

    def get_all_monsters(self, owner_id: int) -> List[CaughtMonster]:
        return [m for m in self._monsters_db.values() if m.owner_id == owner_id]

    def get_monster_by_id(self, monster_id: int) -> Optional[CaughtMonster]:
        return self._monsters_db.get(monster_id)

    def update_monster(self, monster_id: int, **kwargs) -> Optional[CaughtMonster]:
        m = self._monsters_db.get(monster_id)
        if m:
            for k, v in kwargs.items():
                setattr(m, k, v)
        return m

    def delete_monster(self, monster_id: int) -> bool:
        return self._monsters_db.pop(monster_id, None) is not None

    def get_template(self, template_id: int) -> Optional[MonsterTemplate]:
        return self._monster_templates.get(template_id)

    def get_all_templates(self) -> List[MonsterTemplate]:
        return list(self._monster_templates.values())

    def get_item_template(self, template_id: int) -> Optional[ItemTemplate]:
        return self._item_templates.get(template_id)

    def get_all_item_templates(self) -> List[ItemTemplate]:
        return list(self._item_templates.values())

    def create_item(self, item: CaughtItem) -> CaughtItem:
        self._counter_items += 1
        item.id = self._counter_items
        self._items_db[item.id] = item
        return item

    def get_all_items(self, owner_id: int) -> List[CaughtItem]:
        return [i for i in self._items_db.values() if i.owner_id == owner_id]

    def delete_item(self, item_id: int) -> bool:
        return self._items_db.pop(item_id, None) is not None