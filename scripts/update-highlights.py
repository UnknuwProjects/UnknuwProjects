#!/usr/bin/env python3
"""Refresh star + download counts in the profile README (Most Starred table)."""
import json, os, re, urllib.request
from datetime import datetime, timezone, timedelta

REPOS = [
    ("Black-Continue", "Black-Continue",
     "Native Android port of *Black* (Xbox, 2006). Vulkan, touch + gyro, controller support."),
    ("PES 2018 Android Port", "PES2018-Port-Android",
     "PES 2018 (Xbox 360) recompiled for Android. Play from your own disc image, full Indonesian game text, Mali-friendly."),
    ("THPS4 Android Port", "THPS4-Port-Android",
     "Tony Hawk's Pro Skater 4 (Xbox), statically recompiled. No emulator."),
    ("Battle Realms: Zen Edition Android Port", "BattleRealms-Zen-Port-Android",
     "Campaign, skirmish and online multiplayer. Bring your own game files."),
    ("Speed Kings Android Port", "SpeedKings-Port-Android",
     "Speed Kings (Xbox) on ARM64, fully in Bahasa Indonesia. Touch, gyro, gamepad."),
    ("WWE 2K14 Android Port", "WWE2K14-Android",
     "WWE 2K14 (Xbox 360) recompiled with ReXGlue. Bring your own game."),
]
TOKEN = os.environ.get("GH_TOKEN", "")

def api(path):
    req = urllib.request.Request("https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json",
                 **({"Authorization": "Bearer " + TOKEN} if TOKEN else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def downloads(repo):
    total, page = 0, 1
    while True:
        rel = api(f"/repos/UnknuwProjects/{repo}/releases?per_page=100&page={page}")
        if not rel:
            return total
        total += sum(a["download_count"] for r in rel for a in r["assets"])
        page += 1

rows = []
for title, repo, desc in REPOS:
    stars = api(f"/repos/UnknuwProjects/{repo}")["stargazers_count"]
    rows.append((stars, downloads(repo), title, repo, desc))
rows.sort(key=lambda x: (-x[0], -x[1]))

lines = []
for stars, dl, title, repo, desc in rows:
    lines.append(f"- **[{title}](https://github.com/UnknuwProjects/{repo})** ({stars} star{'s' if stars != 1 else ''}, {dl:,} downloads) — {desc}")
table = "\n".join(lines)
today = (datetime.now(timezone.utc) + timedelta(hours=7)).strftime("%d %b %Y")
block = (f"<!-- highlights:start -->\n{table}\n\n"
         f"<sub>Counts refresh daily. Last updated {today}.</sub>\n<!-- highlights:end -->")

path = os.path.join(os.path.dirname(__file__), "..", "README.md")
readme = open(path).read()
new = re.sub(r"<!-- highlights:start -->.*?<!-- highlights:end -->", block, readme, flags=re.S)
assert new != readme or block in readme
open(path, "w").write(new)
print("updated", today, [(r[3], r[0], r[1]) for r in rows])
