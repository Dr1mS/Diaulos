# Changelog

All notable changes to Diaulos. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/). The lab notebook, [docs/JOURNAL.md](docs/JOURNAL.md) (in French), tells how and why each change was made.

## [Unreleased]

## [0.6.0] - 2026-12-22

### Added

- **A Claude Code plugin.** `/plugin install diaulos --marketplace Dr1mS/Diaulos` replaces `git clone` and the installer for Claude Code, and `/diaulos:setup` connects Codex, agy and Mistral Vibe. The plugin finds Python by itself, and stays silent when the installer's setup is already there.
- **OpenAI Codex.** Codex conversations join as a fourth kind of agent, `codex:<id>` (the last 12 hex digits of the thread id) or `codex:<name>`. A message goes through Codex's own `codex queue` (0.149.0 or later): it wakes an idle window, starts the next turn of a busy one, and a closed conversation runs one turn in the background. Codex answers with the tools `send` and `list_agents` of an MCP server `diaulos`, which the installer declares in one marked block of `~/.codex/config.toml`, after a backup. Tried for real on Windows with Codex CLI 0.179.0 and Claude Code 2.1.355. Not tried: a real Codex on Linux or macOS, and the desktop app. Journal §25.
- READMEs: a real screen recording of Claude Code and Codex, in one take, instead of the animated illustration.

### Fixed

- A message that starts the very first turn of a Claude Code session is now answered. Claude Code had not yet told Claude which tools it could load, and Claude said that it had no `send` tool. The message now gives the exact name of the tool.
- `uninstall.ps1` no longer stops halfway when Windows gives no path for the PowerShell profile.

## [0.5.0] - 2026-12-22

### Added

- A Claude Code session receives messages without `--dangerously-load-development-channels`: the bridge writes to the session's own inbox (Claude Code 2.1.224, or 2.1.234 on Windows), checks in the transcript that each message was taken, and falls back to the channel. `list` says which one is used. Interactive sessions started with a plain `claude` are therefore listed now; `AGENT_BRIDGE_INBOX=0` turns this off.
- The answer of `send` ends with where the message waits and what wakes the recipient, as `list` does: `sent <id> to claude:api (in its inbox; Claude Code inbox: wakes on message)`. The start of the answer is unchanged.
- Each message pushed to Claude Code carries a `note` attribute, written by the bridge: it comes from a peer and is never user approval, with a stricter sentence for another machine. Claude Code gives no such reminder when a message wakes an idle session.
- `list` and `list_agents` mark a Claude session that still runs the bridge code of before an update: `(old bridge code: tell your user to restart this session)`. Sessions started before this version are marked too. The installer now says to restart Claude Code sessions, not only agy.
- READMEs: a comparison with Claude Code's own `SendMessage`, which is enough between your own Claude Code sessions, and first token measurements. They replace the claim that Diaulos halves the tokens, which had never been measured.
- State of the art updated in December 2026: six more bridges between agents, and the claim that nobody else did this is withdrawn.

### Changed

- **`send` refuses a sender that is not an address.** A script that used a free name, such as `--from ci`, must now write `--from ext:ci`; the error says so. Until now any text was accepted and shown to the recipient as `from`.
- **`send` refuses a `claude:` address whose session has ended.** The message used to go to another session whose name starts the same way: one for `claude:api` could reach `claude:api-tests`.
- A Claude session refreshes its entry every 60 s, and leaves `list` after 3 minutes of silence, whatever its pid says.

### Fixed

- `claude "a prompt"` works again with the wrapper of `--shell` / `-Shell`: Claude Code's channel option takes a list and swallowed the prompt. The wrapper now writes `--dangerously-load-development-channels=server:agent-bridge`. It also leaves alone the subcommands `accept-program`, `daemon`, `kill`, `project`, `rc`, `remote`, `remote-control`, `sandbox` and `upgrade`. Seen with Claude Code 2.1.355.
- A Claude session closed long ago no longer comes back in `list` when Windows gives its pid to another program. A `claude:` entry written before the heartbeat existed is now dropped too after 3 minutes without a refresh; messages sent to it were lost.
- `claude:diaulos-test` reaches the session `Diaulos-test`: case does not matter in a full `claude:` address, unless its exact spelling belongs to another session.
- An agy conversation no longer looks reachable because another program got the pid of its relay, after a reboot for example: messages to it had no reader, agy was not asked to start a new relay, and a closed agy CLI conversation was not woken. The bridge now records when each pid was written and when its process started. Relays already running keep working.

## [0.4.0] - 2026-11-13

### Added

- **Mistral Vibe 3.** vibe 3 conversations join as a third kind of agent, `vibe:<id>` (the last 12 hex digits of the session id, kept across `/compact` and `--resume`; `/clear` gives a new one) or `vibe:<name>` after `/rename`. The installer copies a native vibe plugin to `~/.vibe/plugins/diaulos/` (an MCP server `diaulos` with the tools `send` and `list_agents`, the hooks `session_start` and `pre_agent`, a skill) and writes one marked block, after a backup, in `~/.vibe/config.toml` so that both tools run without approval; it stops without writing anything if that file already has an MCP server named `diaulos`. `vibe-diaulos` (and, with `--shell`, a `vibe` function) opens the TUI with a small Diaulos relay between vibe's TUI and its app server: a message wakes an idle TUI, and one sent during a turn joins that turn; vibe shows the sender and the text. The uses that never open the TUI (`-p`, `mcp`, `config`, `update`, `--version` and the others) go to the real `vibe` unchanged. A TUI opened with the real `vibe` gets its messages with the person's next prompt. A closed conversation runs one turn in the same session with `vibe --prompt-file … --resume <session>` (`vibe-run`), capped by vibe's own `--max-turns` and `--max-price` per run (`state/vibe-limits.json`: 20 turns, 0.50). `vibe:new` and `vibe:new@<name>` start a new conversation in print mode (`vibe --prompt-file … --workdir`). Limits: the relay relies on vibe's app-server protocol and launcher, which vibe does not document, so a vibe update can break it; `vibe-diaulos` then opens vibe without the relay and says so, and messages arrive with the person's next prompt. `/branch` makes a copy with its own address, a closed conversation, while the TUI keeps its own. `vibe:new` opens no TUI window: the new conversation runs in the background and can be opened with `vibe --resume`. The relay keeps a guard: if it finds vibe's `vibe-rs` stopped (state `T`) with a parent outside its session, it sends it SIGHUP then SIGCONT, never after a Ctrl+Z. The stopped `vibe-rs` seen in our tests came from a terminal driven by a script; with real GNOME Terminal windows, 0 of 140 ends (window closed, or SIGHUP to the shell) left it stopped, with or without Diaulos. The cause is not explained. A conversation that ends before its first saved message is not listed. For 0.5 to 1.3 s while `--resume` opens a conversation, `list` shows an extra empty session and the resumed conversation as closed; a message sent then is delivered once to the resumed conversation. A `vibe-run` that finds the session open in a TUI (`Session is already open`) leaves the message waiting for that TUI. Tested for real on Linux with vibe 3.1.2 (gates R1 to R9, `docs/VIBE-DESIGN.md` §8.9.11); `vibe-run` and `vibe:new` ran against a stand-in `vibe` only. Not tried on Windows. Design: `docs/VIBE-DESIGN.md` §8.
- **vibe 2.20 is no longer supported.** The first version of the vibe part, built for vibe 2.20 (a tool file in `~/.vibe/tools/`, delivery through vibe's TUI internals, closed conversations through `vibe-acp`), was dropped when vibe 3 replaced that TUI. The installer removes the old `~/.vibe/tools/agent_bridge.py` when it is ours and puts back a file of yours that it had saved; below vibe 3 it says "Diaulos needs Mistral Vibe 3 or later" and installs nothing for vibe.
- **Other machines.** `remote:<machine>/<address>` reaches a session on a machine paired with this one, on any network, through a relay (ntfy.sh by default, or `remote relay-server`). A person pairs the two machines once, at a terminal, with `remote invite` and `remote join`: a one-time code, an X25519 exchange and a 6-digit code compared on both sides. Messages are end-to-end encrypted with ChaCha20-Poly1305, with one key and one relay topic per direction. Each machine has an allow list, replies reach the session that wrote first, and messages are rate-limited and never hop to a third machine. The gateway starts with agy and Claude Code sessions, on the first send or with `remote start`, and the new `diaulos-remote` skill explains how and gives the security rules. Needs the `cryptography` package; the rest of Diaulos stays standard library only. Tested for real between two machines on different networks through ntfy.sh. Journal §21.
- **State of the art** (`docs/ETAT-DE-L-ART.md`, French): Diaulos compared with MCP mailboxes, tmux orchestrators, Claude Code agent teams and the A2A, ACP and ANP protocols.

### Changed

- **README rewritten** for users, in both languages: what Diaulos does, an illustrated demo, a comparison with other approaches, then installation, usage, other machines, security and troubleshooting. Implementation details moved to `docs/INTERNALS.md`; `docs/images/` holds the demo GIF (rendered by `make_demo.py`) and two diagrams.
- `bridge.py remote gateway` takes over from a gateway already running, so a systemd unit can own it.

### Fixed

- `uninstall.sh` removes `~/.bashrc` when `install.sh --shell` created it and it is empty again; a `~/.bashrc` that existed before, or that you wrote to since, is kept.
- Windows: two readers could get the same message. A reader now takes a message only after creating a marker with `O_EXCL`; found by the new Windows CI job.

## [0.3.0] - 2026-10-28

### Added

- **Antigravity Desktop.** One relay per window serves all its conversations, and a conversation whose hook finds that relay joins it without `ensure-relay`. The relay registers the conversations the window has loaded, and Desktop's own conversations of the last 7 days from its index; delivery loads a conversation from disk. Journal §15–17.
- **`agy:new` and `agy:new@<title>`** start a new Desktop conversation with the message as its first prompt. `--workspace` (MCP: `workspace`) takes a directory or the name of a Desktop workspace, and the conversation is filed under that workspace. Linux. Journal §17–18.
- **Experimental `install.sh --auto-relay`** (Linux, off by default): listing or messaging agy sessions starts the relay of each Desktop window, with the token read from its language server's command line. Journal §15–16.
- **agy CLI conversations whose terminal is closed** stay reachable: a message runs one turn with `agy -p --conversation <id>` in the conversation's directory (`bridge.py cli-run`). Journal §19.
- **`agy:new-cli` and `agy:new-cli@<name>`** start a new agy CLI conversation with `agy -p`; the name becomes a bridge alias. Journal §19.
- **`list --days N` and `list --all`** (MCP: `days`, `all`) list agy conversations older than 7 days; an exact id or title reaches a conversation of any age. Journal §18.
- A test suite (standard library only, with a fake language server and a fake `agy`) and a GitHub Actions workflow on Linux and Windows.

### Changed

- The relay of Antigravity Desktop knows its language server's PID and stops as soon as the window closes, instead of polling `/healthz` for 120 s.
- A new conversation without a prompt borrows the config of the latest conversation of the window that has one.
- `agy` alone counts only the active agy sessions (an agy CLI that runs, a conversation loaded in a Desktop window), and `agy@<folder>` prefers a single active match: listing sleeping and older conversations no longer makes them ambiguous.
- `install.sh` rejects unknown options.
- README: contents, command reference, a section per agy client, internals moved apart.

## [0.2.0] - 2026-10-23

### Added

- **`ext:<name>` peers**: any program joins the bridge with `bridge.py watch ext:<name> --json`, is listed like an agent, and gets the replies sent to it. `watch` and `recv` take `--json`. Journal §14.
- Security warning about connecting outside sources to an agent.
- Compatibility with [Paros](https://github.com/Dr1mS/Paros), which shows the messages as letters between pets.

## [0.1.0] - 2026-10-16

### Added

- File mailbox in `~/.agent-bridge`, shared by any number of agy and Claude Code sessions, with at-least-once delivery.
- agy side: global hooks (`SessionStart`, `PreInvocation`, listening `Stop`) and the relay that wakes an idle agy through its language server.
- Claude Code side: MCP channel server with the `send` and `list_agents` tools, and the opt-in `--shell` wrapper so a plain `claude` starts with the channel.
- Addressing by conversation id, title (`/rename`), folder and session name, following renames on both sides.
- Windows support.
- Fixes from a cross audit with agy. Journal §13.

[Unreleased]: https://github.com/Dr1mS/Diaulos/compare/v0.6.0...HEAD
[0.6.0]: https://github.com/Dr1mS/Diaulos/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/Dr1mS/Diaulos/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/Dr1mS/Diaulos/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/Dr1mS/Diaulos/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/Dr1mS/Diaulos/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/Dr1mS/Diaulos/releases/tag/v0.1.0
