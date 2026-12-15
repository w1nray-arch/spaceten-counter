import json
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

# ===== НАСТРОЙКИ API =====

API = "https://144.31.192.138/api/v1/people"

LIMIT = 20
MAX_PAGES = 500

TIMEOUT = 45
MAX_RETRIES = 4
RETRY_DELAY = 5
PAGE_DELAY = 1

# ===== УСТОЙЧИВОЕ ПОДКЛЮЧЕНИЕ =====

def fetch_page(page):
    url = f"{API}?view=all&q=&page={page}&limit={LIMIT}"

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "SpaceTen-Public-Counter/2.0",
            "Accept": "application/json"
        }
    )

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"Page {page}, attempt {attempt}", flush=True)

            with urllib.request.urlopen(
                request, timeout=TIMEOUT
            ) as response:
                return json.load(response)

        except urllib.error.HTTPError as error:
            if error.code not in (500, 502, 503, 504):
                raise

            print(f"HTTP error: {error}", flush=True)

            if attempt == MAX_RETRIES:
                raise

        except (
            urllib.error.URLError,
            TimeoutError,
            ConnectionError,
            json.JSONDecodeError
        ) as error:

            print(f"Connection error: {error}", flush=True)

            if attempt == MAX_RETRIES:
                raise

        delay = RETRY_DELAY * (2 ** (attempt - 1))

        print(f"Retry in {delay}s...", flush=True)
        time.sleep(delay)


# ===== ПОДСЧЁТ ПОЛЬЗОВАТЕЛЕЙ =====

def count_users():
    users = set()

    for page in range(1, MAX_PAGES + 1):

        data = fetch_page(page)

        if not isinstance(data, list):
            raise RuntimeError("Invalid API response")

        if not data:
            return len(users)

        previous = len(users)

        for user in data:
            if user.get("id"):
                users.add(user["id"])

        print(f"Page {page}: {len(users)} users", flush=True)

        if len(users) == previous:
            raise RuntimeError("Repeated page")

        if len(data) < LIMIT:
            return len(users)

        time.sleep(PAGE_DELAY)

    raise RuntimeError("Page limit reached")


count = count_users()

updated = datetime.now(timezone.utc).strftime(
    "%d.%m.%Y %H:%M UTC"
)

# ===== MIDNIGHT VIOLET: ПАЛИТРА =====

BG_LIGHT = "#30213f"
BG_MIDDLE = "#241a32"
BG_DARK = "#1c1526"

BORDER = "#59416f"
ACCENT = "#a58bbf"
TEXT = "#e2d6ef"
TEXT_BRIGHT = "#f0e5ff"
TEXT_MUTED = "#c8b3e0"

# ===== ГЕНЕРАЦИЯ SVG =====

svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="440" height="180"
     viewBox="0 0 440 180">

  <defs>

    <!-- Основной фон -->
    <linearGradient id="bg"
        x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{BG_LIGHT}"/>
      <stop offset="50%" stop-color="{BG_MIDDLE}"/>
      <stop offset="100%" stop-color="{BG_DARK}"/>
    </linearGradient>

    <!-- Градиент числа пользователей -->
    <linearGradient id="number"
        x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{TEXT_BRIGHT}"/>
      <stop offset="100%" stop-color="{ACCENT}"/>
    </linearGradient>

    <!-- Декоративные разделители -->
    <linearGradient id="line">
      <stop offset="0%" stop-color="{BORDER}"
            stop-opacity="0.15"/>
      <stop offset="50%" stop-color="{ACCENT}"/>
      <stop offset="100%" stop-color="{BORDER}"
            stop-opacity="0.15"/>
    </linearGradient>

    <!-- Мягкое свечение в центре -->
    <radialGradient id="glow">
      <stop offset="0%" stop-color="#9070ba"
            stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#9070ba"
            stop-opacity="0"/>
    </radialGradient>

  </defs>

  <!-- Фон -->
  <rect x="1" y="1" width="438" height="178"
        fill="url(#bg)" stroke="{ACCENT}"/>

  <!-- Внутренняя рамка -->
  <rect x="6" y="6" width="428" height="168"
        fill="none" stroke="{BORDER}"/>

  <!-- Центральное свечение -->
  <ellipse cx="220" cy="90" rx="150" ry="75"
           fill="url(#glow)"/>

  <!-- Декоративные углы -->
  <g stroke="{ACCENT}" fill="none">
    <path d="M30 12 H12 V30"/>
    <path d="M410 12 H428 V30"/>
    <path d="M30 168 H12 V150"/>
    <path d="M410 168 H428 V150"/>
  </g>

  <!-- Текст -->
  <g font-family="Georgia, serif"
     text-anchor="middle" fill="{TEXT}">

    <!-- Заголовок -->
    <text x="220" y="28" font-size="13"
          font-weight="bold" letter-spacing="2">
      ✦ SPACETEN STATISTICS ✦
    </text>

    <path d="M25 42 H415"
          stroke="url(#line)"/>

    <!-- Количество пользователей -->
    <text x="220" y="98" font-size="48"
          font-weight="bold" fill="url(#number)">
      {count}
    </text>

    <!-- Подпись -->
    <text x="220" y="123" font-size="11"
          letter-spacing="3" fill="{TEXT_MUTED}">
      TOTAL MEMBERS
    </text>

    <path d="M25 138 H415"
          stroke="url(#line)"/>

    <!-- Время последнего обновления -->
    <text x="220" y="157" font-size="10"
          fill="{ACCENT}">
      UPDATED: {updated}
    </text>

  </g>
</svg>
"""

# ===== СОХРАНЕНИЕ ИЗОБРАЖЕНИЯ =====

Path("counter.svg").write_text(svg, encoding="utf-8")
print(f"Total members: {count}")
