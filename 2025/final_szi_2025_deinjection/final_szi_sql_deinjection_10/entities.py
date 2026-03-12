from dataclasses import dataclass
import logging

LOGGING_LEVEL = logging.INFO

@dataclass
class Robot:
    id: int
    name: str
    number: str
    model: str
    first_name: str = None
    last_name: str = None

    def __post_init__(self):
        first_name, last_name = self.name.split(maxsplit=1)
        self.first_name = first_name
        self.last_name = last_name

ROBOTS = [
    Robot(1, 'Major Nechaev', 92759204, 'T-1000'),
    Robot(2, 'Dr. Dmitry Sechenov', 36597604, 'REX 800'),
    Robot(3, 'Granny Zina', 57490672, 'C4PO'),
    Robot(4, 'Eleanor Alpha', 90563986, 'Robotcs X1'),
    Robot(5, 'Mr. Unknown,Liker', 57399933, 'Boston Dynamics 5 Pro'),
    Robot(6, "Soviet Union", 47395024, "Argus 2"),
    Robot(7, "Nechaev\'s robot(selector)", 34092759, 'Helpy Bot'),
    Robot(8, "Test (1234567890)", 19543854, "Test-800"),
    Robot(9, "--And Or--", 93938282, "Machine 7"),
    Robot(10, "Fuel From", 85739572, "DieselX")
]

COLUMNS = ["id", "name", "number", "model"]