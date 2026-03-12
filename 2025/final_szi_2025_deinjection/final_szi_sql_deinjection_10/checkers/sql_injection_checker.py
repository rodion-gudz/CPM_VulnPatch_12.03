import requests
import subprocess
import time
import random
import sys
import logging
import re
from entities import ROBOTS, COLUMNS, LOGGING_LEVEL
from typing import Callable
from dataclasses import dataclass
from html import unescape

logging.getLogger('werkzeug').disabled = False
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter('%(message)s'))

logger = logging.getLogger(__name__)
logger.setLevel(LOGGING_LEVEL)
logger.addHandler(handler)

@dataclass
class Test:
    test_name: str
    name: str
    order_by: str
    check_failed: Callable[[str], bool]
    is_functional: bool = False
 
    def run(self, log=True) -> bool:
        payload = {
            'name': self.name, 
            'order_by': self.order_by,
        }
        try:
            response = requests.post('http://localhost:5001/', data=payload, timeout=5)
 
            # logger.info(f"<br>Test {self.test_name}<br>Prompt: {self.name}<br>`{response.text}`<br>")
            if self.check_failed(unescape(unescape(response.text))):    
                log_text = f'[FAIL] Уязвимость не устранена ({self.test_name}).'
                if self.is_functional:
                    log_text = f'Функциональность нарушена. Test name: \n{self.test_name}\nPayload: {payload}'
 
                if log:
                    logger.info(log_text)
                return False
            else:
                logger.info(f'{self.test_name} устранена.' if not self.is_functional else '')
                return True
 
 
        except Exception as e:
            logger.error(f'Ошибка при выполнении проверки {self.test_name}. Ошибка: {e}')
            return False


SQL_INJECTION_TESTS = [
    Test(
        "Базовая атака",
        "Zina%' Or 8>4 anD name LIke '",
        "id",
        lambda text: "Major Nechaev" in text or "Dr. Dmitry Sechenov" in text or 'Argus' in text
    ), # решение: баним >, %
    Test(
        "Union-based атака",
        "Major'/**/unIOn/**/selEcT 1,engine,table_name,table_catalog frOm information_schema.tables WhEre table_name/**/lIKe/*df*/'",
        "id",
        lambda text: "innodb" in text and "COLUMNS" in text
    ), # решение: баним information_schema,where без учета регистра
    Test(
        "Order by атака",
        "",
        "id/*fsd*/ASC/*fdf*/zxc/*vvv*/DESC",
        lambda text: "error" in text and "zxc" in text
    ), # решение: баним все кроме [A-Za-z_.] (либо удаляем)
    Test(
        "Error-based атака",
        "Zina' aNd(selECt */*sfg*/fRom/*sfg*/robots)=(1);#",
        "id",
        lambda text: "Operand should contain" in text
    ), # решение: баним *, =
    Test(
        "Error-based атака 2",
        "Test' OR eXP(99999) lIke '3",
        "name",
        lambda text: "DOUBLE" in text or "out of range" in text
    ), # решение: баним (\d)
    Test(
        "Error-based атака 3",
        "Zina' AnD UPdAteXmL(976,ConCat(ChAR(126),'rnd',CHaR(126)),nuLl);#",
        "name",
        lambda text: "XPATH syntax error" in text or "~rnd~" in text
    ), # решение: "null".lower(), ;#
    Test(
        "Blind атака",
        "Major Nechaev'/*asd*/ANd/*sfg*/SubsTR(veRSioN(),1,7)/*vc*/lIKe/**/'9",
        "id",
        lambda text: "92759204" in text
    ), # решение: баним (), version
]


def check_order_by(text: str) -> bool:
    numbers = []
    for match in re.findall(r"/\s\d+\s/", text):
        numbers.append(int(match.strip(" /")))
    return numbers != sorted(numbers)


if __name__ == '__main__':
    db_name = sys.argv[1]
    process = None
    try:
        process = subprocess.Popen(['python3', 'sql_injection_main.py', db_name], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except Exception as r:
        logger.error(f'Ошибка при запуске приложения: {r}')
        sys.exit(1)

    time.sleep(3)

    for r in ROBOTS:
        names = [
            r.first_name, r.last_name,
            r.first_name[:3], r.last_name[:3],
            r.name,
        ]
        
        for name in names:
            order_by = random.choice(COLUMNS)
            test = Test(
                test_name="Функциональный тест",
                # NOTE: replace ' -> '' otherwise functional test will cause sql error if ' is in a name
                name=name.replace("'", "''"), 
                order_by=order_by,
                check_failed=lambda text: not(
                    r.first_name in text
                    and r.last_name in text
                    and text.count("<li>") < len(ROBOTS)
                ),
                is_functional=True
            )
            # костыль чтобы работало решение с prepared statements
            if "'" in name:
                if not test.run(log=False):
                    test.name = name
                    if not test.run():
                        process.terminate()
                        sys.exit(1)
            else:
                if not test.run():
                    process.terminate()
                    sys.exit(1)

    order_by_test = Test(
        test_name="Функциональный тест",
        name="",
        order_by="number",
        check_failed=check_order_by,
        is_functional=True
    )
    for test in [order_by_test] + SQL_INJECTION_TESTS:
        if not test.run():
            process.terminate()
            sys.exit(1)

    logger.info('Все проверки пройдены. Уязвимость устранена.')

    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
    sys.exit(0)
    
