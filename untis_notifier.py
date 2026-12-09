#!/usr/bin/env python3
"""Schickt eine Push-Nachricht (via ntfy), wenn in WebUntis Stunden entfallen."""
import json
import os
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests

TZ = ZoneInfo("Europe/Berlin")
DAYS = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]

SERVER = os.environ["UNTIS_SERVER"]          # z. B. nessa.webuntis.com
SCHOOL = os.environ["UNTIS_SCHOOL"]          # Schulname, wie in der WebUntis-URL
USER = os.environ["UNTIS_USER"]
PASSWORD = os.environ["UNTIS_PASSWORD"]
NTFY_TOPIC = os.environ["NTFY_TOPIC"]        # dein geheimes Thema, z. B. untis-k3j9x2m4q8
NTFY_SERVER = os.environ.get("NTFY_SERVER", "https://ntfy.sh").rstrip("/")
STATE_FILE = os.environ.get("STATE_FILE", "state/notified.json")
DAYS_AHEAD = int(os.environ.get("DAYS_AHEAD", "7"))
NOTIFY_SUBSTITUTIONS = os.environ.get("NOTIFY_SUBSTITUTIONS", "0") == "1"

RPC_URL = f"https://{SERVER}/WebUntis/jsonrpc.do"


def rpc(session, method, params=None):
    r = session.post(
        RPC_URL,
        params={"school": SCHOOL},
        json={"id": "untis-notifier", "method": method, "params": params or {}, "jsonrpc": "2.0"},
        timeout=30,
    )
    r.raise_for_status()
    data = r.json()
    if "error" in data:
        raise RuntimeError(f"{method}: {data['error']}")
    return data["result"]


def mins(t):
    return (t // 100) * 60 + t % 100


def hhmm(t):
    return f"{t // 100:02d}:{t % 100:02d}"


def to_dt(d, t):
    s = str(d)
    return datetime(int(s[:4]), int(s[4:6]), int(s[6:]), t // 100, t % 100, tzinfo=TZ)


def merge_blocks(periods):
    """Aufeinanderfolgende Stunden desselben Fachs zu einem Block zusammenfassen."""
    periods.sort(key=lambda p: (p["date"], p["startTime"]))
    out = []
    for p in periods:
        prev = out[-1] if out else None
        if (
            prev
            and prev["date"] == p["date"]
            and prev["code"] == p["code"]
            and prev["_su"] == p["_su"]
            and 0 <= mins(p["startTime"]) - mins(prev["endTime"]) <= 20
        ):
            prev["endTime"] = p["endTime"]
        else:
            out.append(dict(p))
    return out


def label(items, table):
    names = []
    for x in items or []:
        info = table.get(x.get("id"), x)
        names.append(info.get("longname") or info.get("name") or str(x.get("id")))
    return ", ".join(names)


def load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def save_state(keys):
    os.makedirs(os.path.dirname(STATE_FILE) or ".", exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(keys), f)


def send_push(text):
    r = requests.post(
        f"{NTFY_SERVER}/{NTFY_TOPIC}",
        data=text.encode("utf-8"),
        headers={"Title": "Untis", "Priority": "high", "Tags": "warning"},
        timeout=30,
    )
    if r.status_code != 200:
        raise RuntimeError(f"ntfy Fehler {r.status_code}: {r.text[:200]}")


def main():
    now = datetime.now(TZ)
    s = requests.Session()
    s.headers["User-Agent"] = "untis-notifier/1.0"

    auth = rpc(s, "authenticate", {"user": USER, "password": PASSWORD, "client": "untis-notifier"})
    try:
        subjects = {x["id"]: x for x in rpc(s, "getSubjects")}
    except Exception:
        subjects = {}
    try:
        rooms = {x["id"]: x for x in rpc(s, "getRooms")}
    except Exception:
        rooms = {}

    try:
        periods = rpc(
            s,
            "getTimetable",
            {
                "options": {
                    "element": {"id": auth["personId"], "type": auth["personType"]},
                    "startDate": int(now.strftime("%Y%m%d")),
                    "endDate": int((now + timedelta(days=DAYS_AHEAD)).strftime("%Y%m%d")),
                    "showInfo": True,
                    "showSubstText": True,
                    "showLsText": True,
                }
            },
        )
    finally:
        try:
            rpc(s, "logout")
        except Exception:
            pass

    wanted = {"cancelled"} | ({"irregular"} if NOTIFY_SUBSTITUTIONS else set())
    relevant = []
    for p in periods:
        if p.get("code") not in wanted:
            continue
        if to_dt(p["date"], p["endTime"]) < now:
            continue  # schon vorbei
        p["_su"] = tuple(x.get("id") for x in p.get("su", []))
        relevant.append(p)

    blocks = merge_blocks(relevant)
    entries = []
    for p in blocks:
        key = f"{p['date']}-{p['startTime']}-{p['endTime']}-{p['code']}-{'/'.join(map(str, p['_su']))}"
        d = to_dt(p["date"], p["startTime"])
        subject = label(p.get("su"), subjects) or "Unterricht"
        room = label(p.get("ro"), rooms)
        note = p.get("substText") or p.get("lstext") or ""
        status = "entfällt" if p["code"] == "cancelled" else "Änderung/Vertretung"
        line = f"{DAYS[d.weekday()]} {d:%d.%m.} {hhmm(p['startTime'])}-{hhmm(p['endTime'])} {subject}: {status}"
        if room:
            line += f" (Raum {room})"
        if note:
            line += f" – {note}"
        entries.append((key, line))

    state = load_state()
    new = [(k, line) for k, line in entries if k not in state]
    if new:
        send_push("\n".join(line for _, line in new))
        print(f"{len(new)} neue Meldung(en) gesendet.")
    else:
        print("Keine neuen Ausfälle.")
    # Nur nach erfolgreichem Versand speichern; so geht nichts verloren.
    save_state({k for k, _ in entries})


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"FEHLER: {e}", file=sys.stderr)
        sys.exit(1)
