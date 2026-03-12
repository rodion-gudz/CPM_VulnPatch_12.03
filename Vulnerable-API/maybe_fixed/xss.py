import html

def novuln():
    return "This is just a simple response"


def reflected(xss):
    username = xss.get("username", "noprovided")
    if username:
        safe_username = html.escape(str(username), quote=True)
        return {"msg": f"Hello, {safe_username}"}, 200
    else:
        return {"msg": "Error"}, 400