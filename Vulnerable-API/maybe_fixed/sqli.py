import sqlite3

conn = sqlite3.connect("vulns.db", check_same_thread=False)

def sqlinovuln():
    return "This is just a simple response"


def sqlivuln(sqli):
    username = sqli.get("username", "noprovided")
    password = sqli.get("password", "noprovided")

    if username and password:
        cur = conn.cursor()
        try:
            cur.execute("SELECT USERNAME FROM USERS WHERE USERNAME=? AND PASSWORD=?", (str(username), str(password)))
            user = cur.fetchone()
        except Exception as e:
            return {"msg": f"{e}"}, 200
        if user:
            return {"msg": f"Hello, {user[0]}"}, 200
        return {"msg": "Error"}, 400
    else:
        return {"msg": "Error"}, 400