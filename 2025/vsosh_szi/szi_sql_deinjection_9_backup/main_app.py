from flask import Flask, request, render_template, redirect, url_for, session
import os
import tempfile
import shutil
import re
import subprocess
import ast
import sys
import logging
log = logging.getLogger('werkzeug')
log.disabled = True


logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


cli = sys.modules['flask.cli']
cli.show_server_banner = lambda *x: None

app = Flask(__name__)
app.secret_key = 'supersecretkey'

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 

TASKS = {
    'sql_injection': {
        'title': 'Устранение SQL-инъекции',
        'description': 'Найдите и исправьте уязвимость SQL-инъекции в коде приложения. Необходимо исправить функцию get_user_by_id',
        'template_file': 'task_files/sql_injection/sql_request.py', 
        'checker': 'checkers/sql_injection_checker.py'
    },
}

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
        r'__\w+__',
        r'\bexec\b',
        r'\beval\b',
        r'while\s+True',
        r'for\s+\w+\s+in\s+\w+',
    ]
]

def is_code_safe(code):
    for pattern in forbidden_patterns:
        if pattern.search(code):
            return False
    return True



@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        task_id = request.form.get('task')
        session['task_id'] = task_id
        session.pop('code', None)
        return redirect(url_for('editor'))
    return render_template('index.html', tasks=TASKS)


@app.route('/editor', methods=['GET', 'POST'])
def editor():
    task_id = session.get('task_id')
    if not task_id or task_id not in TASKS:
        return redirect(url_for('index'))
    task = TASKS[task_id]

    if 'code' not in session:
        with open(task['template_file'], 'r') as f:
            session['code'] = f.read()

    code = session['code']
    message = ''

    if request.method == 'POST':
        code = request.form.get('code', '')[:10000]
        session['code'] = code

        if is_code_safe(code):
            success, output = run_checks(task_id, task, code)
            if success:
                flag = get_flag(task_id)
                message = f"<span class='success'>Поздравляем! Проверка пройдена. Ваш флаг: {flag}</span>"
            else:
                message = f"<span class='error'>{output}</span>"
                # message = f"<span class='error'>Проверка НЕ пройдена:<br>{output}</span>"
        else:
            message = "<span class='error'>Ваш код содержит недопустимые конструкции!</span>"

    return render_template('editor.html', code=code, message=message, task=task)


@app.route('/reset', methods=['POST'])
def reset():
    session.pop('code', None)
    return redirect(url_for('editor'))


def run_checks(task_id, task, code):
    temp_dir = None
    try:
        logger.info(f"Запускаем проверку для задания: {task_id}")
        temp_dir = tempfile.mkdtemp()
        code_file = os.path.join(temp_dir, 'sql_request.py')

        with open(code_file, 'w') as f:
            f.write(code)
        logger.info("Исправленный код записан в временную директорию.")

        task_files_dir = os.path.join('task_files', task_id)
        if os.path.exists(task_files_dir):
            for file_name in os.listdir(task_files_dir):
                full_file_name = os.path.join(task_files_dir, file_name)
                if os.path.isfile(full_file_name) and file_name != 'sql_request.py':
                    shutil.copy(full_file_name, temp_dir)
                    logger.info(f"Скопирован файл: {file_name}")
        else:
            if os.path.exists('users.db'):
                shutil.copy('users.db', temp_dir)
                logger.info("Скопирован файл users.db из корневой директории.")

        checker_script = task['checker'] 
        if os.path.exists(checker_script):
            shutil.copy(checker_script, temp_dir)
            logger.info(f"Скрипт проверки {checker_script} скопирован в temp_dir.")
        else:
            logger.warning("Скрипт проверки не найден.")
            return False, 'Скрипт проверки не найден.'

        checker_basename = os.path.basename(checker_script)
        logger.info(f"Запускаем скрипт проверки: {checker_basename}")
        result = subprocess.run(
            ['python', checker_basename],
            cwd=temp_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=20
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
                # Собираем их в одну строку (или несколько)
                detail_errors = "<br>".join(fail_lines)
                return False, f"Найдены ошибки:<br>{detail_errors}"
            else:
                # Если нет [FAIL], просто вернём весь вывод
                return False, output

    except subprocess.TimeoutExpired:
        logger.error("Превышено время выполнения проверки.")
        return False, 'Превышено время выполнения проверки.'
    except MemoryError:
        logger.error("Превышено ограничение по памяти.")
        return False, 'Превышено ограничение по памяти.'
    except Exception as e:
        logger.exception(f"Ошибка при выполнении проверки: {e}")
        return False, f'Ошибка при выполнении проверки: {e}'
    finally:
        if temp_dir and os.path.exists(temp_dir):
            logger.info("Удаляем временную директорию.")
            shutil.rmtree(temp_dir)


def get_flag(task_id):
    flags = {
        'sql_injection': 'VSOSH{s3cur3_1t_sq1_4pp1ic4t10n}'
    }
    return flags.get(task_id, 'Internal error flag')

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
