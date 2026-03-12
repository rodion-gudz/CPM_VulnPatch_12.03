from flask import Flask,jsonify,render_template_string,request,Response,render_template
import subprocess
from werkzeug.datastructures import Headers
from werkzeug.utils import secure_filename
import sqlite3


app = Flask(__name__)
app.config['UPLOAD_FOLDER']="/home/kali/Desktop/upload"
app.config['MAX_CONTENT_LENGTH'] = 16 * 1000 * 1000

@app.route("/")
def main_page():
    return "REST API"

@app.route("/user/<string:name>")
def search_user(name):
    con = sqlite3.connect("test.db")
    cur = con.cursor()
    cur.execute("select * from test where username = ?", (name,))
    data = cur.fetchall()
    con.close()
    import logging
    logging.basicConfig(filename="restapi.log", level=logging.INFO)
    logging.info("search_user username=%r rows=%d", name, len(data))
    return jsonify(data=data),200


@app.route("/welcome/<string:name>")
def welcome(name):
    data="Welcome "+name
    return jsonify(data=data),200

@app.route("/welcome2/<string:name>")
def welcome2(name):
    data="Welcome "+name
    return Response(data, mimetype="text/plain; charset=utf-8")

@app.route("/hello")
def hello_ssti():
    if request.args.get('name') is not None:
        name = request.args.get('name')
        template = """<div>

    {{surname}}
        <h1>Hello</h1>
        {{ name }}
</div>
"""
        import logging
        logging.basicConfig(filename="restapi.log", level=logging.INFO)
        logging.info("hello name=%r", name)
        return render_template_string(template, name=name, surname=surname)
    return jsonify(data="name is required"), 400

import string

@app.route("/get_users")
def get_users():
    try:
        import re
        hostname = request.args.get('hostname',"")
        if not re.fullmatch(r"[A-Za-z0-9.\-:]+", hostname or ""):
            return jsonify(data="Invalid hostname"), 400
        data = subprocess.check_output(["dig", hostname], stderr=subprocess.STDOUT, timeout=3)
        return Response(data, mimetype="text/plain; charset=utf-8")
    except subprocess.CalledProcessError as e:
        return Response(e.output or b"dig failed", mimetype="text/plain; charset=utf-8"), 400
    except:
        return jsonify(data="dig failed"), 400

@app.route("/get_log/")
def get_log():
    try:
        if request.remote_addr not in ("127.0.0.1","::1"):
            return jsonify(data="Forbidden"), 403
        with open("restapi.log","rb") as f:
            data = f.read()
        return Response(data, mimetype="text/plain; charset=utf-8")
    except:
        return jsonify(data="Log not available"), 404


@app.route("/read_file")
def read_file():
    try:
        from pathlib import Path
        filename = request.args.get('filename',"")
        base = Path(__file__).resolve()
        path = (base / filename).resolve()
        if base != path and base not in path.parents:
            return jsonify(data="Invalid filename"), 400
        with open(path, "r", encoding="utf-8", errors="replace") as file:
            data = file.read()
        import logging
        logging.basicConfig(filename="restapi.log", level=logging.INFO)
        logging.info("read_file path=%s bytes=%d", str(path), len(data))
        return jsonify(data=data),200
    except FileNotFoundError:
        return jsonify(data="File not found"), 404
    except:
        return jsonify(data="Failed to read file"), 400

@app.route("/deserialization/")
def deserialization():
    try:
        import socket
        HOST = "0.0.0.0"
        PORT = 8001
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind((HOST, PORT))
            s.listen()
            connection, address = s.accept()
            with connection:
                received_data = connection.recv(1024)
                data = received_data.decode("utf-8", errors="replace")
                return Response(data, mimetype="text/plain; charset=utf-8")
    except:
        return jsonify(data="You must connect 8001 port"), 200


@app.route("/get_admin_mail/<string:control>")
def get_admin_mail(control):
    import os
    expected = os.environ.get("ADMIN_TOKEN","")
    token = request.headers.get("X-Admin-Token","")
    if expected and token == expected and control=="admin":
        data="admin@cybersecurity.intra"
        import logging
        logging.basicConfig(filename="restapi.log", level=logging.INFO)
        logging.info("get_admin_mail success")
        return jsonify(data=data),200
    else:
        return jsonify(data="Forbidden"), 403

@app.route("/run_file")
def run_file():
    try:
        from pathlib import Path
        filename=request.args.get("filename","")
        base = Path("/home/kali/Desktop").resolve()
        path = (base / filename).resolve()
        if base != path and base not in path.parents:
            return jsonify(data="Invalid filename"), 400
        if path.suffix.lower() != ".sh":
            return jsonify(data="Only .sh scripts allowed"), 400
        data=subprocess.check_output(["/bin/bash", str(path)], stderr=subprocess.STDOUT, timeout=5)
        return Response(data, mimetype="text/plain; charset=utf-8")
    except subprocess.CalledProcessError as e:
        return Response(e.output or b"Script failed", mimetype="text/plain; charset=utf-8"), 400
    except:
        return jsonify(data="File failed to run"), 200

@app.route("/create_file")
def create_file():
    try:
        from pathlib import Path
        filename=request.args.get("filename","")
        text=request.args.get("text","")
        base = Path("/home/kali/Desktop").resolve()
        path = (base / filename).resolve()
        if base != path and base not in path.parents:
            return jsonify(data="Invalid filename"), 400
        if path.exists():
            return jsonify(data="File already exists"), 409
        with open(path,"w", encoding="utf-8") as file:
            file.write(text)
        return jsonify(data="File created"), 200
    except:
        return jsonify(data="File didn't create"), 200


connection = {}
max_con = 50

def factorial(number):
    if number < 0:
        raise ValueError("negative")
    if number in (0, 1):
        return 1
    else:
        return number * factorial(number - 1)


@app.route('/factorial/<int:n>')
def factroial(n:int):
    n = max(0, min(n, 5000))
    if request.remote_addr in connection:
        if connection[request.remote_addr] > 2:
            return jsonify(data="Too many req."), 403
        connection[request.remote_addr] += 1
    else:
        connection[request.remote_addr] = 1
    try:
        result = 1
        for i in range(2, n + 1):
            result *= i
    finally:
        connection[request.remote_addr] -= 1
        if connection[request.remote_addr] <= 0:
            del connection[request.remote_addr]
    return jsonify(data=result), 200


@app.route('/login',methods=["GET"])
def login():
    import os
    username=request.args.get("username","")
    passwd=request.args.get("password","")
    if username == os.environ.get("DEMO_USER","test") and passwd == os.environ.get("DEMO_PASS","test"):
        return jsonify(data="Login successful"), 200
    else:
        return jsonify(data="Login unsuccessful"), 403

@app.route('/route')
def route():
    content_type = request.args.get("Content-Type","text/plain; charset=utf-8")
    if content_type not in {"application/json","text/plain","text/plain; charset=utf-8"}:
        content_type = "text/plain; charset=utf-8"
    response = Response()
    headers = Headers()
    headers.add("Content-Type", content_type)
    response.headers = headers
    return response

@app.route('/logs')
def ImproperOutputNeutralizationforLogs():
    data = request.args.get('data',"")
    import logging, re
    logging.basicConfig(filename="restapi.log", level=logging.INFO)
    data = data.replace("\r","\\r").replace("\n","\\n")
    data = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", data)
    logging.info(data)
    return jsonify(data="Logging ok"), 200


@app.route("/user_pass_control", methods=["POST"])
def user_pass_control():
    username=request.form.get("username","")
    password=request.form.get("password","")
    if username and username in password:
        return jsonify(data="Password include username"), 200
    else:
        return jsonify(data="Password doesn't include username"), 200




@app.route('/upload', methods = ['GET','POST'])
def uploadfile():
   import os
   if request.method == 'POST':
      from pathlib import Path
      if 'file' not in request.files:
         return jsonify(data="No file provided"), 400
      f = request.files['file']
      filename=secure_filename(f.filename or "")
      if not filename:
         return jsonify(data="Invalid filename"), 400
      if Path(filename).suffix.lower() not in {".txt",".png",".jpg",".jpeg",".pdf"}:
         return jsonify(data="File type not allowed"), 400
      f.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
      return 'File uploaded successfully'
   else:
      return '''
<html>
   <body>
      <form  method = "POST"  enctype = "multipart/form-data">
         <input type = "file" name = "file" />
         <input type = "submit"/>
      </form>   
   </body>
</html>


      '''



if __name__ == '__main__':
    app.run(host="0.0.0.0",port=8081)
