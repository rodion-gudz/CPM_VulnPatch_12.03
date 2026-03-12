from flask import request

DEFAULT_PUBLIC_HOST = "temo.com"

def hhinovuln():
    return "This is hhi no vuln"


def hhivuln(hhi):
    host = request.host.split(":", 1)[0].strip().lower() if request.host else DEFAULT_PUBLIC_HOST
    if not host:
        host = DEFAULT_PUBLIC_HOST
    return {"msg": f"response, <a href='https://{host}'>"}, 200