---
url: https://skillnest.dev/skills/t3code/
title: "T3 Code Skills: Install Global Skills in ~/.claude/skills"
description: "T3 Code uses Claude Code and Codex skills. Put a skill in ~/.claude/skills or ~/.agents/skills, then type $ in a thread to see it. App install and safety notes."
h1: "T3 Code: Install Global Skills, Plus the App Itself"
repo: "pingdotgg/t3code"
---

# T3 Code: Install Global Skills, Plus the App Itself

## How to install global skills in T3 Code
T3 Code has no skill format of its own. It uses the skills of the agent behind each thread, so a global skill goes in that agent's global folder:

* **Claude threads:** `~/.claude/skills/<skill-name>/SKILL.md`
* **Codex threads:** `~/.agents/skills/<skill-name>/SKILL.md` (older Codex versions: `~/.codex/skills/`)

```bash
git clone --depth 1 https://github.com/OWNER/REPO.git ~/.claude/skills/skill-name
```

Then open a thread and type `$` in the composer. The picker lists the skills T3 Code found. If the new one is missing, start a new thread or restart the app, since T3 Code caches the skill list. Project skills in `.claude/skills/` still run by name, but packaged desktop builds have had a bug where they don't show in the `$` picker. The full steps, the Codex copy command and a symlink workaround are in [how to install global skills in T3 Code](/blog/install-global-skills-t3-code/).

## What T3 Code Does
T3 Code (`pingdotgg/t3code`) is an open-source desktop, web, and mobile frontend built for developers who run Claude Code, Codex, or other local coding agents and want a structured visual workspace instead of juggling raw terminal panes. Rather than replacing your underlying CLI agent, T3 Code wraps local sessions in a dedicated interface where you can inspect file diffs, switch between active repository threads, monitor long test runs, and approve tool calls from your laptop, browser, or phone.

Network access is something you turn on: enable **Network access** in the desktop app (or run `t3 up --lan`) to accept connections from your local network and tailnet, pair each device with a one-time link from `t3 pair`, or use T3 Connect to reach your machine from other devices without router setup (up to 3 linked machines per account).

## Key Capabilities
* **Multi-agent session management:** Run and switch between Claude Code and Codex sessions across multiple repositories without losing terminal scrollback or confusing which branch a pane is editing.
* **Cross-device monitoring:** Review proposed code edits, read build logs, and approve or reject shell commands from desktop, local web browser, or mobile.
* **Opt-in remote access:** LAN access, device pairing and T3 Connect are all switched on by you; a pairing link authorizes a device for future connections.
* **Cleaner diff and log auditing:** Separates file patches, command stdout, and conversation turns so large multi-file refactors are easier to verify before committing.

## Install Command
```bash
brew install --cask t3-code
```
*Alternative (quick trial without Homebrew):* `npx t3@latest`. Installing via Homebrew is strongly recommended so desktop versions remain pinned and easier to audit between releases.

## Raw Terminal vs. T3 Code
| Dimension | Raw Terminal (`claude` CLI) | T3 Code (`pingdotgg/t3code`) |
| :--- | :--- | :--- |
| **Memory overhead** | Minimal (ideal for 8GB RAM laptops) | Moderate desktop/web UI overhead |
| **Multi-repo visibility** | Requires `tmux` or multiple terminal tabs | Unified sidebar across repos & threads |
| **Diff inspection** | Inline ANSI text in scrollback | Structured side-by-side / collapsible diffs |
| **Mobile approval** | Requires SSH client + `tmux` attach | Opt-in LAN pairing or remote relay |

## When to Use vs. When to Skip
* **Use T3 Code** if you orchestrate parallel coding sessions across several repositories, pair agents with Git worktrees, or want mobile visibility into long builds.
* **Skip T3 Code** if you develop strictly over locked-down SSH servers, rely on custom terminal-only `tmux` workflows, or want zero extra background RAM usage on a constrained machine.

## Safety & Permissions Note
Because T3 Code acts as a control plane for local coding agents, any session you approve can execute arbitrary shell commands, modify repository files, and read local environment variables. Leave network access off on public Wi-Fi, treat pairing links like passwords (the docs say a pairing code is all that keeps other devices out), and use a fresh one-time link for each new device.

## Related Skills & Guides
Pair T3 Code with [Best Claude Code Skills for Git & GitHub](/best/git/) for safer branch isolation, [RTK (Rust Token Killer)](/skills/rtk/) to compress noisy CLI logs, and our [Claude Code code review guide](/how-to/claude-code-code-review/).

## FAQ
**Does T3 Code replace Claude Code or require a separate API key?**
No. T3 Code is a visual frontend that connects to your existing local Claude Code or Codex installation, reusing the authentication and local environment you already configured.

**Is T3 Code safe to use on public Wi-Fi?**
Keep **Network access** off on networks you do not trust. Once you enable it, other devices on the network can reach T3 Code and only a pairing code keeps them out.

**Why install T3 Code with Homebrew instead of `npx t3@latest`?**
Running `brew install --cask t3-code` pins the installed desktop binary to a known release instead of fetching unreviewed code from npm on every launch.
