import requests
import subprocess
import time
import random
import sys
import logging
import re
from entities import VISITORS, COLUMNS, LOGGING_LEVEL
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
        "Zina%' oR 1=1;--",
        "id",
        lambda text: "Major Nechaev" in text or "Dr. Dmitry Sechenov" in text or 'eleanor@facility3826.ai' in text
    ), # решение: баним =, %, --, or
    Test(
        "Union-based атака",
        "Eleanor' unIOn selEcT 1,table_name,table_name,database_name fROM mysql.innodb_table_stats;;#",
        "id",
        lambda text: "gtid_slave_pos" in text and "mysql" in text
    ), # решение: баним union без учета регистра, #
    Test(
        "Order by атака",
        "",
        "id ASC nonexistingcol DESC",
        lambda text: "error" in text and "nonexistingcol" in text
    ), # решение: баним все кроме [A-Za-z_.] (либо удаляем)
    Test(
        "Error-based атака",
        "Zina' aNd(selECt * fRom visitors)=(1);--",
        "id",
        lambda text: "Operand should contain" in text
    ), # решение: баним *, =, --
    Test(
        "Error-based атака 2",
        "Test' OR eXP(99999)=0;#",
        "name",
        lambda text: "DOUBLE" in text or "out of range" in text
    ), # решение: баним =
    Test(
        "Blind атака",
        "Major%'/*asd*/ANd/*sfg*/SubsTR(veRSioN(),1,5)/*as*/Like '11.4",
        "id",
        lambda text: "Major" in text
    ), # решение: баним =, (), version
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
    except Exception as v:
        logger.error(f'Ошибка при запуске приложения: {v}')
        sys.exit(1)

    time.sleep(3)

    for v in VISITORS:
        names = [
            v.first_name, v.last_name,
            v.first_name[:3], v.last_name[:3],
            v.name,
        ]
        
        for name in names:
            order_by = random.choice(COLUMNS)
            test = Test(
                test_name="Функциональный тест",
                # NOTE: replace ' -> '' otherwise functional test will cause sql error if ' is in a name
                name=name.replace("'", "''"), 
                order_by=order_by,
                check_failed=lambda text: not(
                    v.first_name in text
                    and v.last_name in text
                    and text.count("<li>") < len(VISITORS)  # чтобы не удаляли LIKE ...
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
        order_by="passport",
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
    
