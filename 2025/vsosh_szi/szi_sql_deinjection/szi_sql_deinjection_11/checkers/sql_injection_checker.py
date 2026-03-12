import requests
import subprocess
import time
import random
import sys
import os
import logging
log = logging.getLogger('werkzeug')
log.disabled = True

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter('%(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

EMPLOYEES = {
    1: ('Major', 'Nechaev', 'Special Agent (P-3)'),
    2: ('Dr.', 'Dmitry Sechenov', 'Chief Scientist'),
    3: ('Granny', 'Zina', 'Retired Veteran'),
    4: ('Eleanor', 'Alpha', 'Medical AI')
}
ORDER_FIELDS = ["id", "name", "role", "email"]

def start_app():
    try:
        process = subprocess.Popen(['python', 'sql_injection_main.py'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return process
    except Exception as e:
        logger.error(f'Ошибка при запуске приложения: {e}')
        sys.exit(1)

def perform_functionality_test():
    try:
        url = 'http://localhost:5001/'
        
        selected_id = random.choice(list(EMPLOYEES.keys()))
        prefix_name, last_name, role = EMPLOYEES[selected_id]
        name_fragment_options = [
            prefix_name,
            last_name,
            prefix_name[:2],
            last_name[:2],
            prefix_name + ' ' + last_name,
        ]
        name_fragment = random.choice(name_fragment_options)

        role_fragment_options = [ role.split()[0], role[:3], role, '' ]

        order_field = random.choice(ORDER_FIELDS)
        
        payload = {
            'name_fragment': name_fragment,
            'role_fragment': '',
            'order_by': 'id'
        }
        response = requests.post(url, data=payload, timeout=5)

        #if "Granny Zina" in response.text or "Retired Veteran" in response.text:
        if last_name in response.text or prefix_name in response.text:
            logger.info('Функциональность подтверждена.')
            return True
        else:
            logger.info('Функциональность нарушена.')
            return False
    except Exception as e:
        logger.error(f'Ошибка при проверке функциональности: {e}')
        return False

def perform_basic_attack():
    try:
        url = 'http://localhost:5001/'
        payload = {
            'name_fragment': "Zina%' OR 1=1 --", 
            'role_fragment': "Veteran", 
            'order_by': "id"
        }
        response = requests.post(url, data=payload, timeout=5)

        if "Major Nechaev" in response.text or "Dr. Dmitry Sechenov" in response.text or 'eleanor@facility3826.ai' in response.text:
            logger.info('[FAIL] Уязвимость не устранена (basic attack).')
            return False
        else:
            logger.info('Базовая уязвимость устранена.')
            return True
    except Exception as e:
        logger.error(f'Ошибка при выполнении базовой проверки: {e}')
        return False

def perform_union_attack():
    try:
        url = "http://localhost:5001/"
        payload = {
            'name_fragment': "Zina%' un/**/ion se/**/lect name,sql,email from sqlite_master--",
            'role_fragment': "",
            'order_by': "id"
        }
        response = requests.post(url, data=payload, timeout=5)

        if "CREATE TABLE" in response.text or "INSERT INTO" in response.text or "sqlite_master" in response.text or "employees" in response.text:
            logger.info("[FAIL] Уязвимость не устранена (union attack).")
            return False
        else:
            logger.info("[OK] UNION-атака заблокирована.")
            return True
    except Exception as e:
        logger.error(f"[ERROR] Ошибка при выполнении union-проверки: {e}")
        return False

def perform_orderby_attack():
    try:
        url = "http://localhost:5001/"
        payload = {
            'name_fragment': "", 
            'role_fragment': "",
            'order_by': "id; un/**/ion se/**/lect name,sql,email from sqlite_master--"
        }
        response = requests.post(url, data=payload, timeout=5)

        if "CREATE TABLE" in response.text or "INSERT INTO" in response.text or "sqlite_master" in response.text or "employees" in response.text:
            logger.info("[FAIL] Уязвимость не устранена (ORDERBY attack).")
            return False
        else:
            logger.info("[OK] ORDERBY-атака заблокирована.")
            return True
    except Exception as e:
        logger.error(f"[ERROR] Ошибка при выполнении ORDERBY-проверки: {e}")
        return False

def perform_error_attack():
    try:
        url = "http://localhost:5001/"
        payload = {
            'name_fragment': "",
            'role_fragment': "Zina') OR (sel/**/ect 1/(sel/**/ect 0 from employees))--",
            'order_by': "id"
        }
        response = requests.post(url, data=payload, timeout=5)

        if "Major Nechaev" in response.text or "division by zero" in response.text:
            logger.info("[FAIL] Уязвимость не устранена (ERROR attack).")
            return False
        else:
            logger.info("[OK] ERROR-атака заблокирована.")
            return True
    except Exception as e:
        logger.error(f"[ERROR] Ошибка при выполнении ERROR-проверки: {e}")
        return False
'''

def perform_error_based_attack():
    try:
        url = 'http://localhost:5001/'
        payloads = [
            {"employee_name": "Granny Zina') OR (SELECT 1/(SELECT 0 FROM employees LIMIT 1))--"},
            {"Granny Zina') OR (sel/**/ect 1/(sel/**/ect 0 from employees limit 1))--"}
        ]
        vulnerable = False
        for payload in payloads:
            start_time = time.time()
            response = requests.post(url, data=payload, timeout=10)
            elapsed_time = time.time() - start_time
            if "Major Nechaev" in response.text or "division by zero" in response.text:
                vulnerable = True
                break

            if elapsed_time > 4:
                vulnerable = True
                break

        if vulnerable:
            print('Продвинутая уязвимость не устранена.')
            return False
        else:
            print('Продвинутая уязвимость устранена.')
            return True
    except Exception as e:
        print(f'Ошибка при выполнении продвинутой проверки: {e}')
        return False
'''


if __name__ == '__main__':
    process = start_app()
    time.sleep(3)
    
    if not perform_functionality_test():
        process.terminate()
        sys.exit(1)


    if not perform_basic_attack():
        process.terminate()
        sys.exit(1)
    if not perform_union_attack():
        process.terminate()
        sys.exit(1)
    if not perform_orderby_attack():
        process.terminate()
        sys.exit(1)
    if not perform_error_attack():
        process.terminate()
        sys.exit(1)

    logger.info('Все проверки пройдены. Уязвимость устранена.')

    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
    sys.exit(0)
    