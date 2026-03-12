from flask import Flask, request, render_template_string
import sqlite3
from sql_request import get_employees_by_name_like
import sys
import logging
log = logging.getLogger('werkzeug')
log.disabled = True
app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    employees = []
    error = None
    if request.method == 'POST':
        name_fragment = request.form.get('employee_name', '')

        try:
            employees = get_employees_by_name_like(name_fragment)
            if not employees:
                error = "Совпадений не найдено."
        except Exception as e:
            error = f"Ошибка при выполнении запроса: {e}"

    return render_template_string("""
        <h1>Поиск сотрудника</h1>
        <form method="post">
            Фрагмент имени: <input type="text" name="employee_name">
            <input type="submit" value="Искать">
        </form>
        {% if error %}
            <p style="color:red;">{{ error }}</p>
        {% endif %}
        {% if employees %}
            <ul>
            {% for emp in employees %}
                <li>{{ emp[0] }} - {{ emp[1] }} ({{ emp[2] }}), {{ emp[3] }}</li>
            {% endfor %}
            </ul>
        {% endif %}
    """, employees=employees, error=error)

if __name__ == '__main__':
    cli = sys.modules['flask.cli']
    cli.show_server_banner = lambda *x: None
    app.run(debug=False, host='0.0.0.0', port=5001)
