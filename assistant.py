# ==============================================================================
#  PERSONAL AI ASSISTANT  --  a command-line assistant powered by DeepSeek
# ==============================================================================
#
#  WHAT THIS IS
#  ------------
#  A single-file personal assistant you talk to in your terminal. It remembers
#  you between sessions, keeps your to-do list, notes and reminders, tells you
#  the time in Dubai, and does quick maths. It decides on its own when to use
#  those tools -- you just talk to it normally.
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
#  STEP 2.  Install the one library this program needs.
#           In the same terminal, type:
#               pip3 install openai       (Mac / Linux)
#               pip install openai        (Windows)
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
    print("  Type 'exit' to finish. Everything is saved as we go.")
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

    while True:
        # --- Read what the user typed ---
        try:
            user_input = input(f"{name}> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            user_input = "exit"

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit", "bye", "goodbye"):
            print()
            print(f"  Goodbye, {name}. Everything's saved.")
            print()
            log(f"=== SESSION END ({name}) ===")
            break

        log(f"USER: {user_input}")
        messages.append({"role": "user", "content": user_input})

        # --- Let the assistant think, use tools, and answer ---
        reply = talk_to_assistant(client, messages, system_prompt)

        print()
        print(f"  {reply}")
        print()
        log(f"ASSISTANT: {reply}")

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
