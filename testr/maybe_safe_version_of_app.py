#!/usr/bin/python3
from flask import Flask, render_template, request, redirect, session, flash, abort
import sqlite3
import db_utils
import hashlib
import base64
import sys
from io import StringIO
import contextlib
import os
import ast

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', os.urandom(32))


@app.route('/')
def index():
    if session.get('logged_in') != True:
        return redirect('login')
    else:
        return redirect('editor')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    elif request.method == 'POST':
        sha256_password = hashlib.sha256(request.form['password'].encode('utf-8')).hexdigest()
        params = (request.form['email'], sha256_password,)

        con = db_utils.db_con()
        cur = con.cursor()
        result = cur.execute('SELECT * FROM users WHERE email = ? AND password = ?', params)
        rows = result.fetchall()
        con.close()

        if len(rows) > 0:
            if rows[0][2] == 1:
                session.clear()
                session['logged_in'] = True
                session['user'] = list(rows[0])
                session['csrf_token'] = base64.urlsafe_b64encode(os.urandom(32)).decode('ascii')
                return redirect('editor')
            else:
                flash("Account is awaiting approval.", 'error')
                return render_template('login.html')
        else:
            flash("Incorrect Username/Password.", 'error')
            return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out!", 'success')
    return redirect('login')


def _validate_csrf():
    token = request.form.get('csrf_token')
    if not token or token != session.get('csrf_token'):
        abort(403)


@app.route('/reset', methods=['POST'])
def reset():
    _validate_csrf()
    email = request.form['email']
    phrase = request.form['secret_phrase']
    password = request.form['password']
    password2 = request.form['password2']
    if email and phrase and password and password2:
        if password == password2:
            con = db_utils.db_con()
            cur = con.cursor()

            sha256_phrase = hashlib.sha256(phrase.encode('utf-8')).hexdigest()
            params = (email, sha256_phrase)
            result = cur.execute('SELECT * FROM users WHERE email = ? AND secret_phrase = ?', params)
            if len(result.fetchall()) > 0:
                sha256_password = hashlib.sha256(password.encode('utf-8')).hexdigest()
                params = (sha256_password, email)

                cur.execute('UPDATE users SET password = ? WHERE email = ?', params)
                con.commit()
                con.close()

                flash("Password changed!", 'success')
                return redirect('/login')
            else:
                con.close()
                flash("Incorrect secret/email", 'error')
                return redirect('/login')
        else:
            flash("Passwords don't match.", 'error')
            return redirect('/login')
    else:
        flash("Please fill out all fields.", 'error')
        return redirect('/login')


@app.route('/apply', methods=['POST'])
def apply():
    _validate_csrf()
    name = request.form['name']
    email = request.form['email']
    website = request.form['website']
    phrase = request.form['secret_phrase']
    password = request.form['password']
    password2 = request.form['password2']

    con = None
    try:
        if name and email and phrase and password and password2:
            if password == password2:
                con = db_utils.db_con()
                cur = con.cursor()
                params = (email,)
                result = cur.execute('SELECT * FROM users WHERE email = ?', params)
                if len(result.fetchall()) == 0:
                    sha256_phrase = hashlib.sha256(phrase.encode('utf-8')).hexdigest()
                    sha256_password = hashlib.sha256(password.encode('utf-8')).hexdigest()
                    params = (email, None, None, name, website, sha256_password, sha256_phrase)
                    cur.execute('INSERT INTO users VALUES (?,?,?,?,?,?,?)', params)
                    con.commit()
                    flash("Application sent!", 'success')
                    return redirect('/login')
                else:
                    flash("Email already taken", 'error')
                    return redirect('/login')
            else:
                flash("Passwords don't match.", 'error')
                return redirect('/login')
        else:
            flash("Please fill out all fields.", 'error')
            return redirect('/login')
    finally:
        if con is not None:
            con.close()


@app.route('/api')
def api():
    q = request.args.get('q', '')
    return render_template('api.html', q=q)


@app.route('/update_details', methods=['POST'])
def update_details():
    if session.get('logged_in') != True:
        return redirect('login')
    _validate_csrf()
    name = request.form['name']
    params = (name, session['user'][0])
    con = db_utils.db_con()
    cur = con.cursor()
    cur.execute('UPDATE users SET name = ? WHERE email = ?', params)
    con.commit()
    con.close()
    session['user'][3] = name
    flash("Successfully updated details!", 'success')
    return redirect('/editor')


@app.route('/change_password', methods=['POST'])
def change_password():
    if session.get('logged_in') != True:
        return redirect('login')
    _validate_csrf()
    phrase = request.form['secret_phrase']
    password = request.form['password']
    password2 = request.form['password2']
    if phrase and password and password2:
        if password == password2:
            sha256_phrase = hashlib.sha256(phrase.encode('utf-8')).hexdigest()
            params = (session['user'][0], sha256_phrase)
            con = db_utils.db_con()
            cur = con.cursor()
            result = cur.execute('SELECT * FROM users WHERE email = ? AND secret_phrase = ?', params)
            if len(result.fetchall()) > 0:
                sha256_password = hashlib.sha256(password.encode('utf-8')).hexdigest()
                params = (sha256_password, session['user'][0])
                cur.execute('UPDATE users SET password = ? WHERE email = ?', params)
                con.commit()
                con.close()
                flash("Successfully changed password!", 'success')
                return redirect('/editor')
            else:
                con.close()
                flash("Secret phrase is incorrect.", 'error')
                return redirect('/editor')
        else:
            flash("Passwords don't match.", 'error')
            return redirect('/editor')
    else:
        flash("Please fill out all fields", 'error')
        return redirect('/editor')


@app.route('/change_secret_phrase', methods=['POST'])
def change_secret_phrase():
    if session.get('logged_in') != True:
        return redirect('login')
    _validate_csrf()
    phrase = request.form['secret_phrase']
    phrase2 = request.form['secret_phrase2']
    if phrase and phrase2:
        if phrase == phrase2:
            sha256_phrase = hashlib.sha256(phrase.encode('utf-8')).hexdigest()
            params = (sha256_phrase, session['user'][0])
            con = db_utils.db_con()
            cur = con.cursor()
            cur.execute('UPDATE users SET secret_phrase = ? WHERE email = ?', params)
            con.commit()
            con.close()
            flash("Successfully changed secret phrase!", 'success')
            return redirect('/editor')
        else:
            flash("Secret phrases don't match.", 'error')
            return redirect('/editor')
    else:
        flash("Please fill out all fields", 'error')
        return redirect('/editor')


def _is_safe_python(code: str) -> bool:
    try:
        tree = ast.parse(code, mode='exec')
    except Exception:
        return False

    allowed_calls = {'print', 'len', 'range', 'sorted', 'sum', 'min', 'max', 'abs'}

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal, ast.With, ast.AsyncWith,
                             ast.Try, ast.Raise, ast.Lambda, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef,
                             ast.While, ast.For, ast.AsyncFor, ast.Delete, ast.Attribute, ast.Subscript)):
            return False
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                return False
            if node.func.id not in allowed_calls:
                return False
        if isinstance(node, ast.Name):
            if node.id.startswith('__'):
                return False
        if isinstance(node, ast.Constant):
            if isinstance(node.value, str) and ('__' in node.value):
                return False
    return True


@app.route('/editor', methods=['GET', 'POST'])
def editor():
    if session.get('logged_in') != True:
        return redirect('login')
    else:
        if request.method == 'GET':
            apps = None
            if session['user'][1] == 1:
                con = db_utils.db_con()
                cur = con.cursor()
                result = cur.execute('SELECT * FROM users WHERE approved is null')
                apps = result.fetchall()
                con.close()

            return render_template('editor.html', code='', out='', apps=apps, csrf_token=session.get('csrf_token'))

        elif request.method == 'POST':
            _validate_csrf()
            code = request.form['code']
            if not _is_safe_python(code):
                return render_template('editor.html', code=code, out="Illegal Input", apps=None, csrf_token=session.get('csrf_token'))

            out = StringIO()
            error = None
            safe_globals = {"__builtins__": {"print": print, "len": len, "range": range, "sorted": sorted, "sum": sum, "min": min, "max": max, "abs": abs}}
            safe_locals = {}
            with contextlib.redirect_stdout(out):
                try:
                    exec(compile(code, "<user_code>", "exec"), safe_globals, safe_locals)
                except Exception as e:
                    error = e

            if error:
                output = str(error)
            else:
                output = out.getvalue()
                if output == "":
                    output = "No output"

            return render_template('editor.html', code=code, out=output, apps=None, csrf_token=session.get('csrf_token'))


@app.route('/approve', methods=['POST'])
def approve():
    if session.get('logged_in') != True:
        return redirect('login')
    _validate_csrf()
    if session['user'][1] != 1:
        return redirect('index')
    else:
        email = request.form['email']
        if email:
            params = (email,)
            con = db_utils.db_con()
            cur = con.cursor()
            cur.execute('UPDATE users SET approved = 1 WHERE email = ?', params)
            con.commit()
            con.close()
            return 'Approved'


@app.route('/deny', methods=['POST'])
def deny():
    if session.get('logged_in') != True:
        return redirect('login')
    _validate_csrf()
    if session['user'][1] != 1:
        return redirect('index')
    else:
        email = request.form['email']
        if email:
            params = (email,)
            con = db_utils.db_con()
            cur = con.cursor()
            cur.execute('DELETE FROM users WHERE email = ?', params)
            con.commit()
            con.close()
            return 'Denied'


if __name__ == '__main__':
    db_utils.seed_db()
    app.run(host='0.0.0.0', port='5000')
