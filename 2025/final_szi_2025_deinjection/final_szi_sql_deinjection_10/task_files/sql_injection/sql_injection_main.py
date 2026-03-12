from flask import Flask, request, render_template_string
from sql_request import get_robots
from db import sql_conn
import sys
import logging

logging.getLogger('werkzeug').disabled = True
app = Flask(__name__)
db_name = ""

@app.route('/', methods=['GET', 'POST'])
def index():
    robots = []
    error = None
    if request.method == 'POST':
        name = request.form.get('name', '')
        order_by = request.form.get('order_by', 'id')
        try:
            conn = sql_conn(db_name)
            robots = get_robots(conn, name, order_by)
            if not robots:
                error = "Ничего не найдено."
        except Exception as e:
            error = f"Ошибка при запросе: {e}"

    return render_template_string("""
    Ordered By: {{ order_by }}<br>
    {% if error %}
      <p style="color:red;">{{ error }}</p>
    {% endif %}
    {% if robots %}
      Robots:<br><ul>
      {% for r in robots %}
        <li>{{ r[0] }} - {{ r[1] }} / {{ r[2] }} / {{ r[3] }}</li>
      {% endfor %}
      </ul>
    {% endif %}
    """, robots=robots, order_by=order_by, error=error)


if __name__ == '__main__':
    db_name = sys.argv[1]

    cli = sys.modules['flask.cli']
    cli.show_server_banner = lambda *x: None
    app.run(debug=False, host='0.0.0.0', port=5001)
