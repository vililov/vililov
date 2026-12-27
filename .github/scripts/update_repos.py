#!/usr/bin/env python3
import json
import os
import urllib.request

OWNER = "vililov"
README = "README.md"
START = "<!-- repos:start -->"
END = "<!-- repos:end -->"

OVERRIDES = {
    "cos17-swipe-bounce": "отскок пилюли поиска в лаунчере при свайпе рабочих столов",
    "cos17-volume-anim": "пружинное появление ползунка громкости",
    "cos17-fluid-fill": "заливка fluid cloud-карточки и твик капсулы",
}


def fetch_repos():
    url = f"https://api.github.com/users/{OWNER}/repos?per_page=100&sort=pushed"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "vililov-profile-readme",
    }
    token = os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def render(repos):
    visible = [
        r for r in repos
        if not r.get("fork") and not r.get("archived") and r["name"] != OWNER
    ]
    visible.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)

    lines = []
    for repo in visible:
        name = repo["name"]
        desc = OVERRIDES.get(name) or (repo.get("description") or "").strip()
        if desc:
            desc = desc[0].upper() + desc[1:]
            lines.append(f"- [{name}]({repo['html_url']}): {desc}")
        else:
            lines.append(f"- [{name}]({repo['html_url']})")
    return "\n".join(lines) if lines else "_Пока пусто._"


def main():
    with open(README, encoding="utf-8") as f:
        text = f.read()

    if START not in text or END not in text:
        raise SystemExit("README markers not found")

    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    block = f"{START}\n{render(fetch_repos())}\n{END}"
    updated = before + block + after

    with open(README, "w", encoding="utf-8") as f:
        f.write(updated)


if __name__ == "__main__":
    main()
