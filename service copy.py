import math
import random
from models import CaughtMonster, CaughtItem
from repositories.interfaces import IMonsterRepository

class MonsterService:
    def __init__(self, repo: IMonsterRepository):
        self.repo = repo

    def _check_ownership(self, monster_id: int, owner_id: int) -> CaughtMonster:
        m = self.repo.get_monster_by_id(monster_id)
        if not m or m.owner_id != owner_id:
            raise ValueError("Монстр не найден или принадлежит другому владельцу")
        return m

    def search_encounter(self, owner_id: int) -> dict:
        # 70% шанс встретить монстра, 30% - найти предмет
        if random.random() < 0.7:
            template = random.choice(self.repo.get_all_templates())
            return {"type": "monster", "template": template.model_dump()}
        else:
            template = random.choice(self.repo.get_all_item_templates())
            return {"type": "item", "template": template.model_dump()}

    def catch_monster(self, owner_id: int, template_id: int, nickname: str) -> CaughtMonster:
        template = self.repo.get_template(template_id)
        if not template:
            raise ValueError("Шаблон монстра не найден")
        if random.random() > template.catch_rate:
            raise ValueError("Монстр сорвался! Попробуйте снова.")
            
        monster = CaughtMonster(
            owner_id=owner_id,
            template_id=template_id,
            nickname=nickname or template.name,
            current_hp=template.base_hp,
            current_atk=template.base_attack,
            current_dfs=template.base_defense,
            level=1
        )
        return self.repo.create_monster(monster)

    def get_monster(self, monster_id: int, owner_id: int) -> CaughtMonster:
        return self._check_ownership(monster_id, owner_id)

    def level_up(self, monster_id: int, owner_id: int) -> CaughtMonster:
        m = self._check_ownership(monster_id, owner_id)
        m.current_hp += int(4 * math.sqrt(m.level) * m.current_hp * 0.1)
        m.current_atk += int(3 * math.sqrt(m.level) * m.current_atk * 0.1)
        m.current_dfs += int(3 * math.sqrt(m.level) * m.current_dfs * 0.1)
        m.level += 1
        return self.repo.update_monster(monster_id, level=m.level, current_hp=m.current_hp, current_atk=m.current_atk, current_dfs=m.current_dfs)

    def rename_monster(self, monster_id: int, owner_id: int, new_name: str) -> CaughtMonster:
        m = self._check_ownership(monster_id, owner_id)
        m.nickname = new_name
        return self.repo.update_monster(monster_id, nickname=new_name)

    def release_monster(self, monster_id: int, owner_id: int) -> bool:
        self._check_ownership(monster_id, owner_id)
        return self.repo.delete_monster(monster_id)

    def find_item(self, owner_id: int, template_id: int) -> CaughtItem:
        template = self.repo.get_item_template(template_id)
        if not template:
            raise ValueError(f"Шаблон предмета с ID {template_id} не найден")
        
        item = CaughtItem(
            owner_id=owner_id,
            template_id=template.id,
            name=template.name
        )
        return self.repo.create_item(item)

    def get_inventory(self, owner_id: int) -> list[CaughtItem]:
        return self.repo.get_all_items(owner_id)

    def use_item(self, item_id: int, owner_id: int) -> dict:
        items = self.repo.get_all_items(owner_id)
        target = next((i for i in items if i.id == item_id), None)
        if not target:
            raise ValueError("Предмет не найден в инвентаре")
        self.repo.delete_item(item_id)
        return {"status": "used", "item_name": target.name}