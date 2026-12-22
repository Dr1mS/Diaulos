"""OpenAI Codex conversations: which ones exist, and how a message reaches one.
Python 3.8+, standard library only. bridge.py loads this file.

Codex has its own way in: `codex queue --thread <id> --resume --message <text>` (0.149.0). The message
becomes the next user turn. Tried with 0.179.0 on Windows, each time delivered once:
  - TUI open and idle: the turn starts at once; during a turn: right after it;
  - TUI closed: the local Codex server resumes the conversation and runs the turn in the background;
  - TUI opened with --no-daemon: the TUI takes the message itself, in up to about 20 s, and Codex
    refuses to resume the conversation elsewhere ("already has an active writer").
Codex starts its local server with the TUI. deliver() starts it when it is not running: without it, a
closed conversation would keep the message until someone opens it again.

A conversation is codex:<last 12 hex digits of its id>, or codex:<name>. The list comes from the
database where Codex keeps it, opened read-only: <CODEX_HOME>/state_<n>.sqlite. Codex does not
document it; if its format changes, the list is empty and nothing else breaks.
"""
import contextlib
import os
import re
import shutil
import sqlite3
import subprocess
import time
from pathlib import Path

WINDOWS = os.name == "nt"
START_SECONDS = 20
QUEUE_SECONDS = 30
# Longest command line, with room for the rest of it: 32,767 characters on Windows, 128 KiB per argument on Linux.
MAX_COMMAND = 30_000 if WINDOWS else 100_000
COLUMNS = ("id", "name", "title", "cwd", "updated_at", "source", "thread_source", "archived")


class NotDelivered(Exception):
    """Codex did not take the message; the text says why."""


def home():
    return os.path.expanduser(os.environ.get("CODEX_HOME") or "~/.codex")


def command():
    """How to run codex, as a list, or None. Never through a .cmd file: cmd.exe would interpret the
    characters of a message (%, &, ", new lines)."""
    if os.environ.get("AGENT_BRIDGE_CODEX"):  # tests
        return os.environ["AGENT_BRIDGE_CODEX"].split(os.pathsep)
    found = shutil.which("codex")
    if found and (not WINDOWS or found.lower().endswith(".exe")):
        return [found]
    if found:  # installed with npm: codex.cmd runs this script
        script = os.path.join(os.path.dirname(found), "node_modules", "@openai", "codex", "bin", "codex.js")
        node = shutil.which("node")
        if node and os.path.exists(script):
            return [node, script]
    own = os.path.join(home(), "packages", "app-server-daemon", "current", "bin", "codex.exe" if WINDOWS else "codex")
    return [own] if os.path.exists(own) else None


def _database():
    folder = os.environ.get("CODEX_SQLITE_HOME") or home()
    found = []
    with contextlib.suppress(OSError):
        for name in os.listdir(folder):
            m = re.fullmatch(r"state_(\d+)\.sqlite", name)
            if m:
                found.append((int(m[1]), os.path.join(folder, name)))
    return max(found)[1] if found else None


def _rows(where="", values=()):
    path = _database()
    if not path:
        return []
    con = sqlite3.connect(Path(path).absolute().as_uri() + "?mode=ro", uri=True, timeout=2)
    try:
        con.row_factory = sqlite3.Row
        have = {row["name"] for row in con.execute("PRAGMA table_info(threads)")}
        columns = [c for c in COLUMNS if c in have]
        return [dict(row) for row in con.execute(f"SELECT {', '.join(columns)} FROM threads {where}", values)]
    finally:
        con.close()


def _subagent(row):
    return "subagent" in f"{row.get('source')} {row.get('thread_source')}".lower()


def conversations(days=None):
    """The conversations of a person, modified in the last `days` (None: all, `codex exec` runs included)."""
    found = []
    for row in _rows() if days is None else _rows("WHERE updated_at >= ?", (int(time.time() - days * 86400),)):
        if row.get("archived") or _subagent(row) or (days is not None and row.get("source") == "exec"):
            continue
        cwd = row.get("cwd") or ""
        found.append({"address": "codex:" + row["id"][-12:], "thread": row["id"], "name": row.get("name") or None,
                      "title": row.get("title") or "", "modified": row["updated_at"],
                      "workspace": cwd[4:] if cwd.startswith("\\\\?\\") else cwd})
    return sorted(found, key=lambda c: c["address"])


def sender(meta):
    """The address of the conversation that calls an MCP tool, from the `_meta` of the call, or None.
    A sub-agent sends as its main conversation: an answer to the sub-agent would find nobody."""
    thread, session = meta.get("threadId"), meta.get("sessionId")
    if not isinstance(thread, str) or not re.fullmatch(r"[0-9a-f-]{36}", thread):
        return None
    if isinstance(session, str) and session != thread and re.fullmatch(r"[0-9a-f-]{36}", session):
        with contextlib.suppress(sqlite3.Error, OSError):
            if any(_subagent(row) for row in _rows("WHERE id = ?", (thread,))):
                thread = session
    return "codex:" + thread[-12:]


def _run(args, seconds):
    # The local server that this may start outlives us: it must not inherit another agent's identity or keys.
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("CLAUDE", "ANTIGRAVITY_", "AGENT_BRIDGE_ADDRESS"))}
    return subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env,
                          cwd=os.path.expanduser("~"), timeout=seconds, encoding="utf-8", errors="replace",
                          creationflags=subprocess.CREATE_NO_WINDOW if WINDOWS else 0)


def fits(text):
    return (len(subprocess.list2cmdline([text])) if WINDOWS else len(text.encode("utf-8"))) <= MAX_COMMAND


def deliver(thread, text):
    """Hand `text` to the conversation. True when it wakes, False when it will read the message once
    someone opens it. NotDelivered when Codex did not take it."""
    codex = command()
    if not codex:
        raise NotDelivered("the codex command is not installed or not on PATH")
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        _run([*codex, "app-server", "daemon", "start"], START_SECONDS)
    try:
        done = _run([*codex, "queue", "--thread", thread, "--resume", "--message", text], QUEUE_SECONDS)
    except subprocess.TimeoutExpired:
        raise NotDelivered(f"codex queue gave no answer in {QUEUE_SECONDS} s; it may still deliver the message") from None
    except OSError as e:
        raise NotDelivered(f"codex queue did not start: {e}") from None
    if done.returncode:
        raise NotDelivered("codex queue: " + (done.stderr.strip()[-300:] or f"exit code {done.returncode}"))
    return "could not resume" not in done.stderr or "active writer" in done.stderr
