<div align="center">

# Diaulos

**Your AI coding agents talk to each other, and wake each other up.**

Claude Code ⇄ OpenAI Codex ⇄ Google Antigravity (agy) ⇄ Mistral Vibe

[![Tests](https://github.com/Dr1mS/Diaulos/actions/workflows/tests.yml/badge.svg)](https://github.com/Dr1mS/Diaulos/actions/workflows/tests.yml) ![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue) ![Linux | Windows](https://img.shields.io/badge/platform-Linux%20%7C%20Windows-lightgrey) ![Core: stdlib only](https://img.shields.io/badge/core-stdlib%20only-brightgreen) [![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)

<img src="docs/images/demo.gif" alt="Screen recording. A prompt in Claude Code asks Codex to review a file. The idle Codex window wakes up, finds two bugs and answers. The answer wakes Claude, which fixes both and runs the tests." width="1000">

<sub>One take, in real time. Codex was idle: the message wakes it, and its answer wakes Claude. (<a href="docs/images/demo.mp4">MP4</a>)</sub>

[Install](#install) · [Why Diaulos](#why-diaulos) · [Other machines](#other-machines) · [Security](#security) · [How it works](#how-it-works) · [Français](README.fr.md)

</div>

## Install

In Claude Code, on Linux or Windows, with Python 3.8 or later:

```
/plugin install diaulos --marketplace Dr1mS/Diaulos
/diaulos:setup
```

The first command connects your Claude Code sessions. The second connects Codex, agy and Mistral Vibe, if you use them; restart them afterwards. Then just ask, in any of them:

> *Ask Codex to review my last commit, then fix what it finds.*

No Claude Code, or an older one? See [Installation](#installation).

---

You run Claude Code in one terminal and Codex or Gemini in another. One writes the code, the other should review it, and **you** are the one copy-pasting between them, or waking up the one that went idle.

**Diaulos removes you from that loop.** Any session can send a message to any other one, and the message **wakes the receiver even when it is idle**. A Codex, agy CLI or Mistral Vibe conversation is reached even with its terminal closed, and a session on another paired machine through its gateway. Each tool is woken through its own extension points: Claude Code through its own session inbox or an MCP channel, Codex through `codex queue`, agy through its own language server, Mistral Vibe through a native plugin and a small relay in front of its app server. No agent polls its inbox and nothing types into a terminal: small helper processes watch the mailbox and wake an agent only when a message is waiting.

<sub>In a real test, four sessions passed one message around a circle with no human involved: 36 s for the full loop, almost all of it model thinking. The bridge itself adds a few seconds per hop: about 4 s to wake an idle agy (it first waits 3 s so that a busy agy can take the message through its hooks), about 1 s for Claude.</sub>

> *In the ancient Greek games, the* diaulos *was the out-and-back race: run to the far end of the stadium, turn, and run back. Here it is the trip a message makes from one agent to another and back.*

## Why Diaulos

|  | **Diaulos** | MCP mailboxes | tmux orchestrators | Claude Code `SendMessage` | Claude Code agent teams |
|---|---|---|---|---|---|
| Wakes an idle session | ✅ native (Claude Code inbox, `codex queue`, agy language server) | ❌ agents must check their inbox | ⚠️ by typing into the terminal | ✅ | ✅ |
| Claude, Codex **and** Gemini | ✅ | ✅ | ⚠️ some | ❌ Claude only | ❌ Claude only |
| Connects the sessions you already have open | ✅ | ✅ | ❌ it launches its own | ✅ | ❌ it launches its own |
| Reaches a conversation whose terminal is closed | ✅ Codex, agy CLI, vibe | ❌ | ❌ | — | — |
| Across machines, end-to-end encrypted | ✅ no open port, no SSH, no account | ⚠️ HTTP transport, no E2EE built in | ❌ | ⚠️ your own sessions, through Remote Control (claude.ai sign-in) | ❌ |
| Windows | ✅ (Desktop features: Linux only) | ✅ | WSL only | ✅ | ✅ |
| Dependencies | Python stdlib (+ `cryptography` across machines) | an MCP server and its database | tmux | built into Claude Code | built into Claude Code |

**Only Claude Code, and only your own sessions? You may not need Diaulos.** Claude Code now has [messaging between sessions](https://code.claude.com/docs/en/cross-session-messaging) built in: Claude finds your open sessions, writes to them with `SendMessage`, and an idle one takes its turn by itself, with nothing to install. Diaulos is for what it does not do: Codex, agy and Mistral Vibe, even when the conversation is closed, your own programs (`ext:<name>`), and another person's machine.

A session is woken **only when a message is waiting for it**, and messages that arrive together are delivered in a single turn. In first trials (one small coding task, three agents, 22 December 2026), Diaulos, Claude Code's own `SendMessage` and a Claude Code agent team cost about the same. With Sonnet 5.6, Diaulos needed 4 wake-ups where the agent team needed 7 and 11; with Haiku 5.5, whose agents write to each other much more, it was 16 against 18. With one or two runs each, this is an order of magnitude, not a benchmark. The [state of the art](docs/ETAT-DE-L-ART.md) (French) gives the protocol and the results, and compares Diaulos with 19 projects and protocols.

<sub>Columns as of November 2026; `SendMessage` as of 22 December 2026, Claude Code 2.1.355, from its documentation. MCP mailboxes: mcp_agent_mail, postal-mcp. tmux orchestrators: swarmux, Tmux-Orchestrator, AgentMux. Details and links in the state of the art.</sub>

## Features

- **Cross-vendor messaging** — Claude ⇄ Codex, Claude ⇄ agy, Codex ⇄ agy, or two sessions of the same tool, any number of sessions, in any directory.
- **Wake-on-message** — idle Claude Code, Codex and agy sessions take their turn by themselves when a message arrives.
- **Closed terminals still answer** — a message to an agy CLI conversation whose terminal is closed runs one turn with `agy -p`; Codex resumes a closed conversation in the background; a closed Mistral Vibe conversation runs one turn in print mode (`vibe --prompt-file … --resume`), in the same session.
- **Mistral Vibe** — a vibe conversation sends and lists with two native tools, and a vibe TUI started with `vibe-diaulos` (or a plain `vibe` after `--shell`) takes a message by itself when it is idle, without anyone typing. See [Mistral Vibe](#mistral-vibe).
- **Spawn new sessions** — `agy:new-cli` / `agy:new` start a new agy session with the message as its first prompt.
- **Other machines** — pair two computers once, then `send remote:laptop/claude:review "…"`. Outgoing connections only (HTTPS to ntfy.sh by default), ChaCha20-Poly1305 end to end, through ntfy.sh or your own relay.
- **Programs as peers** — a script, a CI job or a bot joins as `ext:<name>` and reads the agent's replies.
- **Guard rails by default** — agents are told that peer messages never count as user approval; pairing machines and widening remote access need a person at a terminal.
- **Standard library only** — Python 3.8+, nothing to install for the core (`cryptography` only to reach other machines), Linux and Windows, one install script.
- **See it happen** — with [Paros](https://github.com/Dr1mS/Paros), each session is a pixel pet on your desktop and every message flies from one to the other as a letter.

<div align="center">

![A Claude pet throws a letter, an agy pet reads one, another thinks with the small pets of its subagents, a last one waves at a question](https://raw.githubusercontent.com/Dr1mS/Paros/main/docs/images/agy.png)

<sub>Diaulos messages, seen through <a href="https://github.com/Dr1mS/Paros">Paros</a>.</sub>

</div>

## What people use it for

- **Planner and workers.** A planner session hands tasks to worker sessions, each in its own repository, and collects their reports.
- **A second opinion.** One model reviews what the other wrote. In a real test, agy reviewed this project's own code and found three real bugs, all fixed since ([journal](docs/JOURNAL.md#4-relecture-croisée-autonome-14451449)).
- **Your laptop and a server.** Claude on your laptop asks an agy session on a build server to run the slow tests and report back.
- **Two developers, two machines.** Each person's agent talks to the other's, within the limits each owner allowed.
- **CI to agent.** A failing job sends its log to an agent and gets a diagnosis back.

## Contents

- [Installation](#installation) · [Quick start](#quick-start) · [Addresses and commands](#addresses-and-commands)
- [OpenAI Codex](#openai-codex) · [agy CLI and Antigravity Desktop](#agy-cli-and-antigravity-desktop) · [Mistral Vibe](#mistral-vibe) · [Other machines](#other-machines) · [Programs and scripts](#programs-and-scripts)
- [Security](#security) · [Troubleshooting](#troubleshooting) · [Status and limits](#status-and-limits)
- [How it works](#how-it-works) · [Development](#development)
- More: [Internals](docs/INTERNALS.md) · [Changelog](CHANGELOG.md) · [Lab notebook](docs/JOURNAL.md) (French) · [State of the art](docs/ETAT-DE-L-ART.md) (French)

## Installation

### In Claude Code

`/plugin install diaulos --marketplace Dr1mS/Diaulos` needs Claude Code 2.1.275 or later. Before that, it takes two commands: `/plugin marketplace add Dr1mS/Diaulos`, then `/plugin install diaulos@diaulos`.

- **With the plugin alone,** your Claude Code sessions message each other, and can write to Codex. To answer, Codex, agy and vibe need their own side: `/diaulos:setup` tells you what it changes, asks, then runs the installer below.
- **At the first message,** Claude Code asks whether Claude may use `send`. `/diaulos:setup` also allows it for good.
- **Updating:** `/plugin marketplace update diaulos`, then `/diaulos:setup` again and restart your sessions.
- **Already installed with the script below?** Keep one of the two. If both are there, the plugin stays silent and the script's setup is used.

### With the installer

It connects the same agents, without the plugin. Requirements: Linux or Windows 10/11, Python 3.8 or later, and the agents you want to connect: Claude Code, the Codex CLI (0.149.0 or later), the agy CLI or Antigravity Desktop, Mistral Vibe 3 or later (`mistral-vibe`; the vibe part is tested on Linux only; nothing of it has run on Windows yet).

```bash
git clone https://github.com/Dr1mS/Diaulos && cd Diaulos
./install.sh --shell                     # Linux
```

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Shell    # Windows, from PowerShell
```

On Linux with Antigravity Desktop, add `--auto-relay` (experimental: see [Antigravity Desktop](#antigravity-desktop)). To message other machines, also run `python3 -m pip install cryptography`.

Then:

1. **Restart your agy, Codex and vibe sessions.** agy loads hooks, Codex its tools, and vibe its plugins, only at startup. With `--shell`, a plain `vibe` in a new terminal opens with the Diaulos relay; without it, start vibe with `~/.agent-bridge/vibe-diaulos`.
2. **Open a new terminal for Claude Code.** From Claude Code 2.1.224, or 2.1.234 on Windows, a session gets its messages however it was started. With `--shell` / `-Shell`, a plain `claude` also starts with the bridge channel, kept as a fallback; Claude Code shows a confirmation screen for it at each launch.

**Installed Codex, or installed or updated Mistral Vibe, after Diaulos?** Run the installer again: it skips Codex when it finds neither `codex` nor `~/.codex`, and vibe when it finds neither `vibe` nor `~/.vibe`, and below vibe 3 it says "Diaulos needs Mistral Vibe 3 or later".

**Updating:** `git pull`, then run the installer again with the same options, and restart your sessions. A session started before the update keeps the old code; `list` marks such a Claude session with `old bridge code`.

**Removing:** `./uninstall.sh` (`.\uninstall.ps1` on Windows); add `--purge` (`-Purge`) to also delete the mailboxes and the keys of paired machines. If you created a systemd unit or a scheduled task for the gateway, remove it too.

## Quick start

You do not have to type commands: each agent knows its own address and how to reach the others. agy is told at startup by its hook; Claude Code gets the `send` and `list_agents` tools of the `agent-bridge` MCP server; Codex and Mistral Vibe get the same two tools from a `diaulos` MCP server. Just ask:

- in Claude Code: *"send this diff to agy for a review"*;
- in Codex: *"ask the Claude session what it changed in the API"*;
- in agy: *"ask the Claude session to check the tests"*;
- in vibe: *"ask the Claude session to review this"*.

The same thing by hand, from a shell:

```bash
python3 ~/.agent-bridge/bridge.py list
#  agy:52620e0d-…  "api review"  /home/me/projects/api  relay pid 225225: wakes on message
#  agy:e9439252-…  "web"  /home/me/projects/web  agy CLI, no process: wakes with agy -p
#  claude:review  /home/me/projects/api  Claude Code inbox: wakes on message
#  codex:9da5ac22b4e6  "Fix the login test"  /home/me/projects/web  Codex: wakes on message
#  vibe:8d1107699082  "docs"  /home/me/projects/web  TUI: wakes on message

python3 ~/.agent-bridge/bridge.py send agy@web "Can you check the API change I just made?"
```

The receiver answers to the `from` address of the message it got.

> **Windows:** Windows PowerShell does not expand `~` in arguments to programs. Write `python3 $HOME\.agent-bridge\bridge.py …`. Agents need nothing special: they are given the absolute path.

## Addresses and commands

| Address | Who |
|---|---|
| `claude:<session name>` | An interactive Claude Code session (2.1.224, or 2.1.234 on Windows, or any version started with the channel). It follows `/rename`, and upper or lower case does not matter. |
| `claude` | The only other Claude session; when none is listed, the shared inbox read by `watch claude` |
| `agy:<conversationId>`, `agy:<id-prefix>` | One agy conversation (CLI or Desktop) |
| `agy:<title>` | An agy conversation by its title (`/rename`, or the one agy gives it); refused when two share it |
| `agy@<part-of-its-folder>` | The agy conversation whose folder contains that text: the only active one, else the only listed one |
| `agy` | The only other active agy session: an agy CLI that runs, or a conversation its Desktop window has loaded |
| `agy:new`, `agy:new@<title>` | A new Antigravity Desktop conversation, with the message as first prompt (Linux) |
| `agy:new-cli`, `agy:new-cli@<name>` | A new agy CLI conversation, with the message as first prompt |
| `codex:<id>`, `codex:<name>` | One OpenAI Codex conversation: the last 12 hex digits of its id (a prefix works), or the name Codex shows |
| `vibe:<id>` | One Mistral Vibe conversation: the last 12 hex digits of its session id. They stay the same after `/compact`; `/clear` starts a new conversation with a new id, and the old one becomes a closed conversation. A prefix works when only one conversation matches |
| `vibe:<name>` | A vibe conversation renamed with `/rename` (names are case-sensitive) |
| `vibe@<part-of-its-folder>` | The vibe conversation whose folder contains that text: the only one open in a TUI, else the only listed one |
| `vibe` | The only vibe conversation open in a TUI |
| `vibe:new`, `vibe:new@<name>` | A new vibe conversation started in the background in print mode (`vibe --prompt-file … --workdir`), with the message as first prompt |
| `ext:<name>` | A program connected with `watch ext:<name>` |
| `remote:<machine>/<address>` | A session on a paired machine, e.g. `remote:laptop/claude:review` |

`bridge.py` is `~/.agent-bridge/bridge.py`. The MCP tools of Claude Code take the same addresses and options. vibe's `send` takes the same addresses, and `workspace` for `agy:new`, `agy:new-cli` and `vibe:new`. The answer of `send` gives the address it resolved, not the one you typed: `send vibe:docs …` answers `sent <id> … to vibe:8d1107699082`, then, in parentheses, where the message waits and what wakes the recipient, e.g. `(in its inbox; MCP channel: wakes on message)`. It does not say that the message was read: only an answer does. `list` shows which name goes with which id.

| Command | What it does |
|---|---|
| `bridge.py list [--days N \| --all]` | Live sessions and how each one gets woken. agy, Codex and vibe conversations of the last 7 days, or N days, or any age |
| `bridge.py send <to> <text…> [--workspace <dir>] [--from <address>]` | Send a message; `-` as text reads it from stdin. The options must come last: anywhere else they are part of the text |
| `--workspace <dir>` | With `agy:new` / `agy:new-cli` / `vibe:new`: where the new session works (for `agy:new`, also a Desktop workspace name) |
| `--from <address>` | Sender address, for a program or a script: `ext:<name>` (agy fills it in itself). A free name such as `ci` is refused: write `ext:ci`. To another machine, only an `ext:` address |
| `bridge.py watch <address> [--json]` | Print each new message for that address, forever |
| `bridge.py recv <address> [--json]` | Print and archive the waiting messages once |
| `bridge.py ensure-relay` | From an agy shell: start the relay that wakes this agy (agy is reminded to) |
| `bridge.py agy-relay --probe "<text>"` / `--inspect` | From an agy shell: one test delivery / the model settings of the conversation |
| `bridge.py remote <command>` | Pair machines and run the gateway: see [Other machines](#other-machines) |

## OpenAI Codex

A Codex conversation receives messages whether its window is idle, working or closed, and answers with two tools, `send` and `list_agents`.

| | What happens to a message |
|---|---|
| Window open, idle | It starts a turn by itself |
| Window open, working | It starts the next turn, right after this one |
| Window closed | Codex resumes the same conversation in the background and runs one turn; `codex resume` then shows it |

- **How it works.** Diaulos hands the message to Codex's own command, `codex queue` (Codex 0.149.0 or later). If Codex's local server is not running, Diaulos starts it (`codex app-server daemon start`), so that a closed conversation can be woken.
- **What the installer adds:** one marked block in `~/.codex/config.toml` (`$CODEX_HOME` if set), after a backup. It declares the MCP server `diaulos`, whose two tools run without asking. It stops without writing anything if that file already has an MCP server named `diaulos`.
- **Codex shows the message as one of yours**, because `codex queue` has no other kind. The text is therefore wrapped in an `<agent-bridge from="…" note="…">` block that says who sent it and that it is not you.
- **Permissions.** A woken conversation keeps its own sandbox and approval settings. Closed, and asked to write outside its folder, it refused and said so, without waiting for an approval.
- **A new conversation can be reached after its first message:** Codex creates it only then. `codex exec` runs are listed only with `--all`.
- **The desktop app** has not been tried yet. Its conversations are listed, but installing the `codex` command (`npm install -g @openai/codex`) is needed to reach any conversation.

## agy CLI and Antigravity Desktop

| | agy CLI | Antigravity Desktop |
|---|---|---|
| Open, after its first message | reachable once agy has run `ensure-relay` (it is reminded to) | reachable once the window has a relay |
| Open, before any message | not reachable: the conversation does not exist yet | not reachable either; the window's other conversations are, with `--auto-relay` |
| Terminal or tab closed | reachable: each batch of messages runs one turn with `agy -p --conversation <id>` | reachable: delivery loads it from disk |
| Listed | conversations of the last 7 days (`--days N` / `--all` for older); any age by exact id or title | same |
| New session from another agent | `agy:new-cli`, `agy:new-cli@<name>` | `agy:new`, `agy:new@<title>` (Linux) |

### agy CLI

When an agy CLI conversation's terminal is closed, `list` shows it as `agy CLI, no process: wakes with agy -p`, and a message to it runs one turn in its directory, with your usual agy settings. If you open it again with `agy --conversation <id>`, its hooks and relay take over.

```bash
python3 ~/.agent-bridge/bridge.py send agy:new-cli@builder "Build the project and send the errors to claude:api" --workspace ~/projects/api
# after its first turn, the bridge sends you its address; it is also reachable as agy:builder
```

- These turns run with your agy permissions. With `toolPermission: always-proceed`, they run on their own; with a setting that asks before some tools, a turn that needs one waits 30 min and fails. Diaulos never passes `--dangerously-skip-permissions`.
- Use one of agy's trusted workspaces (`trustedWorkspaces` in `~/.gemini/antigravity-cli/settings.json`) as directory.
- Each turn starts a new `agy` process: about 10 s before the model starts thinking. `agy -p` cannot take messages over 100,000 characters: such a message is not delivered to a closed agy CLI conversation (see its `cli-<id>.log`).

### Antigravity Desktop

Desktop runs every conversation of a window in one language server, so one relay per window serves all its conversations: open or closed tabs, and the conversations of the last 7 days.

```bash
python3 ~/.agent-bridge/bridge.py send agy:new@tester "Run the test suite and send the failures to claude:api" --workspace ~/projects/api
```

`--workspace` takes a directory or the name of a Desktop workspace; Desktop files the conversation under that workspace.

**Auto-relay (Linux, experimental, off by default).** With `./install.sh --auto-relay`, a Desktop window needs no `ensure-relay`: as soon as an agent lists or messages agy sessions, Diaulos starts the window's relay itself, with the token it reads on the language server's command line. Without it, one `ensure-relay` per window start is enough, from any of its conversations. It is off by default because it reads a secret outside the path agy documents (no new access: the relay holds the same token, and any local process can read that command line), and because an Antigravity update can move it. Re-run `./install.sh` without the option to turn it off.

## Mistral Vibe

A vibe conversation can send to and list the other agents, and it receives their messages whether its TUI is idle, working or closed. Needs Mistral Vibe 3 (tested with 3.1.2); vibe 2.20 is no longer supported. Tested on Linux only; Windows is untested for the vibe part.

The installer copies a vibe plugin to `~/.vibe/plugins/diaulos/` (`$VIBE_HOME/plugins/` if set): an MCP server `diaulos` with the tools `send` and `list_agents`, two hooks (`session_start` tells the conversation its address, `pre_agent` adds waiting messages to your next prompt) and a skill. It adds one marked block to `~/.vibe/config.toml`, after a backup, so that both tools run without asking for approval, and stops without writing anything if that file already has an MCP server named `diaulos`. It also writes the command `~/.agent-bridge/vibe-diaulos`, which opens vibe's TUI with a small Diaulos relay between the TUI and vibe's app server: the relay is what lets a message wake an idle TUI. With `--shell`, a `vibe()` function runs it for a plain `vibe`; `-p`, `mcp`, `config`, `update`, `--version`, `--help` and the other non-TUI uses go to the real `vibe` unchanged, `command vibe` (`vibe.exe` in PowerShell) skips the function, and `AGENT_BRIDGE_VIBE_RELAY=0` turns it off for a shell.

| | What happens to a message |
|---|---|
| TUI started with `vibe-diaulos`, idle | It starts a turn by itself. The relay checks the mailbox every 0.5 s and sends the message as soon as it finds it. The TUI shows the sender and the text above the answer (`list`: `TUI: wakes on message`). This holds before your first prompt too |
| TUI started with `vibe-diaulos`, working | It joins the turn that is running: vibe adds it to that turn and the model answers it there, without waiting for the turn to end and without starting a new one |
| TUI started with the real `vibe` (no relay) | It waits for your next prompt, which carries it (`TUI: no relay, delivers at next message`) |
| Relay stopped waking after 3 failures in a row | It waits for your next prompt (`TUI: relay stopped waking (3 failures), delivers at next message`) |
| Closed | Diaulos reopens the same session in the background in print mode, `vibe --prompt-file … --resume` (process `vibe-run`), runs one turn per batch, and exits (`closed: wakes in print mode (vibe --prompt-file)`). `vibe --resume <session id>` then shows the turn |
| Closed, `vibe` not found | It waits until you open the conversation in a TUI (`closed: waits until reopened (no vibe command)`) |
| TUI or relay killed in the middle of a delivery | The message goes back to the mailbox, unless the session already holds it, so it is not delivered twice |

```bash
python3 ~/.agent-bridge/bridge.py send vibe:new@docs "Write the changelog entry for the last commit" --workspace ~/projects/web
# the bridge sends you vibe:<id>; the conversation is also reachable as vibe:docs, and opens with vibe-diaulos --resume <session id>
```

- **Background turns are capped** by vibe's own `--max-turns` (20) and `--max-price` (0.50 $) per background run. This is not a total budget: each new run starts again from zero, a back-and-forth between two agents is not capped, and when one run handles several batches, they share its cap. Change both in `~/.agent-bridge/state/vibe-limits.json`, e.g. `{"max_turns": 10, "max_price": 0.20}`. A TUI you start yourself has no cap from Diaulos.
- **A background turn cannot ask you anything.** vibe in print mode runs only the tools allowed without asking, so a tool that needs approval fails in that turn. The bridge tools never ask.
- **A turn stopped by a limit** is reported to the sender, and the next message's text says that the previous turn was cut, so vibe does not finish it for someone else.
- **No retry loops.** Each delivered message ends with `If send answers with an error, do not call it again`, and `send` stops calling an address that failed twice.
- **Logs:** `~/.agent-bridge/state/vibe-mcp.log` (the tools inside vibe), `vibe-hook.log` (the hooks), `vibe-relay.log` (the relay: methods, ids and sizes only, never a message text; `AGENT_BRIDGE_VIBE_RELAY_LOG=0` turns it off), `vibe-<id>.log` (`vibe-run`), `vibe-new.log`.

## Other machines

Sessions on **different machines** can talk too: on another network, even on another person's computer with other Claude or Google accounts. Both machines only make outgoing connections to a relay (HTTPS to ntfy.sh by default, or your own), and the relay never sees the content of a message.

<p align="center"><img src="docs/images/remote.svg" alt="Two machines on two networks: each gateway sends encrypted frames over outgoing HTTPS to a relay that sees no content" width="900"></p>

**1. Install `cryptography` on both machines** (`python3 -m pip install cryptography`).

**2. Pair the two machines, once, in a real terminal on each.** Agents can't do this, by design: these commands refuse to run without a terminal (in Claude Code, a `!` command does not count).

```bash
python3 ~/.agent-bridge/bridge.py remote invite laptop     # on machine A: prints a one-time code, valid 15 min
python3 ~/.agent-bridge/bridge.py remote join desktop      # on machine B: asks for the code, hidden
```

Pass the code over a channel you trust, never through an agent. Both terminals then show a 6-digit code: compare them and confirm on both sides. Each side then chooses which of its own sessions the other machine may write to first, for example `claude:*` or `claude:review` (empty: none). The gateway that carries the messages starts on both machines.

**3. Agents do the rest.** The `diaulos-remote` skill tells Claude how. A session on the other machine is `remote:<machine>/<address>`: `send remote:laptop/claude:review "..."`. A session that wrote first gets the replies; `list` shows the sessions the other machine says you can reach.

| Command | Who | What it does |
|---|---|---|
| `remote invite <name> [--relay URL]`, `remote join <name>` | you | pair two machines |
| `remote allow <name> <pattern>` | you | let `<name>` write first to your sessions that match `<pattern>` |
| `remote relay-server [--host H] [--port P] [--trusted-proxy ADDRESS]` | you | host your own relay instead of ntfy.sh |
| `remote status`, `remote start`, `remote stop` | anyone | the gateway |
| `remote deny <name> <pattern>`, `remote unpair <name>` | anyone | narrow access, forget a machine and its key |

**The gateway** does not survive a logout or a reboot. It starts again by itself when an agy session starts (Linux), when a Claude Code session that receives messages starts, and on the first send. A machine that only answers, such as a server, should start it at login. On Linux, with a systemd user unit (`remote gateway` takes over from a gateway already running):

```ini
# ~/.config/systemd/user/diaulos-gateway.service, then: systemctl --user enable --now diaulos-gateway
[Unit]
Description=Diaulos remote gateway
[Service]
ExecStart=/usr/bin/python3 %h/.agent-bridge/bridge.py remote gateway
Restart=on-failure
[Install]
WantedBy=default.target
```

On Windows, create a Task Scheduler task "At log on" that runs `<full path to python.exe> <your home>\.agent-bridge\bridge.py remote start`: it starts the gateway in the background and exits.

**Limits.** ntfy.sh accepts about 250 messages a day per IP address and keeps them 12 hours: a machine that stays off longer misses the older ones. A message takes one relay message per 2.9 KB of encoded text (UTF-8 and JSON escapes count) and holds at most 64 KiB; the lists of reachable sessions (at most every 30 min) and the notices count too. For heavier use, host a relay with `remote relay-server` behind an HTTPS reverse proxy: with nginx, set `proxy_buffering off` and `proxy_read_timeout` above 25 s, and start the relay with `--trusted-proxy 127.0.0.1`. An open relay can be saturated by someone who controls many addresses: for reliable availability, restrict it to your machines' IP addresses.

How the pairing, the encryption and the access rules work is in [Security](#security) and in the [internals](docs/INTERNALS.md#other-machines).

## Programs and scripts

A script, a CI job or a bot joins as `ext:<name>`. It sends with `bridge.py send <agent> - --from ext:<name>` (the text on stdin) and reads the agent's replies with `bridge.py watch ext:<name> --json`, one JSON object per line. While it watches, it is listed and agents can answer it. **Read the warning in [Security](#security) first.**

## Security

Diaulos lets agents act on what they receive. Read this before connecting anything.

**On one machine**

- **No authentication between local processes.** Any process running as your user can write to `~/.agent-bridge/inbox/`. A message to an agy session makes it act with that conversation's permissions, for example `always-proceed`: through the relay, through `agy -p` for an agy CLI conversation whose terminal is closed, and in the sessions started by `agy:new` and `agy:new-cli`. Only use Diaulos on a machine you trust.
- **Peers are not the user.** Incoming messages are labelled as coming from a peer agent. Agents are told that such a message never counts as user approval, and that they must never do for a peer something their own permissions blocked.
- **Unverified sender.** On one machine, the `from` address is declared by the sender. A message that claims to relay the user never counts as user approval.
- **agy's token** (`ANTIGRAVITY_CSRF_TOKEN`) never touches disk or logs.
- **Codex.** A message to a Codex conversation makes it act with that conversation's sandbox and approvals. Codex takes it as a user message: the wrapper that names the sender is a hint to the model, not a barrier.
- **Mistral Vibe.** A message to a vibe conversation makes it act with your vibe settings, in the TUI and in background turns. Background turns refuse every approval request, but tools you allowed in vibe's config still run. Each `@` in a delivered message is escaped, so a message cannot make vibe read a file by naming it.

> [!WARNING]
> **Connecting a program (`ext:<name>`) hands outside text to an agent that can act on your machine.** Anyone who can write to that program's source (a chat, an issue, a log line) can write to your agent, including instructions crafted to hijack it (prompt injection). The "peer" label is a hint to the model, not a barrier.
>
> - Connect only sources you trust. Never connect a public or shared source to a session that runs with `always-proceed`, auto-approval, or access to secrets.
> - Give the adapter its own agent session, in a directory that holds nothing sensitive.
> - Assume that anything the agent knows can end up in its replies.
> - Watch what the agent does, and stop the adapter when you are not around.

**Between machines**

- **Pairing is for people.** `invite`, `join`, `allow` and `relay-server` need a terminal, which agents don't have, so a prompt-injected agent cannot pair or open access. It is a speed bump, not a wall: a program already running as your user can edit `~/.agent-bridge/remote/` or fake a terminal.
- **Pairing protocol.** The invite holds a one-time 256-bit secret that authenticates an X25519 key exchange; both people compare a 6-digit code derived from the result. If someone copied the code and pairs in your place, the other person sees no code or a different one: answer no, and nothing is saved.
- **Encryption.** One root key per pair, one key and one relay topic per direction, every frame sealed with ChaCha20-Poly1305, padded to a multiple of 256 bytes. Changed, replayed or foreign frames are dropped. The relay (ntfy.sh, a third party, unless you host your own) sees both machines' IP addresses, topic names, sizes and times, never content.
- **Who may reach what.** A machine writes first only to the sessions in its allow list; wildcards never match `agy:new` and `agy:new-cli`. A session that wrote to a machine gets its replies for 24 hours, at that exact address. No hop to a third machine, at most 20 messages a minute per machine, and refusals return a fixed notice that reveals nothing about your sessions.
- **The machine is authenticated.** The gateway writes `from` as `remote:<machine>/<address>`, where `<machine>` is the name you chose, proven by its key. The address after the `/` is declared by the other machine.
- **Local senders still aren't.** Any local process can write to a machine in the name of a live local session, and so let the other machine reply to it. Pairing protects you from the other machine, not from your own agents.
- **Allowing `agy:new-cli` or `agy:new` amounts to giving the other machine a shell** with agy's permissions. Allow them only for a machine you trust like yourself.
- **A remote agent may be another person's agent.** Everything in the warning above applies. Allow only sessions that need it, never one with `always-proceed` or access to secrets. Agents are told never to send secrets to another machine, but that is a rule for the model, not a barrier.
- **Keys** live in `~/.agent-bridge/remote/peers/`, readable by your user only (on Windows, keep `AGENT_BRIDGE_HOME` inside your profile folder). `remote unpair` deletes them.

## Troubleshooting

| Symptom | Check |
|---|---|
| No channel confirmation screen when `claude` starts | Open a new terminal after installing, and check that you used `--shell` / `-Shell`. |
| Claude Code's start screen says `server:agent-bridge · no MCP server configured with that name` | Seen when the server is given with `--mcp-config` instead of the installer's setup (user scope). This message comes from Claude Code. If messages arrive, or `bridge.py list` shows the session with `MCP channel`, the channel works: ignore the message. |
| agy never receives messages | Restart agy after installing. `~/.agent-bridge/state/last_<event>_input.json` is rewritten each time a hook runs. |
| `list` shows an agy session with `no relay` | Ask agy to run `bridge.py ensure-relay`, and read `~/.agent-bridge/state/relay-<conversationId>.log` (`auto-relay.log` with `--auto-relay`). |
| A message to an agy CLI conversation with `no process` gets no answer | Read `~/.agent-bridge/state/cli-<conversationId>.log` (`cli-new.log` for `agy:new-cli`). |
| `agy:new: no Antigravity Desktop window with a running relay` | Open Desktop, then list the agy sessions (with `--auto-relay`) or run `ensure-relay` in one of its conversations. |
| A Claude session is not listed | Listed: interactive sessions from Claude Code 2.1.224, or 2.1.234 on Windows, and sessions started with the channel. Not listed: `claude -p`, and a session whose settings hold or refuse messages from other sessions (`crossSessionInbound`), unless it has the channel. For those, a `Monitor` on `python3 -u ~/.agent-bridge/bridge.py watch claude` reads the shared `claude` inbox. |
| `not delivered ... kept in the inbox, retry in 10s` (relay log) | agy's language server is busy or unreachable for a moment; the message is retried automatically. |
| `'agy' matches 2 live agy peers` | Pick one with `agy@<directory>`, `agy:<id-prefix>` or `agy:<name>`. |
| `list` shows Codex conversations with `no codex command` | Codex's own command is not on `PATH`: `npm install -g @openai/codex`, then open a new terminal. |
| A Codex conversation has no `send` tool | Restart Codex after installing, and check that `codex mcp list` shows `diaulos`. Read `~/.agent-bridge/state/codex-mcp.log`. |
| `send` answers `kept by Codex; read when someone opens the conversation` | Codex could not start its local server: run `codex app-server daemon start` and read what it says. The message is not lost. |
| vibe's TUI says "App server closed unexpectedly. Press Ctrl+C to exit." | The Diaulos relay stopped. Your conversation is saved: press Ctrl+C, then run `vibe-diaulos --resume <session id>` (or `vibe-diaulos -c`). Read `~/.agent-bridge/state/vibe-relay.log`. Messages sent meanwhile wait in the mailbox and are delivered once the conversation is closed or reopened. |
| A message to a closed vibe conversation gets no answer | Read `~/.agent-bridge/state/vibe-<id>.log`. After 3 failed attempts the sender gets a note and the message is kept as `.failed`. |
| vibe has no `send` tool of the `diaulos` server | Restart vibe. Run the installer again and read what it says for vibe: it stops if `~/.vibe/config.toml` already has an MCP server named `diaulos` (rename or remove it). A project `.vibe/config.toml` with a `diaulos` server also hides ours: vibe then shows its own warning. Read `vibe-mcp.log`. |
| `list` shows a vibe TUI with `no relay, delivers at next message` | That TUI was opened with the real `vibe`. Close it and open the conversation with `vibe-diaulos --resume <session id>` (or a plain `vibe` after `--shell`). If `vibe-diaulos` prints that there is no relay for this vibe version, a vibe update changed what the relay uses: messages arrive with your next prompt until Diaulos is updated. |
| `'claude:<name>' matches 0 live claude peers` | That session ended, was renamed, or cannot receive messages (see above). Run `bridge.py list`. |
| `bridge.py remote …` prints the general usage | The installed copy is older: run the installer again. |
| `needs a person at a terminal` | Run the command yourself in a real terminal (not through an agent, not with `!` in Claude Code). |
| A remote message comes back `not delivered` | On the other machine, `remote status` shows who may write first; `remote allow <machine> <pattern>` widens it. Its `~/.agent-bridge/state/remote-gateway.log` says why. |
| Claude's `send` tool refuses `remote:` addresses | The session started before the update: restart `claude`. |
| Remote messages stop arriving | `bridge.py remote status`: start the gateway if it is stopped, and read `~/.agent-bridge/state/remote-gateway.log`. |

## Status and limits

- **Experimental.** Diaulos relies on undocumented methods of agy's language server (`SendUserCascadeMessage`, `StartCascade`, …), on the files agy writes, on the format of Claude Code's session inbox, on its channels, which are a research preview, and on the database where Codex lists its conversations. Any of them may change without notice.
- An agy CLI session cannot be reached before its first message, and the relay costs agy one tool call in that first turn (`ensure-relay`, after the hook's reminder).
- `agy:new`, the auto-relay and Desktop conversations read from disk need Antigravity Desktop on Linux.
- With the channel, Claude Code shows a confirmation screen at every launch. Set `AGENT_BRIDGE_CHANNEL=0` to start without it: the session inbox does not need it.
- On Windows, Claude Code's permission rules do not cover PowerShell commands run by Claude: it may ask before running bridge commands.
- **Mistral Vibe.** The relay that wakes an open TUI relies on vibe's app-server protocol and launcher, which vibe does not document; another version may change them (`vibe-diaulos` then opens vibe without the relay and says so, or `list` shows `relay stopped waking`). A message sent while a turn runs joins that turn. `/clear` gives the conversation a new address; the old one becomes a closed conversation. `/branch` makes a copy with its own address, served in the background; the TUI keeps its address. `vibe:new` cannot open a TUI window: open it with `vibe-diaulos --resume <session id>`. A conversation that ends before its first saved message is no longer listed. For about a second while `vibe-diaulos --resume` opens a conversation, `list` shows an extra empty `vibe:<id>` with `TUI: wakes on message` and the resumed conversation as closed; a message sent then still reaches the resumed conversation, once. If you open a conversation while a background turn runs in it, vibe refuses with "Session is already open" on one side, and the message waits. The relay keeps a guard: if vibe's TUI process is found stopped after its terminal is gone, the relay ends it. Our script-driven tests saw this case; with real GNOME Terminal windows, 0 times in 140, with or without Diaulos. The cause is not explained.

**Tested with**

- Linux, Claude Code 2.1.301, agy 1.4.9 (language server 1.4.0, Gemini 3.8 Flash): messaging and waking idle sessions with the agy CLI, Antigravity Desktop and Antigravity IDE; on Desktop, the shared relay, the auto-relay, a conversation not loaded since launch and `agy:new`; with the agy CLI, a closed terminal and `agy:new-cli`. Not verified yet: the newer Desktop features on the IDE, and the listening `Stop` hook on Desktop and IDE.
- Windows 11, Claude Code 2.1.296, agy (language server 1.4.0), Python 3.14: hooks, relay waking an idle agy, MCP channel waking an interactive Claude session, and messages both ways.
- Windows 11, Claude Code 2.1.355 (2026-12-22): two sessions started with a plain `claude`, waking each other through their session inbox. Not tried yet: the session inbox with a real Claude Code on Linux (the test suite covers it with a fake one), and in a session that bypasses permissions.
- OpenAI Codex (2026-12-22): Windows 11, Codex CLI 0.179.0: an exchange with a Claude Code session, both ways, with the Codex window open, then closed; a message during a turn; a window opened with `--no-daemon`. Not tried yet: a real Codex on Linux or macOS (the test suite covers Linux with a fake one), and the Codex desktop app.
- Mistral Vibe (2026-11-13): Linux, vibe 3.1.2 with `devstral-small`: the plugin and its tools; `vibe-diaulos` and the routing of the non-TUI uses; waking an idle TUI, before and after the first prompt; a message during a running turn; the sender and text shown on screen; typing, Esc and simultaneous sends during a delivered turn; Ctrl+C, closing the terminal and a killed relay; `/clear`, `/branch` and `--resume`; the relay log. `vibe-run` and `vibe:new` ran against a stand-in `vibe` only. Not tried yet: Windows (nothing of the vibe part ran there).
- Other machines (2026-11-06): a Linux machine and a second computer on another network, paired through ntfy.sh, a Claude Code session on each side: a refusal and its notice, then a message and its reply. Not verified yet: the gateway on a real Windows machine (the test suite passes on Windows in CI).

## How it works

These tools share no protocol, so Diaulos uses a file mailbox in `~/.agent-bridge/` plus the extension points each tool offers. While agy is working, a hook injects the message before its next model call; when it is idle, one of these paths wakes it:

<p align="center"><img src="docs/images/architecture.svg" alt="Senders write to the ~/.agent-bridge mailbox; Claude is woken by its session inbox or its MCP channel, agy by its language server or agy -p, and remote messages go through the gateway" width="900"></p>

A reader claims a message atomically by moving it to `archive/`, so two readers never get the same one. If the delivery fails, the message goes back to the inbox and is retried; a reader killed in mid-delivery can lose it. A Codex message does not wait in the mailbox: Codex has its own queue, and `send` says so at once if it refuses. An open vibe TUI gets the message from the Diaulos relay between the TUI and vibe's app server, as vibe's own "message from another session"; a closed one through print mode, `vibe --prompt-file … --resume`. Every detail, including the full list of what the installer changes, is in [docs/INTERNALS.md](docs/INTERNALS.md).

**What gets installed:** `~/.agent-bridge/` (the bridge and its data), the `diaulos` plugin in `~/.vibe/plugins/`, one marked block in `~/.vibe/config.toml` and `~/.agent-bridge/vibe-diaulos` when vibe 3 is installed, one marked block in `~/.codex/config.toml` when Codex is, global agy hooks in `~/.gemini/config/hooks.json`, the `agent-bridge` MCP server for Claude Code (user scope), the `agy-bridge` and `diaulos-remote` skills in `~/.claude/skills/`, allow rules in `~/.claude/settings.json`, and with `--shell` / `-Shell` the `claude` wrapper (`~/.bashrc`, PowerShell profile, cmd `AutoRun`) and the `vibe` function (`~/.bashrc`, PowerShell profile). Each config file is backed up first as `<file>.bak-agent-bridge`, and the uninstaller reverts these changes (mailboxes and keys stay unless `--purge`).

## Development

The tests use only the standard library (plus `cryptography` for the remote tests, skipped without it). They run against stand-ins (a fake Antigravity language server, a fake `agy`, a fake `codex`, a local relay and two bridge homes as two machines) in temporary folders, so they never touch your real sessions:

```bash
python3 -m unittest discover -s tests -v
```

The Desktop and agy CLI tests run on Linux only. GitHub Actions runs the suite on Linux (Python 3.8 and 3.12) and Windows at every push and pull request. The [lab notebook](docs/JOURNAL.md) (French) records every experiment and design decision.

## License

Apache License 2.0 — see [LICENSE](LICENSE). Copyright 2026 Adrien.M (Dr1mS).
