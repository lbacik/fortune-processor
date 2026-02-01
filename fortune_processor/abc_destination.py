from abc import ABC
from typing import List

from fortune_processor.fortune import Fortune


class AbstractDestination(ABC):

    _name: str = ''

    def __init__(self) -> None:
        self.options: dict = {}

    def set_options(self, options: dict) -> None:
        self.options = options

    def test_connection(self):
        pass

    def init(self):
        pass

    def populate(self, fortune_list: List[Fortune]):
        pass

    @classmethod
    def name(cls) -> str:
        return cls._name
