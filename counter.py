
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://144.31.192.138/api/v1/people"
LIMIT = 20
MAX_PAGES = 500

def count_users():
    users = set()

    for page in range(1, MAX_PAGES + 1):
        url = f"{API}?view=all&q=&page={page}&limit={LIMIT}"

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "SpaceTen-Public-Counter/1.0",
                "Accept": "application/json"
            }
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)

        if not isinstance(data, list):
            raise RuntimeError("Invalid API response")

        if not data:
            return len(users)

        previous = len(users)

        for user in data:
            if user.get("id"):
                users.add(user["id"])

        print(f"Page {page}: {len(users)} users")

        if len(users) == previous:
            raise RuntimeError("Repeated page")

        if len(data) < LIMIT:
            return len(users)

        time.sleep(1)

    raise RuntimeError("Page limit reached")


count = count_users()
updated = datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC")

svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="440" height="180"
     viewBox="0 0 440 180">

  <defs>
    <linearGradient id="bg" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="100%" stop-color="#cbd5e1"/>
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="438" height="178"
        fill="url(#bg)" fill-opacity="0.85"
        stroke="#8997a7"/>

  <rect x="5" y="5" width="430" height="170"
        fill="none" stroke="#9aa5b4"/>

  <g font-family="Georgia, serif"
     text-anchor="middle" fill="#435466">

    <text x="220" y="28" font-size="13"
          font-weight="bold" letter-spacing="2">
      ✦ SPACETEN STATISTICS ✦
    </text>

    <path d="M25 42 H415" stroke="#9aa5b4"/>

    <text x="220" y="98" font-size="48"
          font-weight="bold">{count}</text>

    <text x="220" y="123" font-size="11"
          letter-spacing="3">
      TOTAL MEMBERS
    </text>

    <path d="M25 138 H415" stroke="#9aa5b4"/>

    <text x="220" y="157" font-size="10">
      UPDATED: {updated}
    </text>

  </g>
</svg>
"""

Path("counter.svg").write_text(svg, encoding="utf-8")
print(f"Total members: {count}")
