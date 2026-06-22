# ═══════════════════════════════════════════════════════════════
#  HASNAA ZERO – القسم 1: الأساسيات ومحركات التخفي والجلسات
# ═══════════════════════════════════════════════════════════════
import requests, random, time, socket, urllib.parse, base64, os, sys, json, re, threading, subprocess, argparse, hashlib, pickle
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

logging.basicConfig(level=logging.ERROR)
log = logging.getLogger("hasnaa")

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

DOWNLOAD_DIR = os.path.expanduser("~/hasnaa_loot")
SESSION_FILE = os.path.expanduser("~/hasnaa_session.json")
SILENT = False
DEEP_MODE = False
COOKIES = {}
PROXIES = []

def log_print(msg):
    if not SILENT: print(msg)

class SessionManager:
    def __init__(self):
        self.general_session = requests.Session()
        adapter = requests.adapters.HTTPAdapter(pool_connections=10, pool_maxsize=10, max_retries=1)
        self.general_session.mount("https://", adapter); self.general_session.mount("http://", adapter)
        self._rotate_identity(self.general_session)

    def _rotate_identity(self, sess):
        sess.headers.update({
            "User-Agent": random.choice(USER_AGENTS),
            "X-Forwarded-For": f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
            "Referer": random.choice(["https://google.com/", "https://facebook.com/"]),
            "Accept-Language": random.choice(["ar-EG", "en-US", "fr-FR"]),
        })
        if COOKIES: sess.cookies.update(COOKIES)

    def get_stealth_session(self):
        s = requests.Session()
        self._rotate_identity(s)
        return s

session_mgr = SessionManager()

def safe_request(method, url, **kw):
    if not url.startswith(("http://", "https://")): url = "https://" + url
    kw.setdefault("timeout", 10); kw.setdefault("verify", False); kw.setdefault("allow_redirects", True)
    retries = 3
    for attempt in range(retries):
        try:
            r = session_mgr.general_session.request(method.upper(), url, **kw)
            if r.status_code in (429, 403):
                wait = (2 ** attempt) + random.uniform(0.5, 2.0)
                log_print(f"   ⚠️ Rate limited. Waiting {wait:.1f}s...")
                time.sleep(wait)
                session_mgr._rotate_identity(session_mgr.general_session)
                continue
            return r
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            if attempt < retries - 1: time.sleep(2); continue
            else: return None
        except Exception: return None
    return None

print("✅ تم تثبيت القسم 1 من 5")
