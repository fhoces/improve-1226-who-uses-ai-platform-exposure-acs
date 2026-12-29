"""Small helper for the Census Bureau API. The key is read at run time from ~/.config/census/key and never printed:
any text that could hold it is passed through mask() first."""
import os, subprocess, sys, json, urllib.parse

KEYFILE = os.path.expanduser("~/.config/census/key")

def _key():
    with open(KEYFILE) as f:
        return f.read().strip()

def mask(text):
    k = _key()
    return text.replace(k, "KEY") if k else text

def get(base, params, max_time=120):
    """GET base?params&key=..., return (http_code, bytes). params is a list of (name, value)."""
    q = urllib.parse.urlencode(params + [("key", _key())], safe=":,*")
    url = base + "?" + q
    p = subprocess.run(["curl", "-s", "-S", "--max-time", str(max_time), "-w", "\n%{http_code}", url],
                       capture_output=True)
    out = p.stdout
    body, _, code = out.rpartition(b"\n")
    if p.returncode != 0:
        sys.stderr.write(mask(p.stderr.decode(errors="replace")))
        return "ERR", b""
    return code.decode(), body

def kept_url(base, params):
    return base + "?" + urllib.parse.urlencode(params, safe=":,*") + "&key=KEY"
