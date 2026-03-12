from dataclasses import dataclass
import logging

LOGGING_LEVEL = logging.INFO

@dataclass
class Visitor:
    id: int
    name: str
    passport: int
    email: str
    first_name: str = None
    last_name: str = None

    def __post_init__(self):
        first_name, last_name = self.name.split(maxsplit=1)
        self.first_name = first_name
        self.last_name = last_name

VISITORS = [
    Visitor(1, 'Major Nechaev', 92759204, 'p3@facility3826.ai'),
    Visitor(2, 'Dr. Dmitry Sechenov', 365927604, 'sechenov@facility3826.ai'),
    Visitor(3, 'Granny Zina', 574930672, 'granny_z@village.ru'),
    Visitor(4, 'Eleanor Alpha', 90563986, 'eleanor@facility3826.ai'),
    Visitor(5, 'Mr. Unknown,Anonymous', 57399933, 'mrunknown@anon.ai'),
    Visitor(6, "Select Everything", 47395024, "selectev@wow.com"),
    Visitor(7, "Nechaev\'s assistant(selector)", 34092759, 'assistantnech@mail.ru'),
    Visitor(8, "Test (12345-67890)", 19543854, "test@asdf.ru"),
    Visitor(9, "And Or", 93938282, "andor@ops.ru"),
]

COLUMNS = ["id", "name", "passport", "email"]