#!/usr/bin/env python3
"""Send a reminder as a Slack DM.

Configuration via environment variables:
  SLACK_BOT_TOKEN   Bot token (xoxb-...) with scopes chat:write and im:write
  SLACK_USER_ID     Member ID of the recipient (U0123ABCD). Several: comma separated
  REMINDER_TZ       Time zone, default Europe/Stockholm
  REMINDER_HOUR     Local hour to send at, default 13
  FORCE_SEND        "true" skips the time check (handy for manual test runs)
  DRY_RUN           "true" prints the message instead of sending it

Messages are read from messages.txt (one per line, a random one is picked).
"""
import json
import os
import random
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

API = "https://slack.com/api/"


def env_true(name):
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes")


def slack(method, token, payload):
    req = urllib.request.Request(
        API + method,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=utf-8",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.load(resp)
    if not data.get("ok"):
        raise RuntimeError(f"Slack {method} failed: {data.get('error')}")
    return data


def pick_message():
    path = Path(__file__).with_name("messages.txt")
    lines = [
        l.strip()
        for l in path.read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.lstrip().startswith("#")
    ]
    if not lines:
        sys.exit("messages.txt contains no messages")
    return random.choice(lines)


def main():
    tz = ZoneInfo(os.environ.get("REMINDER_TZ", "Europe/Stockholm"))
    hour = int(os.environ.get("REMINDER_HOUR", "13"))
    now = datetime.now(tz)

    # GitHub Actions cron runs in UTC, so the workflow fires at two UTC times
    # (covering summer and winter time). Only the run that lands in the right
    # local hour actually sends.
    if not env_true("FORCE_SEND") and now.hour != hour:
        print(f"Local time is {now:%H:%M} {tz.key}, not {hour}:xx - skipping.")
        return

    message = pick_message()
    if env_true("DRY_RUN"):
        print(f"[dry run] would send: {message}")
        return

    token = os.environ.get("SLACK_BOT_TOKEN")
    users = [u.strip() for u in os.environ.get("SLACK_USER_ID", "").split(",") if u.strip()]
    if not token or not users:
        sys.exit("SLACK_BOT_TOKEN and SLACK_USER_ID must be set")

    for user in users:
        channel = slack("conversations.open", token, {"users": user})["channel"]["id"]
        slack("chat.postMessage", token, {"channel": channel, "text": message})
        print(f"Sent reminder to {user}")


if __name__ == "__main__":
    main()
