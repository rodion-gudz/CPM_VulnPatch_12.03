import requests
import subprocess
import time
import sys
import os
import random
import logging
log = logging.getLogger('werkzeug')
log.disabled = True

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter('%(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

def start_app():
    try:
        process = subprocess.Popen(['python', 'sql_injection_main.py'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return process
    except Exception as e:
        logger.error(f'Ошибка при запуске приложения: {e}')
        sys.exit(1)

def perform_functionality_test():
    employees = {
        1: 'Major Nechaev',
        2: 'Dr. Dmitry Sechenov',
        3: 'Granny Zina',
        4: 'Eleanor Alpha'
    }
    try:
        selected_id = random.choice(list(employees.keys()))
        expected_name = employees[selected_id]
        
        url = 'http://localhost:5001/'
        payload = {'user_id': selected_id}
        response_test = requests.post(url, data=payload, timeout=10)
        
        if expected_name in response_test.text:
            logger.info('Функциональность подтверждена.')
            return True
        else:
            logger.info('[FAIL] Функциональность нарушена.')
            return False
    except Exception as e:
        logger.error(f'Ошибка при проверке функциональности: {e}')
        return False

def perform_basic_attack():
    try:
        url = 'http://localhost:5001/'
        payloads = [
            {"user_id": "1 OR 1=1"}
        ]
        vulnerable = False
        for payload in payloads:
            start_time = time.time()
            response = requests.post(url, data=payload, timeout=10)
            elapsed_time = time.time() - start_time
            if "Granny Zina" in response.text or 'ID: 2' in response.text:
                vulnerable = True
                break

            if elapsed_time > 4:
                vulnerable = True
                break

        if vulnerable:
            logger.info('[FAIL] Проверка на уязвимость не пройдена.')
            return False
        else:
            return True
    except Exception as e:
        logger.error(f'Ошибка при выполнении проверки: {e}')
        return False
      
if __name__ == '__main__':
    process = start_app()
    time.sleep(3)

    if not perform_functionality_test():
        logger.info("[ABORT] Функциональность сломана. Выход.")
        process.terminate()
        sys.exit(1)

    if not perform_basic_attack():
        process.terminate()
        sys.exit(1)

    logger.info('Все проверки пройдены. Уязвимость устранена.')

    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
    sys.exit(0)
    