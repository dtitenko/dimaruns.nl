"""Loads ~/.config/dima-research/.env (or $DR_ENV) into os.environ without overriding what is set."""
import os, re

CONF_DIR = os.path.expanduser("~/.config/dima-research")


def load_env():
    path = os.path.expanduser(os.environ.get("DR_ENV", os.path.join(CONF_DIR, ".env")))
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            m = re.match(r"\s*([A-Z_][A-Z0-9_]*)\s*=\s*(.*?)\s*(#.*)?$", line)
            if not m:
                continue
            key, val = m.group(1), m.group(2)
            if len(val) >= 2 and val[0] == val[-1] and val[0] in "'\"":
                val = val[1:-1]
            os.environ.setdefault(key, val)
    return os.environ


def get(key, default=None, required=False):
    val = os.environ.get(key, default)
    if required and not val:
        raise SystemExit(f"❌ {key} missing in ~/.config/dima-research/.env (see references/setup.md)")
    return os.path.expanduser(val) if isinstance(val, str) and val.startswith("~") else val
