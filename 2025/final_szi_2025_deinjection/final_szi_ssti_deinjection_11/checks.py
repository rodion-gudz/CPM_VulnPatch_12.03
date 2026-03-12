import re
import os
import tempfile
import shutil
import subprocess
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

forbidden_patterns = [
    re.compile(pattern, re.IGNORECASE) for pattern in [
        r'import\s+os\b',
        r'import\s+sys\b',
        r'import\s+subprocess\b',
        r'import\s+re\b',
        r'import\s+socket\b',
        r'import\s+shutil\b',
        r'import\s+pickle\b',
        r'import\s+shelve\b',
        r'import\s+base64\b',
        r'import\s+hashlib\b',
        r'importlib',
        r'eval\(',
        r'exec\(',
        r'open\(',
        r'socket\.',
        r'pickle\.',
        r'shelve\.',
        r'input\(',
        r'system\(',
        r'Popen\(',
        r'call\(',
        r'check_output\(',
        r'getoutput\(',
        r'os\.',
        r'sys\.',
        r'shutil\.',
        # r'__\w+__',
        r'\bexec\b',
        r'\beval\b',
        r'while\s+True',
    ]
]

def is_code_safe(code):
    for pattern in forbidden_patterns:
        if pattern.search(code):
            return False
    return True

def prepare_files(task_id: str, code: str, checker_script: str) -> str:
    temp_dir = tempfile.mkdtemp()
    code_file = os.path.join(temp_dir, 'ssti_request.py')
    # TODO: как-то разрешить редактировать только то, что действительно нужно (внутри коментов)

    with open(code_file, 'w') as f:
        f.write(code)
    logger.info("Исправленный код записан в временную директорию.")

    task_files_dir = os.path.join('task_files', task_id)
    if os.path.exists(task_files_dir):
        for file_name in os.listdir(task_files_dir):
            full_file_name = os.path.join(task_files_dir, file_name)
            if os.path.isfile(full_file_name) and file_name != 'ssti_request.py':
                shutil.copy(full_file_name, temp_dir)
                logger.info(f"Скопирован файл: {file_name}")
            elif os.path.isdir(full_file_name):
                shutil.copytree(full_file_name, os.path.join(temp_dir, file_name), dirs_exist_ok=True)
                logger.info(f"Скопирована директория: {file_name}")

    if os.path.exists(checker_script):
        shutil.copy(checker_script, temp_dir)
        logger.info(f"Скрипт проверки {checker_script} скопирован в temp_dir.")
    else:
        logger.warning("Скрипт проверки не найден.")
        return ""
    
    return temp_dir


def run_checks(task_id: str, code: str, task: dict) -> tuple[bool, str]:
    logger.info(f"Запускаем проверку для задания: {task_id}")
    checker_path = task['checker']
    checker_script_name = os.path.basename(checker_path)
    temp_dir = None
    try:
        temp_dir = prepare_files(task_id, code, checker_path)

        logger.info(f"Запускаем скрипт проверки: {checker_script_name}")
        result = subprocess.run(
            ['python3', checker_script_name],
            cwd=temp_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=20,
        )

        output = result.stdout.decode() + result.stderr.decode()

        logger.info(f"Результат проверки:\n{output}")
        if result.returncode == 0 and 'Все проверки пройдены.' in output:
            return True, output
        else:
            fail_lines = []
            for line in output.splitlines():
                line = line.strip()
                if line.startswith('[FAIL]'):
                    fail_lines.append(line)  
            
            if fail_lines:
                detail_errors = "<br>".join(fail_lines)
                return False, f"Найдены ошибки:<br>{detail_errors}"
                # return False, f"Найдены ошибки:<br>{detail_errors}{output}"
            else:
                return False, output

    except subprocess.TimeoutExpired:
        logger.error("Превышено время выполнения проверки.")
        return False, 'Превышено время выполнения проверки.'
    except MemoryError:
        logger.error("Превышено ограничение по памяти.")
        return False, 'Превышено ограничение по памяти.'
    except Exception as e:
        logger.exception(f"Ошибка при выполнении проверки")
        return False, f'Ошибка при выполнении проверки'
    finally:
        if temp_dir and os.path.exists(temp_dir):
            logger.info("Удаляем временную директорию.")
            shutil.rmtree(temp_dir)
