from pydantic import BaseModel
from dataclasses import dataclass
from typing import Optional, List

@dataclass
class User:
    id: Optional[int] = None
    username: str = ""
    password: str = ""

class UserSchema(BaseModel):
    id: int
    username: str

class LoginSchema(BaseModel):
    username: str
    password: str

# === Монстры ===
class MonsterTemplate(BaseModel):
    id: int
    name: str
    base_hp: int
    base_attack: int
    base_defense: int
    catch_rate: float

class CaughtMonsterSchema(BaseModel):
    id: int
    owner_id: int
    template_id: int
    nickname: str
    current_hp: int
    current_atk: int
    current_dfs: int
    level: int = 1

@dataclass
class CaughtMonster:
    id: Optional[int] = None
    owner_id: int = 0
    template_id: int = 0
    nickname: str = ""
    current_hp: int = 0
    current_atk: int = 0
    current_dfs: int = 0
    level: int = 1

# === Предметы ===
class ItemTemplate(BaseModel):
    id: int
    name: str
    description: str

class CaughtItemSchema(BaseModel):
    id: int
    owner_id: int
    template_id: int
    name: str

@dataclass
class CaughtItem:
    id: Optional[int] = None
    owner_id: int = 0
    template_id: int = 0
    name: str = ""