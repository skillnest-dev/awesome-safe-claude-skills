---
url: https://skillnest.dev/skills/cleanyourtv/
title: "CleanYourTV: Remove Android TV Ads and Tracking with Claude Code"
description: "CleanYourTV has Claude Code or another coding agent strip ads, telemetry and bloat from an Android or Google TV over ADB, with no root and a one-line restore."
h1: "CleanYourTV: De-Bloat an Android TV with a Coding Agent"
repo: "Gathin23/cleanyourtv"
---

# CleanYourTV: De-Bloat an Android TV with a Coding Agent

## What it does
CleanYourTV (Gathin23/cleanyourtv) started as a fix for the author's parents' TV. It uses the same debug bridge (ADB) that Android phones have to clean up an Android TV or Google TV in three steps:
1. **Back up** the list of installed packages and settings.
2. **Disable** the maker's telemetry, ad services, content rows and preloaded apps with `pm disable-user`. Nothing is uninstalled.
3. **Install** a small native launcher and make it the home screen.

No root, no cable and nothing deleted, and a restore script can undo every step. Because bloat differs by brand, the prompt has your coding assistant find it on your TV and ask before disabling anything you might use.

## What you need
* An Android TV or Google TV on the same Wi-Fi as your computer, with USB debugging turned on in developer options.
* A computer with Python 3, a JDK from 17 to 22 and Android SDK platform 34 with build-tools 34 (the assistant builds the launcher there).
* A coding assistant such as Claude Code, Codex or Gemini CLI. The README says it takes about fifteen minutes.

Without an assistant, the "Doing it by hand" section has the same steps as commands. Samsung, LG, Roku, Vizio and Hisense VIDAA TVs are not Android, so CleanYourTV cannot run there; the site explains how to turn tracking off with the remote instead.

## Safety notes
* Only cleanyour.tv and the GitHub repo are official. The project publishes no app store app, and similar domains are not run by it.
* ADB access gives the computer full control of the TV. Allow it only for your own computer and turn USB debugging off when you are done.
* After a firmware update the maker may re-enable apps; the README has a section on running it again.
