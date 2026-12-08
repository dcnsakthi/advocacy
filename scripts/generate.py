#!/usr/bin/env python3
"""Generate one social-media draft and its animated card."""

import argparse
import datetime as dt
import html
import json
import os
from pathlib import Path
import re
import textwrap
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
ENDPOINT = "https://models.github.ai/inference/chat/completions"


def period_id(frequency, date):
    if frequency == "daily":
        return f"daily-{date.isoformat()}"
    year, week, _ = date.isocalendar()
    return f"weekly-{year}-W{week:02d}"


def generate_draft(frequency, token, topic, model):
    body = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Write a social media draft. Return only a JSON object with "
                    'two strings: "title" (at most 80 characters) and "content" '
                    "(at most 500 characters). Avoid unverifiable claims, "
                    "invented news, and links."
                ),
            },
            {"role": "user", "content": f"Create a {frequency} post about: {topic}"},
        ],
        "temperature": 0.7,
    }
    request = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.load(response)
    draft = json.loads(result["choices"][0]["message"]["content"])
    for field, limit in (("title", 80), ("content", 500)):
        value = draft.get(field)
        if not isinstance(value, str):
            raise ValueError(f"Model response must contain a {field} string")
        value = value.strip()
        if not value or len(value) > limit or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", value):
            raise ValueError(f"Invalid {field} in model response")
        draft[field] = value
    return {"title": draft["title"], "content": draft["content"]}


def render_card(title, frequency):
    lines = textwrap.wrap(" ".join(title.split()), width=24, max_lines=4, placeholder="…")
    text = "\n".join(
        f'<text x="72" y="{200 + index * 64}">{html.escape(line)}</text>'
        for index, line in enumerate(lines)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-labelledby="title">
  <title id="title">{html.escape(title)}</title>
  <style>
    .orb {{ animation: float 6s ease-in-out infinite alternate; }}
    @keyframes float {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-45px, 30px); }} }}
    @media (prefers-reduced-motion: reduce) {{ .orb {{ animation: none; }} }}
    text {{ fill: #fff; font: bold 50px sans-serif; }}
    .label {{ fill: #b7cfff; font: bold 24px sans-serif; letter-spacing: 3px; }}
  </style>
  <rect width="1200" height="630" fill="#101a39"/>
  <circle class="orb" cx="1050" cy="120" r="220" fill="#354fc0" opacity=".7"/>
  <circle class="orb" cx="980" cy="580" r="180" fill="#7c4cbd" opacity=".5"/>
  <text class="label" x="72" y="100">ADVOCACY / {frequency.upper()}</text>
  {text}
  <text class="label" x="72" y="565">IDEAS WORTH SHARING</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frequency", choices=("daily", "weekly"))
    args = parser.parse_args()
    date = dt.datetime.now(dt.timezone.utc).date()
    identifier = period_id(args.frequency, date)
    archive_path = SITE / "posts.json"
    posts = json.loads(archive_path.read_text(encoding="utf-8"))
    if any(post["id"] == identifier for post in posts):
        print(f"{identifier} already exists; skipping.")
        return
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN with models: read permission.")
    draft = generate_draft(
        args.frequency, token,
        os.environ.get("SOCIAL_TOPIC") or "open-source advocacy and collaboration",
        os.environ.get("GITHUB_MODEL") or "openai/gpt-4.1",
    )
    image_path = SITE / "images" / f"{identifier}.svg"
    image_path.parent.mkdir(parents=True, exist_ok=True)
    image_path.write_text(render_card(draft["title"], args.frequency), encoding="utf-8")
    posts.insert(0, {"id": identifier, "date": date.isoformat(), "frequency": args.frequency, **draft})
    archive_path.write_text(json.dumps(posts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {identifier}.")


if __name__ == "__main__":
    main()
