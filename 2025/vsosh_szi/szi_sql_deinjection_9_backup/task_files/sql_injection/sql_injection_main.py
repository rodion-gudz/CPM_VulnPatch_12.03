from flask import Flask, request, render_template_string
import sqlite3
from sql_request import get_users_by_id
import sys
import logging
log = logging.getLogger('werkzeug')
log.disabled = True
app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    users = []
    error = None
    if request.method == 'POST':
        user_id = request.form['user_id']
        print(f"Получен user_id: {user_id}")
        try:
            users = get_users_by_id(user_id)
            if not users:
                error = "Пользователь не найден."
        except Exception as e:
            error = f"Ошибка при выполнении запроса: {e}"
    return render_template_string("""
        <h1>Поиск пользователя</h1>
        <form method="post">
            ID пользователя: <input type="text" name="user_id">
            <input type="submit" value="Поиск">
        </form>
        {% if error %}
            <p style="color:red;">{{ error }}</p>
        {% endif %}
        {% if users %}
            <h2>Результаты:</h2>
            <ul>
            {% for user in users %}
                <li>ID: {{ user[0] }}, Имя пользователя: {{ user[1] }}, Email: {{ user[2] }}</li>
            {% endfor %}
            </ul>
        {% endif %}
    """, users=users, error=error)

if __name__ == '__main__':
    cli = sys.modules['flask.cli']
    cli.show_server_banner = lambda *x: None
    app.run(debug=False, host='0.0.0.0', port=5001)
