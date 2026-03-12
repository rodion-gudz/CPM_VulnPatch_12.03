from flask import Flask, request, render_template_string
import sqlite3
from sql_request import get_employees_advanced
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
        name_fragment = request.form.get('name_fragment', '')
        role_fragment = request.form.get('role_fragment', '')
        order_by = request.form.get('order_by', 'id')

        try:
            employees = get_employees_advanced(name_fragment, role_fragment, order_by)
            if not employees:
                error = "Ничего не найдено."
        except Exception as e:
            error = f"Ошибка при запросе: {e}"

    return render_template_string("""
    <h1>Расширенный поиск (Уровень 3)</h1>
    <form method="post">
        Имя (фрагмент): <input type="text" name="name_fragment"><br>
        Роль (фрагмент): <input type="text" name="role_fragment"><br>
        Сортировать по:
        <select name="order_by">
            <option value="id">ID</option>
            <option value="name">Name</option>
            <option value="role">Role</option>
            <option value="email">Email</option>
        </select>
        <br>
        <input type="submit" value="Искать">
    </form>
    {% if error %}
      <p style="color:red;">{{ error }}</p>
    {% endif %}
    {% if employees %}
      <ul>
      {% for emp in employees %}
        <li>{{ emp[0] }} - {{ emp[1] }} / {{ emp[2] }} / {{ emp[3] }}</li>
      {% endfor %}
      </ul>
    {% endif %}
    """, employees=employees, error=error)

if __name__ == '__main__':
    cli = sys.modules['flask.cli']
    cli.show_server_banner = lambda *x: None
    app.run(debug=False, host='0.0.0.0', port=5001)
