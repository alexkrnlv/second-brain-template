#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BRAIN_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
VENV="$SCRIPT_DIR/venv"
PYTHON="$VENV/bin/python"
PLIST_NAME="com.secondbrain.telegram-bot"
PLIST_PATH="$HOME/Library/LaunchAgents/$PLIST_NAME.plist"
LOG_PATH="$SCRIPT_DIR/bot.log"

echo "=== Second Brain Telegram Bot Setup ==="
echo ""

# --- Step 1: venv ---
if [ ! -d "$VENV" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV"
fi

# --- Step 2: deps ---
echo "Installing dependencies..."
"$VENV/bin/pip" install -q -r "$SCRIPT_DIR/requirements.txt"

# --- Step 3: quick test ---
echo "Verifying bot can import..."
"$PYTHON" -c "from telegram import Bot; print('  telegram library OK')"

# --- Step 4: LaunchAgent ---
echo "Installing LaunchAgent..."

# Stop existing if running
launchctl unload "$PLIST_PATH" 2>/dev/null || true

cat > "$PLIST_PATH" << PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>$PLIST_NAME</string>

    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/caffeinate</string>
        <string>-s</string>
        <string>$PYTHON</string>
        <string>$SCRIPT_DIR/bot.py</string>
    </array>

    <key>WorkingDirectory</key>
    <string>$BRAIN_DIR</string>

    <key>RunAtLoad</key>
    <true/>

    <key>KeepAlive</key>
    <true/>

    <key>StandardOutPath</key>
    <string>$LOG_PATH</string>

    <key>StandardErrorPath</key>
    <string>$LOG_PATH</string>

    <key>EnvironmentVariables</key>
    <dict>
        <key>PATH</key>
        <string>/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string>
        <key>HOME</key>
        <string>$HOME</string>
    </dict>
</dict>
</plist>
PLIST

# --- Step 5: Start ---
launchctl load "$PLIST_PATH"

echo ""
echo "Done! Bot is running."
echo ""
echo "  View logs:   tail -f $LOG_PATH"
echo "  Stop:        launchctl unload $PLIST_PATH"
echo "  Restart:     launchctl unload $PLIST_PATH && launchctl load $PLIST_PATH"
echo ""
echo "IMPORTANT: Send /start to the bot in Telegram, note your user ID,"
echo "then add it to .env as ALLOWED_USER_IDS=<your_id> and restart."
