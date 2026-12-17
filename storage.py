# -*- coding: utf-8 -*-
"""
Нәтижелерді сақтау.

* Streamlit Cloud-та Secrets ішінде GITHUB_TOKEN және DATA_REPO берілсе,
  нәтижелер бөлек GitHub репозиторийіне (data/*.csv) жазылады - ешқашан өшпейді.
* Әйтпесе (компьютерде іске қосқанда) - жергілікті data/ папкасына жазылады.

Secrets үлгісі:
    TEACHER_PASSWORD = "..."
    GITHUB_TOKEN = "github_pat_..."
    DATA_REPO = "логин/trenazher-data"
"""

import base64
import csv
import io
import os
import threading
import time

import pandas as pd
import requests
import streamlit as st

_LOCAL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
_lock = threading.Lock()
_cache = {}          # name -> {"text": str, "sha": str|None, "pending": [str]}
_last_error = {"msg": ""}


def _secret(key):
    try:
        return st.secrets[key]
    except Exception:
        return None


def backend():
    """'github' немесе 'local'."""
    return "github" if _secret("GITHUB_TOKEN") and _secret("DATA_REPO") else "local"


def last_error():
    return _last_error["msg"]


# ---------------- GitHub ----------------
def _api(name):
    return f"https://api.github.com/repos/{_secret('DATA_REPO')}/contents/data/{name}"


def _headers(raw=False):
    return {
        "Authorization": f"Bearer {_secret('GITHUB_TOKEN')}",
        "Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def _gh_fetch(name):
    """(text, sha) қайтарады. Файл жоқ болса ("", None)."""
    r = requests.get(_api(name), headers=_headers(), timeout=15)
    if r.status_code == 404:
        return "", None
    r.raise_for_status()
    j = r.json()
    sha = j["sha"]
    if j.get("content"):
        text = base64.b64decode(j["content"]).decode("utf-8-sig")
    else:  # 1 МБ-тан үлкен файл
        r2 = requests.get(_api(name), headers=_headers(raw=True), timeout=30)
        r2.raise_for_status()
        text = r2.content.decode("utf-8-sig")
    return text, sha


def _gh_put(name, text, sha):
    body = {
        "message": f"natije: {name}",
        "content": base64.b64encode(text.encode("utf-8")).decode("ascii"),
    }
    if sha:
        body["sha"] = sha
    r = requests.put(_api(name), headers=_headers(), json=body, timeout=20)
    return r


def _entry(name):
    if name not in _cache:
        text, sha = _gh_fetch(name)
        _cache[name] = {"text": text, "sha": sha, "pending": []}
    return _cache[name]


def _line(row):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerow(row)
    return buf.getvalue()


def _gh_append(name, cols, row):
    e = _entry(name)
    if not e["text"]:
        e["text"] = _line(cols)
    line = _line(row)
    e["text"] += line
    e["pending"].append(line)

    for attempt in range(4):
        r = _gh_put(name, e["text"], e["sha"])
        if r.status_code in (200, 201):
            e["sha"] = r.json()["content"]["sha"]
            e["pending"] = []
            _last_error["msg"] = ""
            return
        if r.status_code in (409, 422):  # файл басқа жерден өзгерген: қайта оқып, біріктіреміз
            remote, sha = _gh_fetch(name)
            if not remote:
                remote = _line(cols)
            e["text"] = remote + "".join(e["pending"])
            e["sha"] = sha
            continue
        _last_error["msg"] = f"GitHub {r.status_code}: {r.text[:200]}"
        time.sleep(1 + attempt)
    # Сақталмаған жолдар жадта қалады және келесі жазуда қайта жіберіледі


# ---------------- Жалпы функциялар ----------------
def append_row(name, cols, row):
    with _lock:
        if backend() == "github":
            try:
                _gh_append(name, cols, row)
            except Exception as ex:  # оқушының жұмысын тоқтатпаймыз
                _last_error["msg"] = str(ex)
            return
        os.makedirs(_LOCAL_DIR, exist_ok=True)
        path = os.path.join(_LOCAL_DIR, name)
        new = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if new:
                w.writerow(cols)
            w.writerow(row)


def read_text(name):
    with _lock:
        if backend() == "github":
            try:
                return _entry(name)["text"]
            except Exception as ex:
                _last_error["msg"] = str(ex)
                return ""
        path = os.path.join(_LOCAL_DIR, name)
        if not os.path.exists(path):
            return ""
        with open(path, encoding="utf-8-sig") as f:
            return f.read()


def load(name, cols):
    text = read_text(name)
    if not text.strip():
        return pd.DataFrame(columns=cols)
    try:
        return pd.read_csv(io.StringIO(text))
    except Exception:
        return pd.DataFrame(columns=cols)


def download_bytes(name):
    """Excel дұрыс ашуы үшін BOM қосылған CSV."""
    text = read_text(name)
    return ("\ufeff" + text).encode("utf-8") if text else b""
