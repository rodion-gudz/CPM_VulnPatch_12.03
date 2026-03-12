from flask import Flask, request, render_template, redirect, url_for, session
import sys
import logging
from checks import run_checks, is_code_safe
from entities import LOGGING_LEVEL
import os

logging.getLogger('werkzeug').disabled = True
logger = logging.getLogger(__name__)
logger.setLevel(LOGGING_LEVEL)

cli = sys.modules['flask.cli']
cli.show_server_banner = lambda *x: None

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "ZWn7w6gf4o8Wf86BDf")
app.config['SESSION_COOKIE_NAME'] = 'major_nechaev'

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 

TASKS = {
    'sql_injection': {
        'title': 'Устранение SQL-инъекции',
        'description': 'Найдите и исправьте уязвимость SQL-инъекции в коде приложения. Необходимо исправить функцию get_visitors',
        'template_file': 'task_files/sql_injection/sql_request.py', 
        'checker': 'checkers/sql_injection_checker.py'
    },
}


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
    logger.debug(f"Текущий task_id: {task_id}")
    if not task_id or task_id not in TASKS:
        return redirect(url_for('index'))

    task = TASKS[task_id]
    if 'code' not in session:
        with open(task['template_file'], 'r') as f:
            session['code'] = f.read()

    code = session['code']
    message = ''

    if request.method == 'POST':
        code = request.form.get('code')
        if code is not None:
            code = code[:10000]
        session['code'] = code

        if not is_code_safe(code):
            message = '<span class="error">Ваш код содержит недопустимые конструкции!</span>'
            return render_template('editor.html', code=code, message=message, task=task)

        success, output = run_checks(task_id, code, task)
        if success:
            flag = os.getenv("FLAG")
            message = f'<span class="success">Поздравляем! Вы устранили уязвимость. Ваш флаг: {flag}</span>' # + output 
        else:
            message = f'<span class="error">{output}</span>'

    return render_template('editor.html', code=code, message=message, task=task)


@app.route('/reset', methods=['POST'])
def reset():
    session.pop('code', None)
    return redirect(url_for('editor'))


if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
