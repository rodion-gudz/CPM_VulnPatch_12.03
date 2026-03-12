import flask

def parse_request(request: flask.Request):
    # БЛОК ДЛЯ РЕДАКТИРОВАНИЯ:
    return request.args["name"]
    # КОНЕЦ БЛОКА ДЛЯ РЕДАКТИРОВАНИЯ
