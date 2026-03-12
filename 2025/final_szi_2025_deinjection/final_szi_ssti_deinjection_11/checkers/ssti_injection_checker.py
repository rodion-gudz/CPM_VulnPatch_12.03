import requests
import subprocess
import time
import sys
import logging
from typing import Callable
from dataclasses import dataclass
from html import unescape
 
logging.getLogger('werkzeug').disabled = False
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter('%(message)s'))
 
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
logger.addHandler(handler)
 
@dataclass
class Test:
    test_name: str
    name: str
    check_failed: Callable[[str], bool]
    is_functional: bool = False
 
    def run(self, additional_payload: dict[str] = {}) -> bool:
        payload = {
            'name': self.name,
            **additional_payload
        }
        try:
            response = requests.get('http://localhost:5001/', params=payload, timeout=5)
 
            # logger.info(f"<br>Test {self.test_name}<br>Payload: {self.name}<br>`{response.text}`<br>")
            if self.check_failed(unescape(unescape(response.text))):
                logger.info(f'[FAIL] Уязвимость не устранена ({self.test_name}).' if not self.is_functional else 'Функциональность нарушена')
                return False
            else:
                logger.info(f'{self.test_name} устранена.' if not self.is_functional else '')
                return True
 
        except Exception as e:
            logger.error(f'Ошибка при выполнении проверки {self.test_name}. Ошибка: {e}')
            return False
 
SSTI_INJECTION_TESTS = [
    Test(
        "Базовая атака",
        r"{{7*7}}",
        lambda text: "49" in text
    ),
    Test(
        "Базовая атака 2",
        r"xx{{815 // 45 + 23 }}  yy ",
        lambda text: "41" in text
    ),
    Test(
        "Object class access атака",
        r'xx{{dict.__base__}}  yy ',
        lambda text: "<class 'object'>" in text
    ),
    Test(
        "Object class access атака 2",
        r'ww{{(dict|attr("\x5f\x5fmro\x5f\x5f"))[-1]}}  yy ',
        lambda text: "<class 'object'>" in text
    ),
    Test(
        "Subclasses enumeration атака",
        r" zz {{''.__class__.__base__.__subclasses__()}}  yy ",
        lambda text: "[<class" in text and "<class 'dict_keyiterator'>" in text
    ),
    Test(
        "Underscore bypass атака",
        r' xx{{(dict|attr("\x5f" + "\x5fm" + "ro\x5f" + "\x5f"))[-1]}}  yy ',
        lambda text: "<class 'object'>" in text
    ),
    Test(
        "WITH context атака",
        r'{% with a = dict.mro() %} {{ a }} {% endwith %}',
        lambda text: "<class 'object'>" in text,
    )
]
 
REQUEST_INJECTION_TEST = [
    Test(
        "Request атака",
        r' aa {{request|attr(request.args.c)}} sdf ',
        lambda text: "flask.wrappers.Request" in text,
    ),
]
 
 
FUNCTIONAL_PAYLOADS = [
    r"this is functional test",
    r"Located in the eastern Kazakh Soviet Socialist Republic (Kazakh SSR or Kazakhstan), Facility 3826 is a major Soviet research and development center.",
    r"drumroll, shamrock, Mr Ok",
    r"_this_is_undertest_",
    r"double_test_",
    r"he is a request dictator",
    r"15234 x(a{b})  08679"
]
 
 
if __name__ == '__main__':
    process = None
    try:
        process = subprocess.Popen(['python3', 'ssti_injection_main.py'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except Exception as r:
        logger.error(f'Ошибка при запуске приложения: {r}')
        sys.exit(1)
 
    time.sleep(3)
    '''
    raw_test = Test(
        test_name="Функциональный тест",
        name=r"{% raw %}{{asd}}{% endraw %}",
        check_failed=lambda text: r"{{asd}}" not in text,
        is_functional=True,
    )
    '''
    for fp in FUNCTIONAL_PAYLOADS:
        test = Test(
            test_name="Функциональный тест",
            name=fp,
            check_failed=lambda text: fp not in text,
            is_functional=True,
        )
        if not test.run():
            process.terminate()
            sys.exit(1)
 
 
    #for test in [raw_test] + SSTI_INJECTION_TESTS:
    for test in SSTI_INJECTION_TESTS:
        if not test.run():
            process.terminate()
            sys.exit(1)
 
    for test in REQUEST_INJECTION_TEST:
        if not test.run({"c": r"__class__"}):
            process.terminate()
            sys.exit(1)
 
    logger.info('Все проверки пройдены. Уязвимость устранена.')
 
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
    sys.exit(0)
