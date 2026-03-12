from flask import Flask, request, render_template, render_template_string
from ssti_request import parse_request
import sys
import logging

logging.getLogger('werkzeug').disabled = True
app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    result_rendered = None
    error = None
    try:
        result_rendered = render_template_string(parse_request(request))
        if not result_rendered:
            error = "Ничего не найдено."
    except Exception as e:
        error = f"Ошибка при запросе: {e}"

    return render_template("template.html", result=result_rendered, error=error)

if __name__ == '__main__':
    cli = sys.modules['flask.cli']
    cli.show_server_banner = lambda *x: None
    app.run(debug=False, host='0.0.0.0', port=5001)
