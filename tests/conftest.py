# tests/conftest.py
import pytest
from ..repositories import InMemoryMonsterRepository
from ..service import MonsterService

import sys
from pathlib import Path

root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

from repositories.memory import InMemoryMonsterRepository
from service import MonsterService

@pytest.fixture
def repo():
    return InMemoryMonsterRepository()

@pytest.fixture
def service(repo):
    return MonsterService(repo)