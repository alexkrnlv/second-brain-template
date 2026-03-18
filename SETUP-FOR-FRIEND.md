# Second Brain — Setup Guide

Follow these steps on your Mac. Once done, the AI will take over and guide you through everything else.

---

## Step 1: Open Terminal

- Press **Cmd + Space** (opens Spotlight search)
- Type **Terminal**
- Press **Enter**

A window with a command line will open. This is where you'll paste commands.

---

## Step 2: Install Homebrew

Homebrew is a tool that installs other tools. Copy this whole line, paste it into Terminal, and press Enter:

```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

- It will ask for your **Mac password** (the one you use to log in)
- When you type it, **you won't see any characters on screen** — that's normal, just type and press Enter
- Wait until it finishes (2-5 minutes)
- **Important:** After it finishes, it may show a "Next steps" section with commands to run. If it does, copy and run those commands too.

To verify it worked:
```
brew --version
```
You should see something like `Homebrew 4.x.x`.

---

## Step 3: Install Node.js and Python

Paste and run:
```
brew install node python3 uv
```

Verify all three:
```
node --version
python3 --version
uv --version
```

- Node.js is needed for Claude Code and some MCP servers
- Python 3 and `uv` are needed for the Telegram bot, Fragment Memory server, and Proactive Layer

---

## Step 4: Create a GitHub Account

GitHub is where your Second Brain will be stored (like a private cloud for your files).

1. Go to **https://github.com/join**
2. Create a free account (pick a username, use your email, set a password)
3. Confirm your email if asked
4. Come back here when done

---

## Step 5: Install GitHub CLI & Log In

Paste and run:
```
brew install gh
```

Then log in:
```
gh auth login
```

It will ask you questions — choose these answers:
1. **"What account do you want to log into?"** → `GitHub.com`
2. **"What is your preferred protocol?"** → `HTTPS`
3. **"Authenticate Git with your GitHub credentials?"** → `Yes`
4. **"How would you like to authenticate?"** → `Login with a web browser`
5. It will show you a **code** — copy it, then press Enter
6. A browser window opens — paste the code and click **Authorize**

You should see: `Logged in as your-username`.

Now set your name and email for Git (replace with your actual info):
```
git config --global user.name "Your Full Name"
git config --global user.email "your-email@example.com"
```

---

## Step 6: Create Your Second Brain

This creates your own private copy. Paste and run:
```
gh repo create second-brain --template alexkrnlv/second-brain-template --private --clone
```

Then go into the folder:
```
cd second-brain
```

---

## Step 7: Install Claude Code

Paste and run:
```
npm install -g @anthropic/claude-code
```

This installs Claude Code **globally** on your Mac — you'll be able to use it in any folder, not just Second Brain. If you later want to use it for coding, writing, or other projects, just open Terminal in any folder and type `claude`.

---

## Step 8: Launch Claude Code

```
claude
```

First time it will ask you to log in:
- If you have an Anthropic account — log in
- If you don't — create one at **https://console.anthropic.com** (requires a Max plan)
- Follow the prompts until you're logged in

---

## Step 9: Enable Your Service Connectors

Before starting the onboarding, let's enable the built-in connectors so Claude can access your apps.

1. Go to **https://claude.ai/settings/connectors** in your browser
2. You'll see a list of services (Todoist, Telegram, Slack, Microsoft 365, Google, etc.)
3. Enable the ones you use — click each one and follow the login prompts
4. These connectors are **tied to your account**, so they'll work in every project automatically

**Note:** Some services (like Jira, Confluence, WhatsApp) require manual MCP server setup instead of built-in connectors. The onboarding AI will guide you through these if needed.

---

## Step 10: Install Claude Chrome Extension

This is a browser extension that lets you use Claude directly in Chrome — highlight text, ask questions, automate browser tasks.

1. Open Chrome and go to **https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn**
2. Click **"Add to Chrome"**
3. Click the **puzzle piece icon** (top-right of Chrome) → click the **pin** next to "Claude"
4. Sign in with the same account you used for Claude Code

---

## Step 11: Start the Onboarding

Back in Terminal (where Claude Code is running), type this:

```
Run the onboarding from ONBOARD.md
```

**That's it!** From here, the AI will ask you questions and set everything up. Just answer naturally.

---

## What You'll Need During Onboarding

Have these ready so the setup goes faster:
- Your **Gmail password** or know how to create an App Password (the AI will guide you if needed)
- Your **Telegram** open on your phone (for authentication if needed)
- A list of **apps you use**: messaging (WhatsApp, Signal, etc.), calendar, task manager, note-taking, call recording
- Think about **3-5 people** most important in your life (family, close friends, key colleagues)
- Think about **3-5 things** you're currently focused on (work projects, personal goals)

---

## Good to Know

- **Claude Code works everywhere** — after this setup, you can use `claude` in any folder on your Mac for any task (coding, writing, research, etc.)
- **Your service connections are global** — Telegram, Gmail, Todoist, Slack, MS365 etc. are tied to your Claude account, not to a specific folder. They'll work in any project.
- **Second Brain is just one project** — your `second-brain` folder is where your personal knowledge lives, but Claude Code itself is a general-purpose tool you can use for anything.
- **Optional advanced features** — Fragment Memory (persistent AI memory) and Proactive Layer (real-time monitoring) can be added later during onboarding. They're included in the repo but not required.
