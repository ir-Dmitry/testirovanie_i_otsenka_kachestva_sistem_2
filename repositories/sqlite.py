import sqlite3
from typing import List, Optional
from models import CaughtMonster, CaughtItem, MonsterTemplate, ItemTemplate, User
from repositories.interfaces import IMonsterRepository

class SQLiteMonsterRepository(IMonsterRepository):
    def __init__(self, db_path: str = "monster_game.db"):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self):
        with self._get_conn() as conn:
            cur = conn.cursor()
            
            # Таблица пользователей с паролями
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )
            """)

            # Справочники
            cur.execute("""
                CREATE TABLE IF NOT EXISTS monster_templates (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    base_hp INTEGER NOT NULL,
                    base_attack INTEGER NOT NULL,
                    base_defense INTEGER NOT NULL,
                    catch_rate REAL NOT NULL
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS item_templates (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT
                )
            """)

            # Пойманные монстры
            cur.execute("""
                CREATE TABLE IF NOT EXISTS caught_monsters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    owner_id INTEGER NOT NULL,
                    template_id INTEGER NOT NULL,
                    nickname TEXT DEFAULT '',
                    current_hp INTEGER DEFAULT 0,
                    current_atk INTEGER DEFAULT 0,
                    current_dfs INTEGER DEFAULT 0,
                    level INTEGER DEFAULT 1,
                    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (template_id) REFERENCES monster_templates(id)
                )
            """)

            # Предметы
            cur.execute("""
                CREATE TABLE IF NOT EXISTS caught_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    owner_id INTEGER NOT NULL,
                    template_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (template_id) REFERENCES item_templates(id)
                )
            """)

            # Заполнение справочников
            cur.execute("SELECT COUNT(*) FROM monster_templates")
            if cur.fetchone()[0] == 0:
                cur.executemany("INSERT INTO monster_templates VALUES (?,?,?,?,?,?)", [
                    (1, "Гидрокотик", 12, 4, 1, 0.9),
                    (2, "Темный Флю", 13, 5, 2, 0.7),
                    (3, "Зараженная кустарница", 14, 5, 3, 0.2),
                    (4, "Блестящий Хрипач", 14, 4, 5, 0.2),
                ])
            
            cur.execute("SELECT COUNT(*) FROM item_templates")
            if cur.fetchone()[0] == 0:
                cur.executemany("INSERT INTO item_templates VALUES (?,?,?)", [
                    (1, "Малое зелье здоровья", "Восстанавливает 15 HP"),
                    (2, "Малое зелье атаки", "Повышает атаку на 5"),
                    (3, "Малое зелье защиты", "Повышает защиту на 5"),
                    (4, "Зелье иммунитета", "Дает иммунитет к стихиям"),
                    (5, "Пламя доблести", "Восстанавливает заряд доблести"),
                ])
            
            conn.commit()

    # === USERS / AUTH ===
    def create_user(self, username: str, password: str) -> User:
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            return User(id=cur.lastrowid, username=username, password=password)

    def get_user_by_username(self, username: str) -> Optional[User]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return User(**dict(row)) if row else None

    def get_user(self, user_id: int) -> Optional[User]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return User(**dict(row)) if row else None

    def get_all_users(self) -> List[User]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM users").fetchall()
        return [User(**dict(r)) for r in rows]

    # === MONSTERS ===
    def create_monster(self, monster: CaughtMonster) -> CaughtMonster:
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO caught_monsters (owner_id, template_id, nickname, current_hp, current_atk, current_dfs, level) VALUES (?,?,?,?,?,?,?)",
                (monster.owner_id, monster.template_id, monster.nickname, monster.current_hp, monster.current_atk, monster.current_dfs, monster.level)
            )
            monster.id = cur.lastrowid
            conn.commit()
        return monster

    def get_monster_by_id(self, monster_id: int) -> Optional[CaughtMonster]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM caught_monsters WHERE id = ?", (monster_id,)).fetchone()
        return CaughtMonster(**dict(row)) if row else None

    def get_all_monsters(self, owner_id: int) -> List[CaughtMonster]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM caught_monsters WHERE owner_id = ?", (owner_id,)).fetchall()
        return [CaughtMonster(**dict(r)) for r in rows]

    def update_monster(self, monster_id: int, **kwargs) -> Optional[CaughtMonster]:
        if not kwargs: return None
        set_clause = ", ".join(f"{k} = ?" for k in kwargs.keys())
        values = list(kwargs.values()) + [monster_id]
        with self._get_conn() as conn:
            conn.execute(f"UPDATE caught_monsters SET {set_clause} WHERE id = ?", values)
            conn.commit()
        return self.get_monster_by_id(monster_id)

    def delete_monster(self, monster_id: int) -> bool:
        with self._get_conn() as conn:
            conn.execute("DELETE FROM caught_monsters WHERE id = ?", (monster_id,))
            return conn.total_changes > 0

    # === TEMPLATES ===
    def get_template(self, template_id: int) -> Optional[MonsterTemplate]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM monster_templates WHERE id = ?", (template_id,)).fetchone()
        return MonsterTemplate(**dict(row)) if row else None

    def get_all_templates(self) -> List[MonsterTemplate]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM monster_templates").fetchall()
        return [MonsterTemplate(**dict(r)) for r in rows]

    # === ITEMS ===
    def get_item_template(self, template_id: int) -> Optional[ItemTemplate]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM item_templates WHERE id = ?", (template_id,)).fetchone()
        return ItemTemplate(**dict(row)) if row else None

    def get_all_item_templates(self) -> List[ItemTemplate]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM item_templates").fetchall()
        return [ItemTemplate(**dict(r)) for r in rows]

    def create_item(self, item: CaughtItem) -> CaughtItem:
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO caught_items (owner_id, template_id, name) VALUES (?,?,?)", (item.owner_id, item.template_id, item.name))
            item.id = cur.lastrowid
            conn.commit()
        return item

    def get_all_items(self, owner_id: int) -> List[CaughtItem]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM caught_items WHERE owner_id = ?", (owner_id,)).fetchall()
        return [CaughtItem(**dict(r)) for r in rows]

    def delete_item(self, item_id: int) -> bool:
        with self._get_conn() as conn:
            conn.execute("DELETE FROM caught_items WHERE id = ?", (item_id,))
            return conn.total_changes > 0

    def get_item_by_id(self, item_id: int) -> Optional[CaughtItem]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM caught_items WHERE id = ?", (item_id,)).fetchone()
        return CaughtItem(**dict(row)) if row else None