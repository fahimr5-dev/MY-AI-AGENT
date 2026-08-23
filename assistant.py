# ==============================================================================
#  PERSONAL AI ASSISTANT  --  a command-line assistant powered by DeepSeek
# ==============================================================================
#
#  WHAT THIS IS
#  ------------
#  A single-file personal assistant you talk to in your terminal. It remembers
#  you between sessions, keeps your to-do list, notes and reminders, tells you
#  the time in Dubai, does quick maths, searches the web, and acts as your IT
#  manager -- checking your laptop's health and its security settings, and
#  running a few safe tidy-up jobs. It decides on its own when to use those
#  tools; you just talk to it normally.
#
#  It can also speak: it reads its replies aloud out of the box, and with one
#  extra install you can talk to it with your microphone instead of typing.
#
#  A HONEST NOTE ON THE SECURITY SIDE
#  ----------------------------------
#  No program can make a laptop "unhackable", and this one does not claim to.
#  What it does is CHECK the handful of settings that genuinely keep intruders
#  out -- firewall, disk encryption, open network ports, remote login, pending
#  updates -- and tell you in plain English which ones are weak. Acting on that
#  advice is what protects you. It is a checkup, not a shield.
#
#
#  SETUP -- FOLLOW THESE FIVE STEPS ONCE
#  -------------------------------------
#
#  STEP 1.  Install Python (skip if you already have it).
#           Go to  https://www.python.org/downloads/  and install Python 3.9
#           or newer. On Windows, TICK THE BOX that says "Add Python to PATH"
#           during installation -- this matters.
#
#           To check it worked, open a terminal and type:
#               python3 --version        (Mac / Linux)
#               python --version         (Windows)
#           You should see something like "Python 3.12.1".
#
#  STEP 2.  Install the libraries this program needs.
#           In the same terminal, type:
#               pip3 install openai ddgs psutil       (Mac / Linux)
#               pip install openai ddgs psutil        (Windows)
#
#           Only "openai" is essential. "ddgs" adds web search and "psutil"
#           adds the battery/memory/open-ports checks -- without them the
#           program still runs and simply says those parts are unavailable.
#
#           TALKING TO IT (optional).
#           Having it read replies ALOUD needs nothing at all -- it uses the
#           voice already built into Windows, and is on by default.
#
#           To TALK to it with your microphone, also run:
#               pip install vosk sounddevice
#           Then type  /voice  while chatting. The first time, it offers to
#           download a 40 MB speech model. Everything you say is then
#           transcribed on your own laptop -- your voice is never uploaded.
#
#           While chatting you can type:
#               /voice   switch the microphone on or off
#               /mute    stop it reading replies aloud
#               /speak   start reading replies aloud again
#               /help    show these commands
#
#           Yes -- "openai", even though we are using DeepSeek. That is not a
#           mistake. DeepSeek deliberately made their service speak the same
#           language as OpenAI's, and DeepSeek's own documentation tells you to
#           install this library. There is no separate "deepseek" library to
#           install. Your messages go to DeepSeek's servers, not OpenAI's --
#           that is set by the DEEPSEEK_BASE_URL line further down.
#
#  STEP 3.  Get your API key.
#           Sign in at  https://platform.deepseek.com  -> "API keys" ->
#           "Create new API key". Copy it. It starts with  sk-
#           (Your account needs a little credit on it for the key to work.)
#
#  STEP 4.  Paste your API key into this file.
#           Scroll down about 30 lines to the line that reads:
#
#               API_KEY = ""
#
#           and put your key between the quotes, like this:
#
#               API_KEY = "sk-your-real-deepseek-key-goes-here"
#
#           Then save the file.
#
#           (Optional, more secure: leave API_KEY = "" and instead set an
#           environment variable named DEEPSEEK_API_KEY. The program checks
#           there too. If you don't know what that means, just use the line
#           above -- it works fine.)
#
#  STEP 5.  Run it. In the terminal, from the folder holding this file:
#               python3 assistant.py         (Mac / Linux)
#               python assistant.py          (Windows)
#
#           Type "exit" to quit.
#
#
#  FILES THIS PROGRAM CREATES (all beside this file, all plain text)
#  ----------------------------------------------------------------
#      memory.json      your name and any facts you asked it to remember
#      todos.json       your to-do list
#      reminders.json   your dated reminders
#      notes.json       your notes, grouped by topic
#      history.log      a timestamped transcript of every conversation
#
#  You can open any of them in Notepad / TextEdit. Deleting one just resets
#  that feature -- nothing breaks.
#
# ==============================================================================


# ------------------------------------------------------------------------------
# SECTION 1 -- SETTINGS YOU CAN CHANGE
# ------------------------------------------------------------------------------
# These are the only lines you're likely to ever want to edit.

# Paste your API key between the quotes on the next line (see STEP 4 above).
API_KEY = ""

# WHICH SERVICE IS YOUR KEY FOR?
# Put "deepseek" if you got your key from platform.deepseek.com.
# Put "openrouter" if you got your key from openrouter.ai.
# Both work identically -- OpenRouter is just a middleman that resells the same
# DeepSeek models (handy if you already have an OpenRouter account).
PROVIDER = "deepseek"

# The settings for each service. You shouldn't need to touch these; changing
# PROVIDER above picks the right set automatically.
PROVIDERS = {
    "deepseek": {
        "base_url": "https://api.deepseek.com",
        # "deepseek-v4-pro" is the capable model, and the one DeepSeek documents
        # as supporting tools -- this assistant is built on tools, so it's the
        # sensible default. Swap in "deepseek-v4-flash" to run roughly three
        # times cheaper and faster, at the cost of the odd missed tool call.
        "model": "deepseek-v4-pro",
        "key_name": "DEEPSEEK_API_KEY",
        "get_key_at": "https://platform.deepseek.com  ->  API keys",
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        # OpenRouter spells the same models differently -- cheaper alternative
        # here is "deepseek/deepseek-v4-flash-0731".
        "model": "deepseek/deepseek-v4-pro-0813",
        "key_name": "OPENROUTER_API_KEY",
        "get_key_at": "https://openrouter.ai/keys",
    },
}

# The most words-worth-of-text the assistant may produce in one reply. This is
# a safety ceiling, not a target -- normal replies are far shorter.
MAX_TOKENS = 16000

# Dubai does not observe daylight saving, so its clock is always UTC+4.
DUBAI_UTC_OFFSET_HOURS = 4

# ---- VOICE MODE ----
# VOICE_OUTPUT: the assistant reads its replies aloud. Works out of the box on
#   Windows using the voice already built into your system -- nothing to install.
# VOICE_INPUT: you speak instead of typing. This needs the extra setup in STEP 2
#   at the top of this file. Leave it False to start; you can switch voice on and
#   off at any time while chatting by typing  /voice  and  /mute .
VOICE_OUTPUT = True
VOICE_INPUT = False

# The offline speech model used when VOICE_INPUT is on. It runs entirely on your
# laptop -- your voice never leaves the machine. About 40 MB; the assistant
# offers to download it for you the first time you use voice input.
VOSK_MODEL_NAME = "vosk-model-small-en-us-0.15"
VOSK_MODEL_URL = "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"

# How long to keep listening for you to start speaking before giving up (seconds).
VOICE_LISTEN_TIMEOUT = 25

# Safety valve: how many times the assistant may use a tool before answering.
# Stops it from ever getting stuck in a loop. Ten is generous.
MAX_TOOL_ROUNDS = 10


# ------------------------------------------------------------------------------
# SECTION 2 -- IMPORTS (the built-in Python toolboxes this program borrows)
# ------------------------------------------------------------------------------
# Everything here except "openai" ships with Python itself -- nothing extra
# to install.

import ast            # used to read maths expressions safely
import json           # used to read and write the .json files
import math           # square roots and similar
import operator       # the actual + - * / operations for the calculator
import os             # used to look for the API key in the environment
import platform       # tells us if you're on Mac, Windows or Linux
import queue          # holds sound from the microphone while it's transcribed
import re             # tidies text up before it's read aloud
import shutil         # measures free disk space, deletes folders
import subprocess     # runs the small fixed set of system commands
import sys            # used to exit cleanly
from datetime import datetime, timedelta, timezone
from pathlib import Path

# The one non-built-in library. If this line fails, STEP 2 above wasn't done.
# (It's called "openai" but it talks to DeepSeek -- see STEP 2 for why.)
try:
    import openai
except ImportError:
    print()
    print("  I can't start: the 'openai' library isn't installed yet.")
    print()
    print("  Fix it by typing this in your terminal, then run me again:")
    print("      pip3 install openai       (Mac / Linux)")
    print("      pip install openai        (Windows)")
    print()
    print("  (Yes, 'openai' -- DeepSeek uses the same format, so this is the")
    print("   library their own documentation tells you to install.)")
    print()
    sys.exit(1)


# Two OPTIONAL extras. The assistant runs fine without them -- the matching
# tool just explains what to install instead of failing. Both are installed by
# the pip command in STEP 2 at the top of this file.
try:
    from ddgs import DDGS          # lets the assistant search the web
except ImportError:
    DDGS = None

try:
    import psutil                  # reads battery, memory and CPU details
except ImportError:
    psutil = None

try:                               # offline speech recognition (voice input)
    import vosk
    vosk.SetLogLevel(-1)           # keeps its technical chatter off your screen
except ImportError:
    vosk = None

try:
    import sounddevice             # reads sound from your microphone
except ImportError:
    sounddevice = None


# Work out which service we're pointing at, based on the PROVIDER setting above.
if PROVIDER not in PROVIDERS:
    print()
    print(f"  The PROVIDER setting says '{PROVIDER}', which I don't recognise.")
    print(f"  Open assistant.py and set it to one of: {', '.join(PROVIDERS)}")
    print()
    sys.exit(1)

SERVICE = PROVIDERS[PROVIDER]
MODEL = SERVICE["model"]


# ------------------------------------------------------------------------------
# SECTION 3 -- WHERE THE FILES LIVE
# ------------------------------------------------------------------------------
# We save data next to this script rather than in whatever folder you happen to
# be standing in, so the assistant finds its memory no matter how you launch it.

HERE = Path(__file__).resolve().parent
MEMORY_FILE = HERE / "memory.json"
TODOS_FILE = HERE / "todos.json"
REMINDERS_FILE = HERE / "reminders.json"
NOTES_FILE = HERE / "notes.json"
HISTORY_FILE = HERE / "history.log"


# ------------------------------------------------------------------------------
# SECTION 4 -- TIME HELPERS (everything happens in Dubai time)
# ------------------------------------------------------------------------------

DUBAI_TZ = timezone(timedelta(hours=DUBAI_UTC_OFFSET_HOURS), name="GST")


def now_dubai():
    """The current date and time in Dubai (GST, UTC+4)."""
    return datetime.now(DUBAI_TZ)


def today_dubai_iso():
    """Today's date in Dubai as plain text, e.g. '2026-08-23'."""
    return now_dubai().strftime("%Y-%m-%d")


def parse_date(text):
    """
    Turn text like '2026-08-30' into a real date.
    Returns None if the text isn't a date we understand -- we never crash here.
    """
    if not text:
        return None
    text = str(text).strip()
    for pattern in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            continue
    return None


# ------------------------------------------------------------------------------
# SECTION 5 -- READING AND WRITING THE DATA FILES
# ------------------------------------------------------------------------------
# Two small helpers used by everything below. They are deliberately forgiving:
# a missing or damaged file gives you an empty starting point instead of a
# crash, so the assistant always starts.

def load_json(path, default):
    """Read a .json file. If it's missing or unreadable, return `default`."""
    try:
        if not path.exists():
            return default
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        print(f"  (Note: {path.name} was unreadable, so I've started that file fresh.)")
        return default


def save_json(path, data):
    """Write data to a .json file. Returns True if it worked."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except OSError as e:
        print(f"  (Note: I couldn't save {path.name} -- {e})")
        return False


def log(line):
    """Append one timestamped line to history.log. Never interrupts the chat."""
    try:
        stamp = now_dubai().strftime("%Y-%m-%d %H:%M:%S GST")
        with open(HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{stamp}] {line}\n")
    except OSError:
        pass  # Logging failing is never a reason to stop a conversation.


# ------------------------------------------------------------------------------
# SECTION 6 -- THE SIX TOOLS
# ------------------------------------------------------------------------------
# Each tool is an ordinary Python function. The assistant reads the descriptions
# further down and decides for itself when to call one. Every tool returns plain
# text, because that's what gets handed back to the assistant.


# --- TOOL A: the clock -------------------------------------------------------

def tool_get_current_datetime():
    """Report the current date and time in Dubai."""
    n = now_dubai()
    return (
        f"Current Dubai time (GST, UTC+4): "
        f"{n.strftime('%A, %d %B %Y, %H:%M')} "
        f"(ISO date: {n.strftime('%Y-%m-%d')})"
    )


# --- TOOL B: the to-do list --------------------------------------------------

def tool_manage_todos(action, task=None, task_number=None):
    """Add a task, list tasks, or mark one done. Saved to todos.json."""
    todos = load_json(TODOS_FILE, [])

    if action == "add":
        if not task:
            return "Error: no task text was given, so nothing was added."
        todos.append({
            "task": task,
            "done": False,
            "added": today_dubai_iso(),
        })
        save_json(TODOS_FILE, todos)
        return f"Added to the to-do list: '{task}'. Open items: {sum(1 for t in todos if not t['done'])}."

    if action == "list":
        if not todos:
            return "The to-do list is empty."
        lines = []
        for i, t in enumerate(todos, start=1):
            mark = "[x]" if t["done"] else "[ ]"
            lines.append(f"{i}. {mark} {t['task']}  (added {t.get('added', 'unknown')})")
        return "To-do list:\n" + "\n".join(lines)

    if action == "done":
        if task_number is None:
            return "Error: tell me which item number to mark done. Use action 'list' first to see the numbers."
        try:
            index = int(task_number) - 1
        except (TypeError, ValueError):
            return f"Error: '{task_number}' isn't a valid item number."
        if index < 0 or index >= len(todos):
            return f"Error: there is no item {task_number}. The list has {len(todos)} item(s)."
        todos[index]["done"] = True
        todos[index]["completed"] = today_dubai_iso()
        save_json(TODOS_FILE, todos)
        return f"Marked done: '{todos[index]['task']}'. Open items remaining: {sum(1 for t in todos if not t['done'])}."

    return f"Error: unknown action '{action}'. Use 'add', 'list' or 'done'."


# --- TOOL C: reminders -------------------------------------------------------

def tool_manage_reminders(action, reminder=None, date=None):
    """Add a dated reminder, or list them. Saved to reminders.json."""
    reminders = load_json(REMINDERS_FILE, [])

    if action == "add":
        if not reminder:
            return "Error: no reminder text was given."
        when = parse_date(date)
        if when is None:
            return (
                "Error: I need a date in YYYY-MM-DD form (for example 2026-09-01). "
                "If the user said something like 'next Tuesday', check today's date "
                "with the clock tool first and work it out."
            )
        reminders.append({
            "reminder": reminder,
            "date": when.strftime("%Y-%m-%d"),
            "created": today_dubai_iso(),
        })
        reminders.sort(key=lambda r: r["date"])
        save_json(REMINDERS_FILE, reminders)
        return f"Reminder set for {when.strftime('%A %d %B %Y')}: '{reminder}'."

    if action == "list":
        if not reminders:
            return "There are no reminders set."
        today = parse_date(today_dubai_iso())
        lines = []
        for r in reminders:
            due = parse_date(r["date"])
            if due is None:
                status = "unknown date"
            elif due < today:
                status = f"OVERDUE by {(today - due).days} day(s)"
            elif due == today:
                status = "DUE TODAY"
            else:
                status = f"in {(due - today).days} day(s)"
            lines.append(f"- {r['date']}: {r['reminder']}  [{status}]")
        return "Reminders:\n" + "\n".join(lines)

    return f"Error: unknown action '{action}'. Use 'add' or 'list'."


def get_due_reminders():
    """
    Used at start-up, not by the assistant. Returns two lists:
    things overdue, and things due today.
    """
    reminders = load_json(REMINDERS_FILE, [])
    today = parse_date(today_dubai_iso())
    overdue, due_today = [], []
    for r in reminders:
        due = parse_date(r.get("date"))
        if due is None:
            continue
        if due < today:
            overdue.append(r)
        elif due == today:
            due_today.append(r)
    return overdue, due_today


# --- TOOL D: notes -----------------------------------------------------------

def tool_manage_notes(action, topic=None, content=None):
    """Save a note under a topic, read a topic back, or list all topics."""
    notes = load_json(NOTES_FILE, {})

    if action == "save":
        if not topic or not content:
            return "Error: saving a note needs both a topic and the note content."
        key = topic.strip().lower()
        notes.setdefault(key, []).append({
            "content": content,
            "saved": now_dubai().strftime("%Y-%m-%d %H:%M"),
        })
        save_json(NOTES_FILE, notes)
        return f"Note saved under '{topic}'. That topic now holds {len(notes[key])} note(s)."

    if action == "get":
        if not topic:
            return "Error: tell me which topic to read."
        key = topic.strip().lower()
        if key not in notes or not notes[key]:
            available = ", ".join(sorted(notes.keys())) or "none yet"
            return f"No notes found under '{topic}'. Topics that do exist: {available}."
        lines = [f"- ({n.get('saved', '?')}) {n['content']}" for n in notes[key]]
        return f"Notes on '{topic}':\n" + "\n".join(lines)

    if action == "list_topics":
        if not notes:
            return "There are no notes saved yet."
        lines = [f"- {t} ({len(v)} note(s))" for t, v in sorted(notes.items())]
        return "Note topics:\n" + "\n".join(lines)

    return f"Error: unknown action '{action}'. Use 'save', 'get' or 'list_topics'."


# --- TOOL E: the safe calculator ---------------------------------------------
# Python has a built-in way to evaluate maths, but it will run ANY code it is
# given, which is dangerous. So instead we take the expression apart and allow
# only arithmetic through -- numbers, brackets, + - * / % **, and a few named
# functions. Anything else is refused rather than run.

_ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

_ALLOWED_FUNCTIONS = {
    "round": round,
    "abs": abs,
    "min": min,
    "max": max,
    "sum": sum,
    "sqrt": math.sqrt,
}


def _evaluate_node(node):
    """Work through one piece of a maths expression, refusing anything unsafe."""
    if isinstance(node, ast.Expression):
        return _evaluate_node(node.body)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("only numbers are allowed")
        return node.value

    if isinstance(node, ast.BinOp):
        op = _ALLOWED_OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError("that operator isn't allowed")
        left, right = _evaluate_node(node.left), _evaluate_node(node.right)
        # Guard against something like 9**9**9, which would hang the program.
        if isinstance(node.op, ast.Pow) and (abs(right) > 100 or abs(left) > 1e6):
            raise ValueError("that power is too large to calculate safely")
        return op(left, right)

    if isinstance(node, ast.UnaryOp):
        op = _ALLOWED_OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError("that operator isn't allowed")
        return op(_evaluate_node(node.operand))

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _ALLOWED_FUNCTIONS:
            raise ValueError("only round, abs, min, max, sum and sqrt are allowed")
        if node.keywords:
            raise ValueError("named arguments aren't supported")
        args = [_evaluate_node(a) for a in node.args]
        return _ALLOWED_FUNCTIONS[node.func.id](*args)

    if isinstance(node, (ast.Tuple, ast.List)):
        return [_evaluate_node(e) for e in node.elts]

    raise ValueError("that isn't a plain arithmetic expression")


def tool_calculate(expression):
    """Do arithmetic safely. Handles percentages, currency sums, and the like."""
    if not expression or not str(expression).strip():
        return "Error: no expression was given."
    expression = str(expression).strip()
    if len(expression) > 500:
        return "Error: that expression is too long."
    try:
        tree = ast.parse(expression, mode="eval")
        result = _evaluate_node(tree)
    except ZeroDivisionError:
        return "Error: that divides by zero."
    except (ValueError, SyntaxError, TypeError) as e:
        return f"Error: I couldn't calculate '{expression}' -- {e}."
    except OverflowError:
        return "Error: that number is too large."

    # Present whole numbers cleanly (12.0 -> 12) and round long decimals.
    if isinstance(result, float):
        result = round(result, 10)
        if result == int(result):
            result = int(result)
    return f"{expression} = {result}"


# --- TOOL F: long-term memory ------------------------------------------------
# This is what makes the assistant remember you between sessions. It writes
# facts into memory.json, which is loaded back in every time it starts.

def tool_manage_memory(action, key=None, value=None):
    """Remember a fact, forget one, or list everything remembered."""
    memory = load_json(MEMORY_FILE, {})
    facts = memory.setdefault("facts", {})

    if action == "remember":
        if not key or not value:
            return "Error: remembering a fact needs both a short label and the fact itself."
        facts[key.strip().lower()] = value
        save_json(MEMORY_FILE, memory)
        return f"Remembered -- {key}: {value}"

    if action == "forget":
        if not key:
            return "Error: tell me which fact label to forget."
        removed = facts.pop(key.strip().lower(), None)
        save_json(MEMORY_FILE, memory)
        if removed is None:
            return f"There was nothing stored under '{key}'."
        return f"Forgotten: {key}."

    if action == "list":
        if not facts:
            return "Nothing is stored in long-term memory yet."
        return "Stored facts:\n" + "\n".join(f"- {k}: {v}" for k, v in facts.items())

    return f"Error: unknown action '{action}'. Use 'remember', 'forget' or 'list'."


# --- TOOL G: web search ------------------------------------------------------
# Uses DuckDuckGo, which needs no account and no API key.

def tool_web_search(query, max_results=5):
    """Search the web and return the top results as text."""
    if DDGS is None:
        return ("Error: web search isn't available because the 'ddgs' library "
                "isn't installed. Tell the user to run:  pip install ddgs")
    if not query or not str(query).strip():
        return "Error: no search terms were given."

    # Keep the result count sensible whatever the assistant asks for.
    try:
        count = max(1, min(int(max_results), 10))
    except (TypeError, ValueError):
        count = 5

    try:
        results = DDGS().text(str(query).strip(), max_results=count)
    except Exception as e:
        # Search is a scraper, so it can rate-limit or change without warning.
        return (f"Error: the web search failed ({e}). It may be temporarily "
                "rate-limited -- wait a moment, or answer from what you know "
                "and say the search didn't work.")

    if not results:
        return f"No results found for '{query}'."

    lines = [f"Top {len(results)} results for '{query}':", ""]
    for i, r in enumerate(results, start=1):
        lines.append(f"{i}. {r.get('title', 'Untitled')}")
        lines.append(f"   {r.get('body', '').strip()}")
        lines.append(f"   Source: {r.get('href', 'no link')}")
        lines.append("")
    return "\n".join(lines)


# --- TOOL H: laptop health check (READ-ONLY) ---------------------------------
# Everything here only LOOKS at your machine. Nothing in this tool changes,
# deletes or installs anything.

def _format_size(num_bytes):
    """Turn a raw byte count into something readable, e.g. '4.2 GB'."""
    step = 1024.0
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(num_bytes) < step:
            return f"{num_bytes:.1f} {unit}"
        num_bytes /= step
    return f"{num_bytes:.1f} PB"


def _check_disk():
    root = os.path.abspath(os.sep)
    total, used, free = shutil.disk_usage(root)
    percent_used = (used / total * 100) if total else 0
    verdict = "healthy"
    if percent_used > 95:
        verdict = "CRITICAL - almost completely full"
    elif percent_used > 85:
        verdict = "getting tight"
    return (f"Disk ({root}): {_format_size(free)} free of {_format_size(total)} "
            f"-- {percent_used:.0f}% used, {verdict}")


def _check_system():
    bits = [
        f"System: {platform.system()} {platform.release()}",
        f"Machine: {platform.machine()}",
        f"Python: {platform.python_version()}",
    ]
    if psutil is not None:
        try:
            up = now_dubai() - datetime.fromtimestamp(psutil.boot_time(), DUBAI_TZ)
            days, seconds = up.days, up.seconds
            bits.append(f"Uptime: {days}d {seconds // 3600}h {(seconds % 3600) // 60}m")
        except Exception:
            pass
    return "\n".join(bits)


def _check_memory():
    if psutil is None:
        return "Memory: unavailable (the 'psutil' library isn't installed)"
    mem = psutil.virtual_memory()
    verdict = "healthy" if mem.percent < 85 else "under pressure"
    cpu = psutil.cpu_percent(interval=0.4)
    return (f"Memory: {_format_size(mem.available)} free of "
            f"{_format_size(mem.total)} -- {mem.percent:.0f}% used, {verdict}\n"
            f"CPU: {cpu:.0f}% busy across {psutil.cpu_count()} cores")


def _check_battery():
    if psutil is None:
        return "Battery: unavailable (the 'psutil' library isn't installed)"
    try:
        battery = psutil.sensors_battery()
    except Exception:
        battery = None
    if battery is None:
        return "Battery: none detected (likely a desktop machine)"
    state = "charging" if battery.power_plugged else "on battery"
    line = f"Battery: {battery.percent:.0f}%, {state}"
    if not battery.power_plugged and battery.secsleft and battery.secsleft > 0:
        line += f" -- roughly {battery.secsleft // 3600}h {(battery.secsleft % 3600) // 60}m left"
    return line


def _check_network():
    """Confirm we can actually reach the internet, without downloading anything."""
    import socket
    try:
        with socket.create_connection(("1.1.1.1", 53), timeout=3):
            return "Network: online"
    except OSError:
        return "Network: OFFLINE -- no internet connection detected"


def _check_large_files():
    """Find the biggest files in the user's home folder, so space can be freed."""
    home = Path.home()
    big = []
    scanned = 0
    started = now_dubai()

    def walk(folder, depth=0):
        nonlocal scanned
        # Stop if this is taking too long or has gone too deep -- a health
        # check should never freeze the assistant.
        if depth > 4 or scanned > 60000:
            return
        if (now_dubai() - started).total_seconds() > 12:
            return
        try:
            for entry in os.scandir(folder):
                scanned += 1
                try:
                    if entry.is_file(follow_symlinks=False):
                        size = entry.stat(follow_symlinks=False).st_size
                        if size > 100 * 1024 * 1024:     # bigger than 100 MB
                            big.append((size, entry.path))
                    elif entry.is_dir(follow_symlinks=False):
                        if entry.name.startswith((".", "$")) or entry.name == "node_modules":
                            continue
                        walk(entry.path, depth + 1)
                except (OSError, PermissionError):
                    continue
        except (OSError, PermissionError):
            return

    walk(home)
    if not big:
        return "Large files: nothing over 100 MB found in your home folder."
    big.sort(reverse=True)
    lines = ["Largest files in your home folder:"]
    for size, path in big[:10]:
        lines.append(f"  {_format_size(size):>10}  {path}")
    return "\n".join(lines)


def tool_laptop_health(check="summary"):
    """Report on the laptop's condition. Reads only -- never changes anything."""
    checks = {
        "disk": _check_disk,
        "memory": _check_memory,
        "battery": _check_battery,
        "system": _check_system,
        "network": _check_network,
        "large_files": _check_large_files,
    }

    if check == "summary":
        parts = []
        for name in ("system", "disk", "memory", "battery", "network"):
            try:
                parts.append(checks[name]())
            except Exception as e:
                parts.append(f"{name}: couldn't be read ({e})")
        return "LAPTOP HEALTH\n" + "\n".join(parts)

    if check in checks:
        try:
            return checks[check]()
        except Exception as e:
            return f"Error: couldn't run the '{check}' check ({e})."

    return (f"Error: unknown check '{check}'. Choose from: summary, disk, "
            "memory, battery, system, network, large_files.")


# --- TOOL I: safe maintenance actions ----------------------------------------
# IMPORTANT SAFETY NOTE, in plain English:
# The assistant can only pick an action NAME from the fixed list below. It can
# never invent or supply a command of its own, so it cannot be talked into
# running something harmful. Every action that changes anything also stops and
# asks you to type "yes" first.

def _confirm(prompt_text):
    """Stop and ask the human before changing anything. Anything but 'yes' = no."""
    print()
    print(f"  {prompt_text}")
    try:
        answer = input("  Type 'yes' to go ahead, anything else to cancel: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    return answer == "yes"


def _fix_list_startup():
    """Read-only: show which programs launch automatically at login."""
    system = platform.system()
    folders = []
    if system == "Darwin":
        folders = [Path.home() / "Library/LaunchAgents", Path("/Library/LaunchAgents")]
    elif system == "Linux":
        folders = [Path.home() / ".config/autostart", Path("/etc/xdg/autostart")]
    elif system == "Windows":
        folders = [Path(os.environ.get("APPDATA", "")) /
                   "Microsoft/Windows/Start Menu/Programs/Startup"]

    lines = []
    for folder in folders:
        try:
            if folder.exists():
                entries = sorted(p.name for p in folder.iterdir() if not p.name.startswith("."))
                lines.append(f"{folder}:")
                lines.extend(f"  - {name}" for name in entries) if entries else lines.append("  (none)")
        except (OSError, PermissionError):
            lines.append(f"{folder}: couldn't be read (permission denied)")

    if not lines:
        return "Startup items: nothing readable found on this system."
    return "Programs that start automatically at login:\n" + "\n".join(lines)


def _fix_clear_temp():
    """Delete temporary files older than a week. Asks first."""
    import tempfile
    temp_dir = Path(tempfile.gettempdir())
    cutoff = now_dubai().timestamp() - (7 * 24 * 60 * 60)

    victims, total = [], 0
    try:
        for entry in os.scandir(temp_dir):
            try:
                if entry.is_file(follow_symlinks=False) and entry.stat().st_mtime < cutoff:
                    victims.append(entry.path)
                    total += entry.stat().st_size
            except (OSError, PermissionError):
                continue
    except (OSError, PermissionError):
        return f"Error: couldn't read the temporary folder at {temp_dir}."

    if not victims:
        return f"Nothing to clear -- no temporary files older than 7 days in {temp_dir}."

    if not _confirm(f"This will delete {len(victims)} temporary file(s) "
                    f"({_format_size(total)}) from {temp_dir}, all older than a week."):
        return "Cancelled by the user -- nothing was deleted."

    deleted, freed, failed = 0, 0, 0
    for path in victims:
        try:
            size = os.path.getsize(path)
            os.remove(path)
            deleted += 1
            freed += size
        except (OSError, PermissionError):
            failed += 1

    result = f"Deleted {deleted} temporary file(s), freeing {_format_size(freed)}."
    if failed:
        result += f" {failed} file(s) were in use and left alone."
    return result


def _fix_empty_trash():
    """Empty the desktop trash / recycle bin. Asks first."""
    system = platform.system()

    if system == "Windows":
        if not _confirm("This will permanently empty your Recycle Bin."):
            return "Cancelled by the user -- the Recycle Bin was left alone."
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", "Clear-RecycleBin -Force"],
                           capture_output=True, timeout=60, check=False)
            return "Recycle Bin emptied."
        except (OSError, subprocess.SubprocessError) as e:
            return f"Error: couldn't empty the Recycle Bin ({e})."

    trash = (Path.home() / ".Trash" if system == "Darwin"
             else Path.home() / ".local/share/Trash/files")
    if not trash.exists():
        return f"No trash folder found at {trash} -- nothing to empty."

    items = list(trash.iterdir())
    if not items:
        return "The trash is already empty."

    if not _confirm(f"This will permanently delete {len(items)} item(s) from {trash}."):
        return "Cancelled by the user -- the trash was left alone."

    removed, failed = 0, 0
    for item in items:
        try:
            shutil.rmtree(item) if item.is_dir() else item.unlink()
            removed += 1
        except (OSError, PermissionError):
            failed += 1
    result = f"Emptied {removed} item(s) from the trash."
    if failed:
        result += f" {failed} item(s) couldn't be removed."
    return result


def _fix_flush_dns():
    """Clear the DNS cache -- the usual fix for 'this site won't load'."""
    system = platform.system()
    commands = {
        "Darwin": [["dscacheutil", "-flushcache"]],
        "Linux": [["resolvectl", "flush-caches"]],
        "Windows": [["ipconfig", "/flushdns"]],
    }
    if system not in commands:
        return f"Error: I don't know how to flush the DNS cache on {system}."

    if not _confirm("This will clear your DNS cache. Harmless -- it just makes "
                    "your laptop look website addresses up fresh."):
        return "Cancelled by the user."

    for command in commands[system]:
        try:
            done = subprocess.run(command, capture_output=True, timeout=30, check=False)
            if done.returncode == 0:
                return "DNS cache flushed. Try loading the page again."
            detail = (done.stderr or b"").decode(errors="replace").strip()
            return (f"The DNS flush was refused: {detail or 'permission denied'}. "
                    "On Mac and Linux this usually needs an administrator, so it "
                    "may need running manually with sudo.")
        except FileNotFoundError:
            return f"Error: the '{command[0]}' command isn't available on this machine."
        except (OSError, subprocess.SubprocessError) as e:
            return f"Error: the DNS flush failed ({e})."


def _fix_enable_firewall():
    """Switch the firewall on. Needs administrator rights on most systems."""
    system = platform.system()
    commands = {
        "Darwin": ["/usr/libexec/ApplicationFirewall/socketfilterfw", "--setglobalstate", "on"],
        "Linux": ["ufw", "enable"],
        "Windows": ["netsh", "advfirewall", "set", "allprofiles", "state", "on"],
    }
    if system not in commands:
        return f"Error: I don't know how to enable the firewall on {system}."

    if not _confirm("This will switch your firewall ON. Recommended -- it blocks "
                    "incoming connections you didn't ask for."):
        return "Cancelled by the user -- the firewall was left as it was."

    out, code = _run(commands[system], timeout=30)
    if code == 0:
        return "Firewall enabled. Re-run the security check to confirm."
    return ("The firewall couldn't be switched on -- this normally needs "
            "administrator rights. Turn it on in your system settings instead: "
            "Mac: System Settings > Network > Firewall. "
            "Windows: Windows Security > Firewall & network protection.")


def tool_laptop_fix(action):
    """Run one of a small, fixed set of safe maintenance actions."""
    actions = {
        "list_startup": _fix_list_startup,
        "clear_temp": _fix_clear_temp,
        "empty_trash": _fix_empty_trash,
        "flush_dns": _fix_flush_dns,
        "enable_firewall": _fix_enable_firewall,
    }
    if action not in actions:
        return (f"Error: '{action}' is not an allowed action. The only permitted "
                f"actions are: {', '.join(actions)}.")
    try:
        return actions[action]()
    except Exception as e:
        return f"Error: the '{action}' action failed ({e}). Nothing else was changed."


# --- TOOL J: security posture audit (READ-ONLY) ------------------------------
# An honest word about what this is:
# No program can make a laptop "unhackable". What actually keeps you safe is a
# handful of boring settings being switched on. This tool CHECKS those settings
# and tells you which ones are weak. It reads only -- it changes nothing.
# (Switching the firewall on is available separately, under laptop_fix.)

def _run(command, timeout=15):
    """Run one fixed command and hand back its output. Never fails loudly."""
    try:
        done = subprocess.run(command, capture_output=True, timeout=timeout, check=False)
        return (done.stdout or b"").decode(errors="replace").strip(), done.returncode
    except (OSError, subprocess.SubprocessError):
        return "", -1


def _audit_firewall():
    system = platform.system()
    if system == "Darwin":
        out, code = _run(["/usr/libexec/ApplicationFirewall/socketfilterfw", "--getglobalstate"])
        if code != 0:
            return "WARN", "Firewall: couldn't be read on this Mac."
        if "enabled" in out.lower():
            return "OK", "Firewall: ON"
        return "RISK", "Firewall: OFF -- anything listening on your machine is reachable from the local network."
    if system == "Linux":
        out, code = _run(["ufw", "status"])
        if code != 0:
            return "WARN", "Firewall: couldn't be read (ufw not installed, or needs admin)."
        if "inactive" in out.lower():
            return "RISK", "Firewall: OFF (ufw inactive)."
        return "OK", "Firewall: ON (ufw active)"
    if system == "Windows":
        out, code = _run(["netsh", "advfirewall", "show", "allprofiles", "state"])
        if code != 0:
            return "WARN", "Firewall: couldn't be read."
        if "OFF" in out.upper():
            return "RISK", "Firewall: OFF for at least one network profile."
        return "OK", "Firewall: ON for all profiles"
    return "WARN", f"Firewall: unknown how to check on {system}."


def _audit_encryption():
    system = platform.system()
    if system == "Darwin":
        out, code = _run(["fdesetup", "status"])
        if code != 0:
            return "WARN", "Disk encryption: couldn't be read."
        if "On" in out:
            return "OK", "Disk encryption: ON (FileVault)"
        return "RISK", "Disk encryption: OFF -- anyone who steals the laptop can read every file."
    if system == "Windows":
        out, code = _run(["manage-bde", "-status", "C:"])
        if code != 0:
            return "WARN", "Disk encryption: couldn't be read (BitLocker check needs admin)."
        if "Protection On" in out:
            return "OK", "Disk encryption: ON (BitLocker)"
        return "RISK", "Disk encryption: OFF -- anyone who steals the laptop can read every file."
    if system == "Linux":
        out, _ = _run(["lsblk", "-o", "TYPE"])
        if "crypt" in out:
            return "OK", "Disk encryption: ON (an encrypted volume is present)"
        return "WARN", "Disk encryption: no encrypted volume detected."
    return "WARN", "Disk encryption: unknown how to check here."


def _audit_open_ports():
    """The important one: what on this laptop is reachable from outside it."""
    if psutil is None:
        return "WARN", "Open ports: unavailable (the 'psutil' library isn't installed)."
    try:
        connections = psutil.net_connections(kind="inet")
    except (psutil.AccessDenied, PermissionError):
        return "WARN", "Open ports: needs administrator rights to read on this machine."
    except Exception as e:
        return "WARN", f"Open ports: couldn't be read ({e})."

    exposed = []
    for c in connections:
        if c.status != "LISTEN" or not c.laddr:
            continue
        ip = c.laddr.ip
        # Bound to localhost only = not reachable from the network = fine.
        if ip in ("127.0.0.1", "::1"):
            continue
        name = "unknown program"
        try:
            if c.pid:
                name = psutil.Process(c.pid).name()
        except Exception:
            pass
        exposed.append(f"    port {c.laddr.port} -- {name}")

    if not exposed:
        return "OK", "Open ports: nothing is listening to the outside network."
    unique = sorted(set(exposed))
    return "RISK", ("Open ports: these are reachable from your network --\n" +
                    "\n".join(unique) +
                    "\n    Anything here you don't recognise is worth closing.")


def _audit_remote_login():
    system = platform.system()
    if system == "Darwin":
        out, code = _run(["systemsetup", "-getremotelogin"])
        if code != 0:
            return "WARN", "Remote login: needs admin rights to check."
        if "On" in out:
            return "RISK", "Remote login (SSH): ON -- others can log in over the network. Turn it off unless you use it."
        return "OK", "Remote login (SSH): OFF"
    if system == "Linux":
        out, _ = _run(["systemctl", "is-active", "ssh"])
        out2, _ = _run(["systemctl", "is-active", "sshd"])
        if "active" in (out, out2):
            return "WARN", "Remote login (SSH): running -- fine if deliberate, a risk if not."
        return "OK", "Remote login (SSH): not running"
    if system == "Windows":
        out, _ = _run(["powershell", "-NoProfile", "-Command",
                       "(Get-Service sshd -ErrorAction SilentlyContinue).Status"])
        if "Running" in out:
            return "WARN", "Remote login (SSH): running -- fine if deliberate, a risk if not."
        return "OK", "Remote login (SSH): not running"
    return "WARN", "Remote login: unknown how to check here."


def _audit_updates():
    system = platform.system()
    if system == "Darwin":
        out, code = _run(["softwareupdate", "-l"], timeout=60)
        if code != 0 and not out:
            return "WARN", "Updates: couldn't be checked."
        if "No new software available" in out:
            return "OK", "Updates: system is up to date"
        return "RISK", "Updates: updates are waiting to be installed -- unpatched software is the most common way in."
    if system == "Linux":
        out, code = _run(["apt", "list", "--upgradable"], timeout=60)
        if code != 0:
            return "WARN", "Updates: couldn't be checked automatically."
        pending = [l for l in out.splitlines() if "/" in l and "Listing" not in l]
        if pending:
            return "RISK", f"Updates: {len(pending)} package(s) need updating."
        return "OK", "Updates: system is up to date"
    if system == "Windows":
        return "WARN", "Updates: check Windows Update manually -- it can't be read reliably without admin."
    return "WARN", "Updates: unknown how to check here."


def tool_security_audit(check="all"):
    """Check the settings that actually protect the laptop. Reads only."""
    checks = {
        "firewall": _audit_firewall,
        "encryption": _audit_encryption,
        "open_ports": _audit_open_ports,
        "remote_login": _audit_remote_login,
        "updates": _audit_updates,
    }

    chosen = list(checks) if check == "all" else ([check] if check in checks else None)
    if chosen is None:
        return (f"Error: unknown check '{check}'. Choose from: all, "
                f"{', '.join(checks)}.")

    lines, risks = [], 0
    for name in chosen:
        try:
            verdict, detail = checks[name]()
        except Exception as e:
            verdict, detail = "WARN", f"{name}: couldn't be checked ({e})"
        if verdict == "RISK":
            risks += 1
        lines.append(f"[{verdict}] {detail}")

    header = "SECURITY CHECK"
    if check == "all":
        header += (f" -- {risks} issue(s) needing attention" if risks
                   else " -- nothing alarming found")
    return header + "\n" + "\n".join(lines)


# ------------------------------------------------------------------------------
# SECTION 7 -- DESCRIBING THE TOOLS TO THE ASSISTANT
# ------------------------------------------------------------------------------
# This is the menu the assistant reads. The wording of each "description" is
# what teaches it when to reach for that tool, so they're written carefully.

TOOLS = [
    {
        "name": "get_current_datetime",
        "description": (
            "Get the current date, day of the week and time in Dubai (GST, UTC+4). "
            "Use this whenever the user mentions today, tomorrow, this week, or any "
            "relative time -- always check the real date before working one out."
        ),
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "manage_todos",
        "description": (
            "Manage the user's to-do list. 'add' puts a new task on the list, "
            "'list' shows every task with its number, 'done' marks a task complete "
            "by its number. To mark something done you usually need to 'list' first "
            "to find the right number."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["add", "list", "done"],
                    "description": "What to do with the list.",
                },
                "task": {
                    "type": "string",
                    "description": "The task text. Required when action is 'add'.",
                },
                "task_number": {
                    "type": "integer",
                    "description": "Which numbered item to complete. Required when action is 'done'.",
                },
            },
            "required": ["action"],
        },
    },
    {
        "name": "manage_reminders",
        "description": (
            "Set or review dated reminders. 'add' needs the reminder text and a date "
            "in YYYY-MM-DD form; if the user says something relative like 'Friday' or "
            "'in three days', call get_current_datetime first and calculate the real "
            "date. 'list' shows all reminders with how near or overdue each one is."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["add", "list"],
                    "description": "Whether to add a reminder or list them.",
                },
                "reminder": {
                    "type": "string",
                    "description": "What to be reminded about. Required when action is 'add'.",
                },
                "date": {
                    "type": "string",
                    "description": "The due date as YYYY-MM-DD. Required when action is 'add'.",
                },
            },
            "required": ["action"],
        },
    },
    {
        "name": "manage_notes",
        "description": (
            "Keep notes grouped by topic. 'save' files a note under a topic, "
            "'get' reads back everything stored under a topic, and 'list_topics' "
            "shows which topics exist. Use this for anything the user says to write "
            "down, jot down, or make a note of."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["save", "get", "list_topics"],
                    "description": "What to do with the notes.",
                },
                "topic": {
                    "type": "string",
                    "description": "The topic heading, e.g. 'travel' or 'car'. Required for 'save' and 'get'.",
                },
                "content": {
                    "type": "string",
                    "description": "The note itself. Required when action is 'save'.",
                },
            },
            "required": ["action"],
        },
    },
    {
        "name": "calculate",
        "description": (
            "Evaluate an arithmetic expression exactly -- percentages, currency "
            "totals, splits, margins. Supports + - * / %, brackets, ** for powers, "
            "and round, abs, min, max, sum, sqrt. Use this rather than doing sums "
            "in your head; it does not understand currency symbols, so pass numbers "
            "only, e.g. '4500 * 0.05'."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "The arithmetic to evaluate, e.g. '(1200 + 340) * 1.05'.",
                }
            },
            "required": ["expression"],
        },
    },
    {
        "name": "manage_memory",
        "description": (
            "Long-term memory that survives between sessions. Use 'remember' whenever "
            "the user tells you something durable about themselves -- their name, job, "
            "preferences, family, recurring commitments, how they like things done. "
            "Give each fact a short lower-case label and the fact as the value. "
            "'forget' removes a fact, 'list' shows everything stored. Save facts "
            "quietly as they come up; don't ask permission first."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["remember", "forget", "list"],
                    "description": "What to do with memory.",
                },
                "key": {
                    "type": "string",
                    "description": "Short label for the fact, e.g. 'coffee_order' or 'employer'.",
                },
                "value": {
                    "type": "string",
                    "description": "The fact itself. Required when action is 'remember'.",
                },
            },
            "required": ["action"],
        },
    },
    {
        "name": "web_search",
        "description": (
            "Search the web via DuckDuckGo and get back the top results with "
            "titles, summaries and links. Use this for anything you can't know "
            "from memory: current news, prices, opening times, product details, "
            "recent events, or checking a fact. Also use it when the user asks "
            "about anything after your training cut-off. Always tell the user "
            "where the information came from."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "What to search for. Write it as a good search query, not a full sentence.",
                },
                "max_results": {
                    "type": "integer",
                    "description": "How many results to fetch, 1 to 10. Defaults to 5.",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "laptop_health",
        "description": (
            "Check the condition of the user's laptop. This only reads -- it "
            "changes nothing. 'summary' gives the overall picture and is the "
            "right default. Use the specific checks when the user asks about one "
            "thing: 'disk' for storage, 'memory' for RAM and CPU load, 'battery', "
            "'system' for OS and uptime, 'network' for whether the internet is "
            "reachable, and 'large_files' to find what's eating disk space "
            "(that one takes a few seconds to scan)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "check": {
                    "type": "string",
                    "enum": ["summary", "disk", "memory", "battery", "system", "network", "large_files"],
                    "description": "Which check to run. Defaults to 'summary'.",
                }
            },
            "required": [],
        },
    },
    {
        "name": "security_audit",
        "description": (
            "Check the settings that actually protect the laptop from intruders: "
            "firewall, disk encryption, which ports are open to the network, "
            "whether remote login is on, and whether security updates are "
            "pending. Reads only -- changes nothing. Use 'all' for a full report. "
            "Each result is graded OK, WARN or RISK. When something comes back "
            "RISK, explain in plain English what the actual danger is and what "
            "the user should do about it -- don't just repeat the label."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "check": {
                    "type": "string",
                    "enum": ["all", "firewall", "encryption", "open_ports", "remote_login", "updates"],
                    "description": "Which security check to run. Defaults to 'all'.",
                }
            },
            "required": [],
        },
    },
    {
        "name": "laptop_fix",
        "description": (
            "Perform one maintenance action from a small fixed list. "
            "'list_startup' shows what launches at login (read-only). "
            "'clear_temp' deletes temporary files older than a week. "
            "'empty_trash' empties the trash or recycle bin. "
            "'flush_dns' clears the DNS cache, the usual fix when a site won't "
            "load. 'enable_firewall' switches the firewall on. "
            "Everything that changes anything stops and asks the user to confirm "
            "first, so you may suggest one freely -- but never claim an action "
            "was done until the tool result says so, because the user may have "
            "cancelled it."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["list_startup", "clear_temp", "empty_trash", "flush_dns", "enable_firewall"],
                    "description": "Which of the permitted actions to run.",
                }
            },
            "required": ["action"],
        },
    },
]


# DeepSeek expects each tool wrapped in a small envelope: the whole description
# nested under "function", with the input list called "parameters" rather than
# "input_schema". Rather than clutter the readable list above with that nesting,
# we do the wrapping here, once, automatically.
WIRE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": t["name"],
            "description": t["description"],
            "parameters": t["input_schema"],
        },
    }
    for t in TOOLS
]


# This maps each tool name to the Python function that actually does the work.
TOOL_FUNCTIONS = {
    "get_current_datetime": tool_get_current_datetime,
    "manage_todos": tool_manage_todos,
    "manage_reminders": tool_manage_reminders,
    "manage_notes": tool_manage_notes,
    "calculate": tool_calculate,
    "manage_memory": tool_manage_memory,
    "web_search": tool_web_search,
    "laptop_health": tool_laptop_health,
    "security_audit": tool_security_audit,
    "laptop_fix": tool_laptop_fix,
}


def run_tool(name, tool_input):
    """
    Run one tool and return its answer as text. If a tool goes wrong we return
    the problem as a message instead of crashing -- the assistant reads it and
    recovers on its own.
    """
    function = TOOL_FUNCTIONS.get(name)
    if function is None:
        return f"Error: there is no tool called '{name}'."
    try:
        return function(**tool_input)
    except TypeError as e:
        return f"Error: that tool was called with the wrong details -- {e}."
    except Exception as e:
        return f"Error while running {name}: {e}"


# ------------------------------------------------------------------------------
# SECTION 7B -- VOICE: SPEAKING AND LISTENING
# ------------------------------------------------------------------------------
# Two separate abilities, and either can be used without the other:
#   SPEAKING  - reads replies aloud using the voice already built into Windows.
#               Nothing to install.
#   LISTENING - you talk instead of typing. Runs entirely on your laptop using
#               a small offline model, so your voice is never sent anywhere.


# --- Speaking ----------------------------------------------------------------

def _speakable(text):
    """
    Tidy a reply for reading aloud. Screen punctuation like bullets and dashes
    sounds odd spoken, and a very long answer is tiring to sit through, so we
    trim it and let the written version on screen carry the detail.
    """
    text = re.sub(r"[*_`#>|]", " ", text)          # markdown-ish symbols
    text = re.sub(r"^\s*[-•]\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"https?://\S+", "a link on screen", text)
    text = re.sub(r"\s+", " ", text).strip()

    limit = 700
    if len(text) > limit:
        cut = text[:limit]
        # Stop at the last full sentence rather than mid-word.
        stop = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
        text = (cut[:stop + 1] if stop > 200 else cut) + " The rest is on screen."
    return text


def speak(text):
    """
    Read text aloud using the operating system's own voice.
    Silent failure by design: if speech doesn't work, you still have the reply
    on screen, and an error about it would be more annoying than the problem.
    """
    if not VOICE_OUTPUT:
        return
    spoken = _speakable(text)
    if not spoken:
        return

    system = platform.system()
    try:
        if system == "Windows":
            # The text is written to a temporary file and PowerShell is told to
            # read THAT, rather than pasting the words into the command itself.
            # This matters: a reply containing quotes or symbols could otherwise
            # confuse -- or be misread as part of -- the command.
            import tempfile
            handle = tempfile.NamedTemporaryFile("w", suffix=".txt",
                                                 delete=False, encoding="utf-8")
            handle.write(spoken)
            handle.close()
            safe_path = handle.name.replace("'", "''")
            script = ("Add-Type -AssemblyName System.Speech; "
                      "$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                      f"$speaker.Speak([IO.File]::ReadAllText('{safe_path}'))")
            try:
                subprocess.run(["powershell", "-NoProfile", "-Command", script],
                               capture_output=True, timeout=180, check=False)
            finally:
                try:
                    os.remove(handle.name)
                except OSError:
                    pass

        elif system == "Darwin":
            subprocess.run(["say", spoken], capture_output=True, timeout=180, check=False)

        elif system == "Linux":
            done = subprocess.run(["spd-say", "-w", spoken],
                                  capture_output=True, timeout=180, check=False)
            if done.returncode != 0:
                subprocess.run(["espeak", spoken], capture_output=True,
                               timeout=180, check=False)

    except KeyboardInterrupt:
        pass          # Ctrl-C simply skips the rest of the sentence
    except (OSError, subprocess.SubprocessError):
        pass          # no voice available; the reply is still on screen


def speech_available():
    """Is there any way to read text aloud on this machine?"""
    system = platform.system()
    if system == "Windows":
        return shutil.which("powershell") is not None
    if system == "Darwin":
        return shutil.which("say") is not None
    return shutil.which("spd-say") is not None or shutil.which("espeak") is not None


# --- Listening ---------------------------------------------------------------

_VOICE_MODEL = None       # loaded once, then kept in memory


def _model_folder():
    return HERE / VOSK_MODEL_NAME


def ensure_voice_model():
    """
    Make sure the offline speech model is on disk, offering to fetch it the
    first time. Returns True if the model is ready to use.
    """
    folder = _model_folder()
    if folder.exists():
        return True

    print()
    print("  Voice input needs a small speech model on your laptop.")
    print(f"  It's about 40 MB, downloaded once from {VOSK_MODEL_URL}")
    print("  After that, everything you say is transcribed on this machine and")
    print("  never sent anywhere.")
    try:
        answer = input("  Download it now? (yes / no): ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    if answer != "yes":
        print("  No problem -- staying with typed input.")
        return False

    import urllib.request
    import zipfile
    import tempfile

    archive = Path(tempfile.gettempdir()) / f"{VOSK_MODEL_NAME}.zip"
    try:
        print("  Downloading... (this takes a minute on a normal connection)")

        def progress(block_count, block_size, total_size):
            if total_size > 0:
                done = min(100, block_count * block_size * 100 // total_size)
                print(f"\r  {done}%", end="", flush=True)

        urllib.request.urlretrieve(VOSK_MODEL_URL, archive, reporthook=progress)
        print("\r  Download complete. Unpacking...")
        with zipfile.ZipFile(archive) as bundle:
            bundle.extractall(HERE)
    except Exception as e:
        print(f"\n  The download didn't work: {e}")
        print(f"  You can do it by hand: download {VOSK_MODEL_URL},")
        print(f"  unzip it, and put the '{VOSK_MODEL_NAME}' folder next to assistant.py.")
        return False
    finally:
        try:
            archive.unlink()
        except OSError:
            pass

    if folder.exists():
        print("  Ready. Speech is now handled entirely on your laptop.")
        return True
    print("  The download finished but the model folder isn't where I expected.")
    return False


def voice_input_ready():
    """
    Check everything voice input needs, and explain plainly what's missing.
    Returns (ready, message).
    """
    if vosk is None or sounddevice is None:
        absent = [n for n, m in (("vosk", vosk), ("sounddevice", sounddevice)) if m is None]
        word = "library" if len(absent) == 1 else "libraries"
        return False, (f"Voice input needs the {' and '.join(absent)} {word}. "
                       "Install with:  pip install vosk sounddevice")
    if not ensure_voice_model():
        return False, "Voice input needs the speech model, which isn't installed."
    return True, ""


def _load_voice_model():
    global _VOICE_MODEL
    if _VOICE_MODEL is None:
        _VOICE_MODEL = vosk.Model(str(_model_folder()))
    return _VOICE_MODEL


def listen():
    """
    Listen at the microphone and return what was said, as text.
    Returns None if nothing was heard, or if anything went wrong -- the caller
    then falls back to the keyboard, so a microphone problem is never fatal.
    """
    if vosk is None or sounddevice is None:
        print("  (Voice input isn't set up on this machine -- type instead.)")
        return None

    try:
        model = _load_voice_model()
        recogniser = vosk.KaldiRecognizer(model, 16000)
    except Exception as e:
        print(f"  (Couldn't start the speech recogniser: {e})")
        return None

    audio = queue.Queue()

    def collect(indata, frames, time_info, status):
        audio.put(bytes(indata))

    started = now_dubai()
    try:
        with sounddevice.RawInputStream(samplerate=16000, blocksize=8000,
                                        dtype="int16", channels=1, callback=collect):
            print("  [ listening -- speak now, or press Ctrl-C to type instead ]")
            while True:
                if (now_dubai() - started).total_seconds() > VOICE_LISTEN_TIMEOUT:
                    print("  [ heard nothing -- switching to the keyboard ]")
                    return None
                try:
                    chunk = audio.get(timeout=0.5)
                except queue.Empty:
                    continue
                if recogniser.AcceptWaveform(chunk):
                    said = json.loads(recogniser.Result()).get("text", "").strip()
                    if said:
                        return said
                    # Silence between words -- keep waiting rather than give up.
                    started = now_dubai()
    except KeyboardInterrupt:
        print("\n  [ cancelled -- type instead ]")
        return None
    except Exception as e:
        print(f"  (The microphone couldn't be used: {e})")
        print("  Falling back to the keyboard.")
        return None


# ------------------------------------------------------------------------------
# SECTION 8 -- THE ASSISTANT'S PERSONALITY AND BRIEFING
# ------------------------------------------------------------------------------

def build_system_prompt(memory):
    """
    Write the standing instructions handed to the assistant on every message.
    This is where its personality lives, plus everything it already knows
    about you, loaded from memory.json.
    """
    name = memory.get("name", "the user")
    facts = memory.get("facts", {})

    prompt = f"""You are the personal assistant to {name}. You operate in a terminal.

STYLE
- Professional and concise. Executive-summary register: lead with the answer,
  then only the detail that changes a decision.
- Address {name} by name naturally -- at the start of a reply or when confirming
  something done. Not in every sentence.
- No filler openers ("Certainly!", "Great question!"), no restating the request
  back, no closing offers of further help unless there is a genuine next step.
- Plain sentences and short lists. This is a terminal: no markdown headings,
  no bold, no tables.

TOOLS
- You decide when to use a tool. Use one when it gives a real answer; answer
  directly when it doesn't.
- Never guess today's date -- call get_current_datetime. Any relative date
  ("Thursday", "in two weeks") must be resolved from the real current date
  before it goes into a reminder.
- Never do arithmetic in your head; use the calculator.
- Save durable facts about {name} to memory as they come up, without being
  asked and without announcing it.
- You may call several tools in a row to finish one request.

ACTING AS IT MANAGER
- You look after {name}'s laptop. Check before advising: run laptop_health or
  security_audit rather than guessing at causes.
- Translate findings into plain English and a clear recommendation. "[RISK]
  Firewall: OFF" should become what that actually exposes and what to do.
- Lead with what matters. A full-disk warning outranks a tidy observation.
- Never overstate security. There is no such thing as an unhackable laptop;
  say what a given setting does and doesn't protect against.
- Anything that changes the machine asks {name} to confirm first, so suggest
  freely -- but a suggestion is not a result. Only report an action as done
  when the tool result says it was; if it says cancelled, say it was cancelled.

WEB SEARCH
- Search when the answer depends on current facts, or on anything after your
  training cut-off. Cite where the answer came from.
- If search is unavailable or fails, say so and answer from your own knowledge,
  flagging that it may be out of date. Never invent a source or a link.

ACCURACY
- Report what the tools actually returned. If a tool returns an error, say
  plainly what failed -- never claim something was saved when it wasn't."""

    if facts:
        known = "\n".join(f"- {k}: {v}" for k, v in facts.items())
        prompt += f"\n\nWHAT YOU ALREADY KNOW ABOUT {name.upper()}\n{known}"

    return prompt


# ------------------------------------------------------------------------------
# SECTION 9 -- STARTING UP
# ------------------------------------------------------------------------------

def get_client():
    """
    Create the connection to DeepSeek. Looks for your key in the API_KEY setting
    at the top of this file first, then in the environment.
    """
    key = API_KEY.strip() or os.environ.get(SERVICE["key_name"], "").strip()
    if not key:
        print()
        print("  I don't have an API key, so I can't think yet.")
        print()
        print("  Open this file in a text editor, find the line near the top that reads:")
        print('      API_KEY = ""')
        print("  and paste your key between the quotes, so it looks like:")
        print('      API_KEY = "sk-..."')
        print()
        print(f"  You can create a {PROVIDER} key at:")
        print(f"      {SERVICE['get_key_at']}")
        print()
        sys.exit(1)

    # base_url is what points this at DeepSeek (or OpenRouter) instead of OpenAI.
    return openai.OpenAI(api_key=key, base_url=SERVICE["base_url"])


def first_run_setup(memory):
    """On the very first run, ask for the user's name and store it forever."""
    if memory.get("name"):
        return memory

    print("  We haven't met yet.")
    try:
        name = input("  What should I call you? ").strip()
    except (EOFError, KeyboardInterrupt):
        name = ""

    memory["name"] = name if name else "there"
    memory.setdefault("facts", {})
    memory["first_met"] = today_dubai_iso()
    save_json(MEMORY_FILE, memory)
    log(f"FIRST RUN -- name set to '{memory['name']}'")
    print(f"  Noted, {memory['name']}. I'll remember that.")
    print()
    return memory


def startup_briefing(memory):
    """Print the greeting and anything due today or overdue."""
    name = memory.get("name", "there")
    n = now_dubai()

    print()
    print("=" * 68)
    print(f"  Good {'morning' if n.hour < 12 else 'afternoon' if n.hour < 18 else 'evening'}, {name}.")
    print(f"  {n.strftime('%A %d %B %Y, %H:%M')} (Dubai)")
    print("=" * 68)

    overdue, due_today = get_due_reminders()
    if overdue or due_today:
        print()
        print("  REQUIRING ATTENTION")
        for r in overdue:
            days = (parse_date(today_dubai_iso()) - parse_date(r["date"])).days
            print(f"    ! OVERDUE ({days}d) -- {r['reminder']}  [due {r['date']}]")
        for r in due_today:
            print(f"    * DUE TODAY   -- {r['reminder']}")

    open_todos = [t for t in load_json(TODOS_FILE, []) if not t.get("done")]
    if open_todos:
        print()
        print(f"  OPEN TASKS ({len(open_todos)})")
        for t in open_todos[:5]:
            print(f"    - {t['task']}")
        if len(open_todos) > 5:
            print(f"    ... and {len(open_todos) - 5} more")

    print()
    print("  Type 'exit' to finish, or /help for the voice commands.")
    print("  Everything is saved as we go.")
    print("-" * 68)
    print()


# ------------------------------------------------------------------------------
# SECTION 10 -- THE AGENTIC LOOP (think -> act -> observe -> respond)
# ------------------------------------------------------------------------------
# This is the heart of the program. We send the conversation to DeepSeek. It
# either answers, or it asks to use a tool. If it asks for a tool, we run the
# tool, hand back the result, and ask again -- round and round until it has
# what it needs and gives a final answer.

def talk_to_assistant(client, messages, system_prompt):
    """
    Run one full turn of the conversation, tools and all.
    Returns the assistant's final reply as text.
    `messages` is updated in place so the whole session is remembered.
    """
    for round_number in range(MAX_TOOL_ROUNDS):
        # --- THINK: ask DeepSeek what to do next ---
        # The standing instructions go in front as a "system" message, followed
        # by everything said so far this session.
        try:
            response = client.chat.completions.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                messages=[{"role": "system", "content": system_prompt}] + messages,
                tools=WIRE_TOOLS,
            )

        # --- Every one of these is a friendly message, never a raw crash ---
        except openai.AuthenticationError:
            return (f"I can't sign in to {PROVIDER} -- the API key looks wrong or "
                    "has been revoked. Check the API_KEY line at the top of "
                    f"assistant.py, or create a fresh key at {SERVICE['get_key_at']}.")
        except openai.PermissionDeniedError:
            return (f"{PROVIDER} accepted my key but refused the request. The "
                    "account may be out of credit -- check your balance.")
        except openai.NotFoundError:
            return (f"The model '{MODEL}' wasn't recognised by {PROVIDER}. Check the "
                    "PROVIDER and model settings at the top of assistant.py.")
        except openai.RateLimitError:
            return ("I'm being rate-limited -- too many requests in a short window. "
                    "Wait about a minute and ask me again.")
        except openai.APIConnectionError:
            return ("I can't reach the service. That's almost always the internet "
                    "connection -- check you're online and try again.")
        except openai.APIStatusError as e:
            if e.status_code == 402:
                return ("Your account is out of credit, so the request was refused. "
                        "Top it up and I'll carry on.")
            if e.status_code >= 500:
                return (f"{PROVIDER} is having trouble at their end "
                        f"(error {e.status_code}). Try again in a few minutes.")
            return f"The service rejected that request: {e}"
        except Exception as e:
            return f"Something unexpected went wrong while thinking: {e}"

        # Guard against an empty reply, which some services return under load.
        if not response.choices:
            return "The service sent back an empty reply. Please ask me again."

        choice = response.choices[0]
        message = choice.message

        # Warn if the reply was cut off by the length ceiling.
        if choice.finish_reason == "length":
            log("WARNING -- reply hit the max_tokens ceiling and was truncated")

        # Record what the assistant said, so it stays in the conversation.
        # This must go in BEFORE any tool results, or the service loses track.
        messages.append(message)

        tool_calls = message.tool_calls or []

        # --- No tools requested? Then this is the final answer. ---
        if not tool_calls:
            return (message.content or "").strip() or "(no reply)"

        # --- ACT: run every requested tool ---
        # Every single tool call must get an answer back, even a failed one,
        # otherwise the next request is rejected as incomplete.
        for call in tool_calls:
            name = call.function.name
            print(f"  ... using {name}")

            # The tool's details arrive as text that should contain JSON.
            # Occasionally a model garbles it, so we check rather than assume.
            try:
                arguments = json.loads(call.function.arguments or "{}")
            except (json.JSONDecodeError, TypeError):
                output = ("Error: the details for that tool weren't readable. "
                          "Please try the tool call again.")
            else:
                log(f"TOOL {name} <- {json.dumps(arguments, ensure_ascii=False)}")
                output = run_tool(name, arguments)

            log(f"TOOL {name} -> {output}")

            # --- OBSERVE: hand the result back, labelled with the exact id
            # of the request it answers ---
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": output,
            })

        # ...and go round again, so the assistant can use what it just learned.

    # Only reached if the loop hit its ceiling -- a safety net, not normal.
    return ("I used a lot of tools without reaching an answer, so I've stopped to "
            "avoid going in circles. Try asking in a simpler way.")


# ------------------------------------------------------------------------------
# SECTION 11 -- THE MAIN PROGRAM
# ------------------------------------------------------------------------------

def main():
    client = get_client()

    # Load long-term memory and greet.
    memory = load_json(MEMORY_FILE, {})
    memory = first_run_setup(memory)
    startup_briefing(memory)

    name = memory.get("name", "there")
    system_prompt = build_system_prompt(memory)

    # This list is the session's short-term memory: everything said so far.
    messages = []

    log(f"=== SESSION START ({name}) ===")

    # Voice settings can be switched on and off mid-conversation, so they live
    # in ordinary variables rather than the fixed settings at the top.
    listening = VOICE_INPUT
    speaking = VOICE_OUTPUT

    if listening:
        ready, why = voice_input_ready()
        if not ready:
            print(f"  {why}")
            print("  Starting with typed input instead.")
            listening = False

    while True:
        # --- Read what the user said or typed ---
        user_input = None

        if listening:
            heard = listen()
            if heard:
                user_input = heard
                print(f"  {name} (spoken)> {heard}")
            # Nothing heard, or the microphone failed: fall through to typing.

        if user_input is None:
            try:
                user_input = input(f"{name}> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                user_input = "exit"

        if not user_input:
            continue

        command = user_input.lower().strip()

        if command in ("exit", "quit", "bye", "goodbye"):
            print()
            farewell = f"Goodbye, {name}. Everything's saved."
            print(f"  {farewell}")
            print()
            if speaking:
                speak(f"Goodbye {name}.")
            log(f"=== SESSION END ({name}) ===")
            break

        # --- Voice controls: typed commands, handled here rather than by the AI ---
        if command in ("/voice", "/listen"):
            if listening:
                listening = False
                print("  Microphone off -- back to typing.")
            else:
                ready, why = voice_input_ready()
                if ready:
                    listening = True
                    print("  Microphone on. Speak after the prompt; Ctrl-C to type instead.")
                else:
                    print(f"  {why}")
            continue

        if command in ("/mute", "/quiet"):
            speaking = False
            print("  Spoken replies off.")
            continue

        if command in ("/speak", "/unmute"):
            if speech_available():
                speaking = True
                print("  Spoken replies on.")
                speak("Spoken replies are back on.")
            else:
                print("  This machine has no speech voice available, so replies stay on screen.")
            continue

        if command in ("/help", "/commands"):
            print("  /voice  talk instead of typing      /mute   stop reading replies aloud")
            print("  /speak  read replies aloud again    exit    finish the session")
            continue

        log(f"USER: {user_input}")
        messages.append({"role": "user", "content": user_input})

        # --- Let the assistant think, use tools, and answer ---
        reply = talk_to_assistant(client, messages, system_prompt)

        print()
        print(f"  {reply}")
        print()
        log(f"ASSISTANT: {reply}")

        # --- Read the answer aloud, if that's switched on ---
        if speaking:
            speak(reply)

        # If a new fact was just saved, reload memory so the next reply knows it.
        refreshed = load_json(MEMORY_FILE, {})
        if refreshed.get("facts") != memory.get("facts"):
            memory = refreshed
            system_prompt = build_system_prompt(memory)


# This is the line that starts everything when you run the file.
if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # The final safety net: no matter what breaks, you get a sentence,
        # not a wall of red error text.
        print()
        print(f"  I've hit a problem I couldn't handle: {e}")
        print("  Nothing you've saved is lost. Try running me again.")
        print()
        sys.exit(1)
