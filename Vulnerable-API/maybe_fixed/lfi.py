import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
SAFE_DIR = os.path.join(BASE_DIR, "safe_files")

def _safe_join(base, user_path):
    base = os.path.abspath(base)
    target = os.path.abspath(os.path.join(base, user_path))
    if not (target == base or target.startswith(base + os.sep)):
        return None
    return target

def fetchfile(name):
    try:
        os.makedirs(SAFE_DIR, exist_ok=True)
        safe_path = _safe_join(SAFE_DIR, name)
        if not safe_path:
            return ""
        if not os.path.isfile(safe_path):
            return ""
        with open(safe_path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except:
        return ""

def lfinovuln():
    return "This is just a simple response"


def lfivuln(lfi):
    filename = lfi.get("filename", "")
    if filename:
        return {"msg": f"response, {fetchfile(str(filename))}"}, 200
    else:
        return {"msg": "Error"}, 400