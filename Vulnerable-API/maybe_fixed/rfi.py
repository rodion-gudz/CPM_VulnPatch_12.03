import requests
from urllib.parse import urlparse

ALLOWED_SCHEMES = {"http", "https"}
ALLOWED_HOSTS = {"example.com"}

def _is_allowed_url(u):
    try:
        p = urlparse(u)
        if p.scheme not in ALLOWED_SCHEMES:
            return False
        host = (p.hostname or "").lower()
        if host not in ALLOWED_HOSTS:
            return False
        return True
    except:
        return False

def fetchimage(url):
    try:
        if not _is_allowed_url(url):
            return ""
        r = requests.get(url=url, timeout=2, allow_redirects=False, verify=True)
        ct = (r.headers.get("Content-Type") or "").lower()
        if "text" in ct or "json" in ct:
            return r.text
        return ""
    except:
        return ""

def rfinovuln():
    return "This is just a simple image"


def rfivuln(rfi):
    filename = rfi.get("imagelink", "")
    if filename:
        return {"msg": f"response, {fetchimage(str(filename))}"}, 200
    else:
        return {"msg": "Error"}, 400