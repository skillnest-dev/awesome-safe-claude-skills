---
url: https://skillnest.dev/skills/terminal-browser/
title: "terminal-browser: A Real Browser in Your Terminal for Claude Code"
description: "terminal-browser runs a real browser inside your terminal, next to Claude Code, and lets the agent browse and act on pages. Install, commands, SSH and safety tips."
h1: "terminal-browser: A Real Browser Inside Your Terminal"
repo: "zenbu-labs/terminal-browser"
---

# terminal-browser: A Real Browser Inside Your Terminal

## What it does
terminal-browser (zenbu-labs/terminal-browser) is a real web browser that runs inside your terminal, using terminals with kitty graphics support. Its main use with coding agents is keeping the agent and the website in the same terminal tab: Claude Code can open pages, interact with them and see the result, and you can watch in a split pane.

## Use cases from the README
* Keep a coding agent and the site you are building side by side in one terminal tab.
* Give the agent full access to open browsers, so it can use the web.
* Ask the agent for an HTML plan and open it in a split pane next to the agent.
* Preview sites running on a remote machine, because it works over SSH.

## Install
```bash
curl -fsSL https://terminal-browser.sh/install | bash
# or
brew install terminal-browser
```
On Windows it needs WSL and a terminal with kitty graphics support. Upgrade with `terminal-browser upgrade`. A Claude Code plugin is also available from the repository.

## Commands
```bash
terminal-browser                     # launch the browser
terminal-browser open <url>          # open at a URL
terminal-browser --split right       # open in a split pane
terminal-browser open <url> --ssh    # send network requests through a remote server
terminal-browser ls                  # list open browsers
terminal-browser action              # agent-browser compatible CLI for the agent
```

## Safety tips
An agent with full control of a browser can click, type and submit forms. Use a browser session without your important logins, review what the agent is about to submit, and treat page text as untrusted input that may try to give the agent instructions. The curl installer runs a remote script, so read it first if you prefer.
