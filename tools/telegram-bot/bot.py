#!/usr/bin/env python3
"""Second Brain Telegram Bot — remote access to Claude Code skills from your phone.

Bridges Telegram messages to Claude Code CLI running in the second-brain directory.
Supports: text, voice (Whisper STT + ElevenLabs TTS), photos/docs → INBOX/, all skills.

Setup: see setup.sh or ONBOARD.md for instructions.
"""

import os
import re
import sys
import asyncio
import json
import logging
import time
import tempfile
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from telegram import Update, BotCommand
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
load_dotenv(Path(__file__).parent / ".env")

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
SECOND_BRAIN_DIR = Path(
    os.environ.get("SECOND_BRAIN_DIR", str(Path(__file__).resolve().parent.parent.parent))
)
CLAUDE_PATH = os.environ.get("CLAUDE_PATH", "claude")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY", "")
ELEVENLABS_VOICE_ID = os.environ.get("ELEVENLABS_VOICE_ID", "nPczCjzI2devNBz1zQrb")
ELEVENLABS_MODEL = os.environ.get("ELEVENLABS_MODEL", "eleven_v3")
ALLOWED_USER_IDS: list[int] = [
    int(x)
    for x in os.environ.get("ALLOWED_USER_IDS", "").split(",")
    if x.strip()
]

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("sb-bot")

# ---------------------------------------------------------------------------
# OpenAI client (for Whisper STT only)
# ---------------------------------------------------------------------------
_openai_client = None


def get_openai():
    global _openai_client
    if _openai_client is None and OPENAI_API_KEY:
        import openai
        _openai_client = openai.AsyncOpenAI(api_key=OPENAI_API_KEY)
    return _openai_client


# ---------------------------------------------------------------------------
# Skill registry: command -> (skill_file, status_msg, timeout_sec)
# ---------------------------------------------------------------------------
SKILLS: dict[str, tuple[str, str, int]] = {
    "inbox":       ("process-inbox",       "Processing inbox",                       600),
    "startday":    ("start-day",           "Morning briefing — this takes a while",  900),
    "endday":      ("end-day",             "Running end-of-day",                     600),
    "daily":       ("daily-post",          "Generating daily post options",           300),
    "update":      ("send-update",         "Preparing update",                       300),
    "checkin":     ("check-in",            "Running check-in",                       300),
    "planweek":    ("plan-week",           "Planning the week",                      600),
    "organize":    ("organize-brain",      "Organizing brain",                       600),
    "followup":    ("follow-up",           "Checking follow-ups",                    300),
    "weekly":      ("weekly-report",       "Generating weekly report",               600),
    "finish":      ("finish-session",      "Finishing session",                      300),
    "prepmeet":    ("prep-meeting",        "Preparing meeting brief",                300),
    "findtime":    ("find-time",           "Finding available time",                 300),
    "draftreply":  ("draft-reply",         "Drafting reply",                         300),
    "actions":     ("review-actions",      "Reviewing action queue",                 300),
}

# ---------------------------------------------------------------------------
# Tool name mapping for progress display
# ---------------------------------------------------------------------------
TOOL_FRIENDLY: dict[str, str] = {
    "Read": "Reading files",
    "Write": "Writing files",
    "Edit": "Editing files",
    "Bash": "Running command",
    "Glob": "Searching files",
    "Grep": "Searching content",
    "WebFetch": "Fetching web page",
    "WebSearch": "Searching web",
    "ToolSearch": "Loading tools",
    "Task": "Running sub-task",
    "TodoWrite": "Updating todos",
}

MCP_KEYWORDS: list[tuple[str, str]] = [
    ("todoist", "Todoist"),
    ("telegram", "Telegram"),
    ("icloud", "iCloud Calendar"),
    ("caldav", "Calendar"),
    ("imap", "Email"),
    ("brave", "Brave Search"),
    ("chrome", "Chrome DevTools"),
    ("fireflies", "Fireflies"),
]


def friendly_tool(name: str) -> str:
    if not name:
        return ""
    if name in TOOL_FRIENDLY:
        return TOOL_FRIENDLY[name]
    lower = name.lower()
    for keyword, label in MCP_KEYWORDS:
        if keyword in lower:
            return label
    if "__" in name:
        return name.split("__")[-1].replace("_", " ").title()
    return ""


# ---------------------------------------------------------------------------
# Markdown -> clean Telegram text
# ---------------------------------------------------------------------------

def strip_md(text: str) -> str:
    text = re.sub(r"```\w*\n?", "", text)
    text = re.sub(
        r"^#{1,6}\s+(.+)$",
        lambda m: m.group(1).upper(),
        text,
        flags=re.MULTILINE,
    )
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"__(.+?)__", r"\1", text)
    text = re.sub(r"(?<!\w)\*(.+?)\*(?!\w)", r"\1", text)
    text = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", text)
    text = re.sub(r"^[-*]\s+", "• ", text, flags=re.MULTILINE)
    text = re.sub(r"^\[x\]\s*", "☑ ", text, flags=re.MULTILINE | re.IGNORECASE)
    text = re.sub(r"^\[ \]\s*", "☐ ", text, flags=re.MULTILINE)
    text = re.sub(r"^-{3,}$", "—" * 20, text, flags=re.MULTILINE)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# ---------------------------------------------------------------------------
# Voice helpers: STT (Whisper) + TTS (ElevenLabs)
# ---------------------------------------------------------------------------

async def transcribe(ogg_path: Path) -> tuple[str, str]:
    """Transcribe voice message using OpenAI Whisper API.
    Returns (text, language) where language is e.g. 'english', 'russian'.
    """
    client = get_openai()
    if not client:
        raise RuntimeError("OPENAI_API_KEY not configured")

    with open(ogg_path, "rb") as f:
        result = await client.audio.transcriptions.create(
            model="whisper-1",
            file=f,
            response_format="verbose_json",
        )
    return result.text, getattr(result, "language", "")


async def text_to_voice(text: str) -> Path:
    """Convert text to OGG/Opus voice using ElevenLabs API."""
    if not ELEVENLABS_API_KEY:
        raise RuntimeError("ELEVENLABS_API_KEY not configured")

    import httpx

    tts_input = text[:5000]

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            url,
            json={
                "text": tts_input,
                "model_id": ELEVENLABS_MODEL,
                "voice_settings": {
                    "stability": 0.65,
                    "similarity_boost": 0.80,
                    "style": 0.3,
                },
            },
            headers={
                "xi-api-key": ELEVENLABS_API_KEY,
                "Content-Type": "application/json",
            },
            params={"output_format": "opus_48000_128"},
            timeout=60,
        )
        resp.raise_for_status()

    ogg_path = Path(tempfile.mktemp(suffix=".ogg"))
    ogg_path.write_bytes(resp.content)
    return ogg_path


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------
chat_locks: dict[int, asyncio.Lock] = {}
running_procs: dict[int, asyncio.subprocess.Process] = {}
active_sessions: dict[int, str] = {}


def authorized(user_id: int) -> bool:
    if not ALLOWED_USER_IDS:
        return True
    return user_id in ALLOWED_USER_IDS


def get_lock(chat_id: int) -> asyncio.Lock:
    if chat_id not in chat_locks:
        chat_locks[chat_id] = asyncio.Lock()
    return chat_locks[chat_id]


# ---------------------------------------------------------------------------
# Claude runner with streaming progress + session support
# ---------------------------------------------------------------------------

async def run_claude(
    prompt: str,
    status_msg,
    timeout: int = 300,
    session_id: str | None = None,
) -> tuple[str, str]:
    """Run claude -p with stream-json. Returns (result_text, session_id)."""
    args = [
        CLAUDE_PATH, "-p",
        "--output-format", "stream-json",
        "--verbose",
        "--permission-mode", "bypassPermissions",
    ]
    if session_id:
        args.extend(["--continue", session_id])

    proc = await asyncio.create_subprocess_exec(
        *args,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(SECOND_BRAIN_DIR),
        limit=10 * 1024 * 1024,  # 10MB — default 64KB too small for large JSON events
    )
    running_procs[id(proc)] = proc

    stderr_chunks: list[bytes] = []

    async def _drain():
        async for line in proc.stderr:
            stderr_chunks.append(line)

    stderr_task = asyncio.create_task(_drain())

    proc.stdin.write(prompt.encode())
    await proc.stdin.drain()
    proc.stdin.close()

    result_text = ""
    captured_session_id = ""
    steps: list[str] = []
    last_edit = 0.0

    try:
        async with asyncio.timeout(timeout):
            async for raw_line in proc.stdout:
                line = raw_line.decode().strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                except json.JSONDecodeError:
                    continue

                etype = ev.get("type", "")

                if etype == "system":
                    captured_session_id = ev.get("session_id", "")

                elif etype == "assistant":
                    msg = ev.get("message", {})
                    if not captured_session_id:
                        captured_session_id = ev.get("session_id", "")
                    for block in msg.get("content", []):
                        if block.get("type") == "tool_use":
                            label = friendly_tool(block.get("name", ""))
                            if label and label not in steps:
                                steps.append(label)

                    now = time.time()
                    if steps and now - last_edit > 2.5:
                        visible = steps[-8:]
                        progress = "\n".join(f"  → {s}" for s in visible)
                        try:
                            await status_msg.edit_text(
                                f"Working...\n\n{progress}"
                            )
                            last_edit = now
                        except Exception:
                            pass

                elif etype == "result":
                    result_text = ev.get("result", "")
                    if not captured_session_id:
                        captured_session_id = ev.get("session_id", "")

    except asyncio.TimeoutError:
        proc.kill()
        running_procs.pop(id(proc), None)
        await stderr_task
        return f"Timed out after {timeout}s.", captured_session_id
    except asyncio.CancelledError:
        proc.kill()
        running_procs.pop(id(proc), None)
        await stderr_task
        return "Cancelled.", captured_session_id

    running_procs.pop(id(proc), None)
    await proc.wait()
    await stderr_task

    if not result_text:
        err = b"".join(stderr_chunks).decode().strip()
        if err:
            return f"Error:\n{err}", captured_session_id

    return (result_text or "(no output)"), captured_session_id


# ---------------------------------------------------------------------------
# Send helpers
# ---------------------------------------------------------------------------

async def send_result(update: Update, status_msg, text: str):
    """Delete the progress message and send the clean result as text."""
    clean = strip_md(text)

    try:
        await status_msg.delete()
    except Exception:
        pass

    limit = 4096
    if len(clean) <= limit:
        await update.message.reply_text(clean)
        return

    chunks: list[str] = []
    buf = ""
    for line in clean.split("\n"):
        if len(buf) + len(line) + 1 > limit:
            chunks.append(buf)
            buf = line[:limit]
        else:
            buf += ("\n" if buf else "") + line
    if buf:
        chunks.append(buf)

    for i, chunk in enumerate(chunks):
        await update.message.reply_text(chunk)
        if i < len(chunks) - 1:
            await asyncio.sleep(0.3)


async def send_voice_result(update: Update, status_msg, text: str):
    """Delete the progress message and send result as voice only."""
    clean = strip_md(text)

    try:
        voice_path = await text_to_voice(clean)
        try:
            await status_msg.delete()
        except Exception:
            pass
        with open(voice_path, "rb") as vf:
            await update.message.reply_voice(voice=vf)
        voice_path.unlink(missing_ok=True)
    except Exception as e:
        log.error("TTS failed, falling back to text: %s", e)
        await send_result(update, status_msg, text)


# ---------------------------------------------------------------------------
# Process text through Claude (shared by text + voice handlers)
# ---------------------------------------------------------------------------

LANG_MIRROR = "Always respond in the same language as the user's message."


async def process_through_claude(
    update: Update,
    text: str,
    status_msg,
) -> str:
    """Send text to Claude, handle session, return result."""
    chat_id = update.effective_chat.id
    session_id = active_sessions.get(chat_id)

    if session_id:
        prompt = text
        log.info("Continuing session %s", session_id[:8])
    else:
        prompt = (
            f"You are the Second Brain assistant. "
            f"You are running in the second-brain repo at {SECOND_BRAIN_DIR}. "
            f"Read any files you need to answer. Be concise. "
            f"{LANG_MIRROR}\n\n"
            f"User says: {text}"
        )
        log.info("New session (free text)")

    result, new_session_id = await run_claude(
        prompt, status_msg, timeout=300, session_id=session_id
    )

    if new_session_id:
        active_sessions[chat_id] = new_session_id
        if not session_id:
            log.info("Session started: %s", new_session_id[:8])

    return result


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------

async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not authorized(user.id):
        await update.message.reply_text("Not authorized.")
        log.warning("Unauthorized: %s (ID %d)", user.full_name, user.id)
        return

    log.info("Start from %s (ID %d)", user.full_name, user.id)
    skills_list = "\n".join(
        f"  /{cmd} — {name}" for cmd, (name, _, _) in sorted(SKILLS.items())
    )
    voice_ok = OPENAI_API_KEY and ELEVENLABS_API_KEY
    await update.message.reply_text(
        f"Second Brain Bot\n\n"
        f"Your Telegram ID: {user.id}\n\n"
        f"Skills:\n{skills_list}\n\n"
        f"Session:\n"
        f"  /new — start fresh session\n"
        f"  /status — bot status + session info\n"
        f"  /cancel — cancel running task\n\n"
        f"Text messages continue the current session.\n"
        f"Skill commands start a new session.\n\n"
        f"Voice: {'on' if voice_ok else 'off'} (Whisper STT + ElevenLabs TTS)\n"
        f"Files: send photos/docs to save to INBOX/"
    )


async def cmd_new(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not authorized(update.effective_user.id):
        return
    chat_id = update.effective_chat.id
    old = active_sessions.pop(chat_id, None)
    if old:
        await update.message.reply_text("Session cleared. Next message starts fresh.")
    else:
        await update.message.reply_text("No active session. Already fresh.")


async def cmd_status(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not authorized(update.effective_user.id):
        return
    chat_id = update.effective_chat.id
    lock = get_lock(chat_id)
    busy = lock.locked()
    sid = active_sessions.get(chat_id)

    voice_ok = OPENAI_API_KEY and ELEVENLABS_API_KEY
    lines = [f"Task: {'running' if busy else 'idle'}"]
    if sid:
        lines.append(f"Session: {sid[:8]}...")
        lines.append("(text/voice continue this session)")
    else:
        lines.append("Session: none (next message starts new)")
    lines.append(f"Voice: {'on' if voice_ok else 'off'}")
    lines.append(f"TTS: ElevenLabs {ELEVENLABS_MODEL}")
    lines.append(f"Brain: {SECOND_BRAIN_DIR}")

    await update.message.reply_text("\n".join(lines))


async def cmd_cancel(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not authorized(update.effective_user.id):
        return
    killed = 0
    for pid, proc in list(running_procs.items()):
        try:
            proc.kill()
            killed += 1
        except ProcessLookupError:
            pass
    running_procs.clear()
    await update.message.reply_text(
        f"Killed {killed} process(es)." if killed else "Nothing running."
    )


async def handle_skill(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Skill commands always start a NEW session."""
    if not authorized(update.effective_user.id):
        await update.message.reply_text("Not authorized.")
        return

    parts = update.message.text.split(maxsplit=1)
    command = parts[0].lstrip("/").split("@")[0]
    extra = parts[1] if len(parts) > 1 else ""

    if command not in SKILLS:
        await update.message.reply_text(f"Unknown: /{command}")
        return

    skill_file, label, timeout = SKILLS[command]
    skill_path = SECOND_BRAIN_DIR / ".claude" / "commands" / f"{skill_file}.md"

    if not skill_path.exists():
        await update.message.reply_text(f"Skill file missing: {skill_path.name}")
        return

    lock = get_lock(update.effective_chat.id)
    if lock.locked():
        await update.message.reply_text("A task is already running. /cancel to stop it.")
        return

    chat_id = update.effective_chat.id

    async with lock:
        status_msg = await update.message.reply_text(f"{label}...")
        log.info("Skill /%s — new session (timeout %ds)", command, timeout)

        prompt = skill_path.read_text()
        if extra:
            prompt += f"\n\n## Additional Context\n{extra}"

        result, session_id = await run_claude(prompt, status_msg, timeout=timeout)

        if session_id:
            active_sessions[chat_id] = session_id
            log.info("Session started: %s", session_id[:8])

        await send_result(update, status_msg, result)
        log.info("Skill /%s done (%d chars)", command, len(result))


async def handle_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Free text continues the active session, or starts a new one.
    Text in -> text out. Language is mirrored automatically.
    """
    if not authorized(update.effective_user.id):
        return
    text = update.message.text
    if not text:
        return

    lock = get_lock(update.effective_chat.id)
    if lock.locked():
        await update.message.reply_text("A task is running. /cancel to stop it, or wait.")
        return

    session_id = active_sessions.get(update.effective_chat.id)

    async with lock:
        status_msg = await update.message.reply_text(
            "Continuing..." if session_id else "Thinking..."
        )
        result = await process_through_claude(update, text, status_msg)
        await send_result(update, status_msg, result)


# ---------------------------------------------------------------------------
# File handlers: photos, documents -> INBOX/
# ---------------------------------------------------------------------------

async def handle_photo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Save photos to INBOX/ for later processing."""
    if not authorized(update.effective_user.id):
        return

    photo = update.message.photo[-1]  # highest resolution
    file = await photo.get_file()

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"{ts}-photo.jpg"
    inbox_path = SECOND_BRAIN_DIR / "INBOX" / filename

    await file.download_to_drive(str(inbox_path))

    if update.message.caption:
        ctx_path = inbox_path.with_suffix(".context.txt")
        ctx_path.write_text(update.message.caption)
        log.info("Photo saved: %s (with caption)", filename)
    else:
        log.info("Photo saved: %s", filename)

    await update.message.reply_text(
        f"Saved to INBOX/{filename}\n"
        f"Run /inbox to process."
    )


async def handle_document(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Save documents to INBOX/ for later processing."""
    if not authorized(update.effective_user.id):
        return

    doc = update.message.document
    file = await doc.get_file()

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    original = doc.file_name or "file"
    filename = f"{ts}-{original}"
    inbox_path = SECOND_BRAIN_DIR / "INBOX" / filename

    await file.download_to_drive(str(inbox_path))

    if update.message.caption:
        ctx_path = inbox_path.parent / f"{inbox_path.stem}.context.txt"
        ctx_path.write_text(update.message.caption)

    log.info("Document saved: %s (%s)", filename, doc.mime_type)

    await update.message.reply_text(
        f"Saved to INBOX/{filename}\n"
        f"Run /inbox to process."
    )


# ---------------------------------------------------------------------------
# Voice handler: transcribe -> Claude -> voice response (no text shown)
# ---------------------------------------------------------------------------

async def handle_voice(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Voice in -> voice out. No transcripts shown. Language mirrored."""
    if not authorized(update.effective_user.id):
        return

    if not OPENAI_API_KEY or not ELEVENLABS_API_KEY:
        await update.message.reply_text(
            "Voice not configured. Need OPENAI_API_KEY + ELEVENLABS_API_KEY in .env."
        )
        return

    lock = get_lock(update.effective_chat.id)
    if lock.locked():
        await update.message.reply_text("A task is running. /cancel or wait.")
        return

    async with lock:
        status_msg = await update.message.reply_text("...")
        voice_file = await update.message.voice.get_file()
        ogg_path = Path(tempfile.mktemp(suffix=".ogg"))
        await voice_file.download_to_drive(str(ogg_path))

        try:
            text, language = await transcribe(ogg_path)
        except Exception as e:
            log.error("Transcription failed: %s", e)
            await status_msg.edit_text(f"Transcription failed: {e}")
            ogg_path.unlink(missing_ok=True)
            return
        finally:
            ogg_path.unlink(missing_ok=True)

        log.info("Voice transcribed (%s): %s", language, text[:80])

        try:
            await status_msg.edit_text("Working...")
        except Exception:
            pass

        result = await process_through_claude(update, text, status_msg)
        await send_voice_result(update, status_msg, result)


# ---------------------------------------------------------------------------
# Bot setup
# ---------------------------------------------------------------------------

async def post_init(app):
    commands = [BotCommand(c, n) for c, (n, _, _) in sorted(SKILLS.items())]
    commands += [
        BotCommand("new", "Start fresh session"),
        BotCommand("status", "Bot status + session info"),
        BotCommand("cancel", "Cancel running task"),
    ]
    await app.bot.set_my_commands(commands)


def main():
    if not BOT_TOKEN:
        print("TELEGRAM_BOT_TOKEN not set — check .env")
        sys.exit(1)

    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()

    # Commands
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("new", cmd_new))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("cancel", cmd_cancel))

    for cmd in SKILLS:
        app.add_handler(CommandHandler(cmd, handle_skill))

    # Content handlers
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))

    log.info("Bot starting... (polling)")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
