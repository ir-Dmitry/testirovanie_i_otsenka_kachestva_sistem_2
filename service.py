import random
import math
from typing import Optional
from models import CaughtMonster, CaughtItem
from repositories.interfaces import IMonsterRepository

class MonsterService:
    def __init__(self, repo: IMonsterRepository):
        self.repo = repo

    # === AUTH ===
    def register_user(self, username: str, password: str) -> dict:
        if self.repo.get_user_by_username(username):
            raise ValueError("Пользователь уже существует")
        user = self.repo.create_user(username, password)
        return {"id": user.id, "username": user.username}

    def login_user(self, username: str, password: str) -> Optional[dict]:
        user = self.repo.get_user_by_username(username)
        if not user or user.password != password:
            return None
        return {"id": user.id, "username": user.username}

    # === SEARCH & CATCH ===
    def search_encounter(self, user_id: int) -> dict:
        if random.random() < 0.7:
            template = random.choice(self.repo.get_all_templates())
            return {"type": "monster", "template": template.model_dump()}
        else:
            template = random.choice(self.repo.get_all_item_templates())
            return {"type": "item", "template": template.model_dump()}

    def catch_monster(self, user_id: int, template_id: int, nickname: str) -> CaughtMonster:
        template = self.repo.get_template(template_id)
        if not template:
            raise ValueError("Шаблон монстра не найден")
        
        if random.random() > template.catch_rate:
            raise ValueError("Монстр сорвался!")
            
        monster = CaughtMonster(
            owner_id=user_id,
            template_id=template_id,
            nickname=nickname or template.name,
            current_hp=template.base_hp,
            current_atk=template.base_attack,
            current_dfs=template.base_defense,
            level=1
        )
        return self.repo.create_monster(monster)

    # === MONSTERS ===
    def level_up(self, monster_id: int, user_id: int) -> CaughtMonster:
        m = self.repo.get_monster_by_id(monster_id)
        if not m or m.owner_id != user_id:
            raise ValueError("Монстр не найден")
        
        m.level += 1
        m.current_hp += int(4 * math.sqrt(m.level) * m.current_hp * 0.1)
        m.current_atk += int(3 * math.sqrt(m.level) * m.current_atk * 0.1)
        m.current_dfs += int(3 * math.sqrt(m.level) * m.current_dfs * 0.1)
        
        return self.repo.update_monster(monster_id, level=m.level, current_hp=m.current_hp, current_atk=m.current_atk, current_dfs=m.current_dfs)

    def rename_monster(self, monster_id: int, user_id: int, new_name: str) -> CaughtMonster:
        m = self.repo.get_monster_by_id(monster_id)
        if not m or m.owner_id != user_id:
            raise ValueError("Монстр не найден")
        m.nickname = new_name
        return self.repo.update_monster(monster_id, nickname=new_name)

    def release_monster(self, monster_id: int, user_id: int) -> bool:
        m = self.repo.get_monster_by_id(monster_id)
        if not m or m.owner_id != user_id:
            raise ValueError("Монстр не найден")
        return self.repo.delete_monster(monster_id)

    # === INVENTORY ===
    def find_item(self, user_id: int, template_id: int) -> CaughtItem:
        template = self.repo.get_item_template(template_id)
        if not template:
            raise ValueError("Шаблон предмета не найден")
        item = CaughtItem(owner_id=user_id, template_id=template.id, name=template.name)
        return self.repo.create_item(item)

    def get_inventory(self, user_id: int) -> list[CaughtItem]:
        return self.repo.get_all_items(user_id)

    def use_item(self, item_id: int, user_id: int) -> dict:
        item = self.repo.get_item_by_id(item_id)
        if not item or item.owner_id != user_id:
            raise ValueError("Предмет не найден в инвентаре")
        self.repo.delete_item(item_id)
        return {"status": "used", "item_name": item.name}