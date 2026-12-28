---
url: https://skillnest.dev/skills/embedded-debugger-mcp/
title: "Embedded Debugger MCP: Debug Microcontrollers with Claude Code"
description: "A Rust MCP server for embedded debugging via probe-rs or OpenOCD: probes, breakpoints, memory, flashing, RTT logs and crash diagnosis for Claude Code. Build and use."
h1: "Embedded Debugger MCP: AI-Assisted Microcontroller Debugging"
repo: "Adancurusul/embedded-debugger-mcp"
---

# Embedded Debugger MCP: AI-Assisted Microcontroller Debugging

## What it does
Embedded Debugger MCP (Adancurusul/embedded-debugger-mcp) is a Rust server that lets Claude Code and other AI assistants debug real microcontroller hardware. It talks to the board through either probe-rs (native) or OpenOCD (through the GDB remote serial protocol), chosen when you connect, and exposes one MCP tool set for both. It also ships a small CLI and a bundled skill for a command-driven workflow without setting up an MCP client first. Docs are in English and Chinese.

## Tools it gives the agent
* probe discovery and target connection;
* core control: halt, run, step and reset;
* memory reads and writes, and breakpoints;
* flash programming;
* RTT communication, with optional defmt decoding when you pass the firmware ELF;
* crash diagnosis with `diagnose_fault` and `unwind_exception`.

It is validated on a real ESP32-S3, and supports STM32U3 through probe-rs 0.32 (connect with a package name such as `STM32U375CETx`).

## Build
```bash
git clone https://github.com/adancurusul/embedded-debugger-mcp.git
cd embedded-debugger-mcp
cargo build --release
```
Then register the binary as an MCP server in Claude Code, or use the CLI commands for environment checks, probe listing and serving.

## Be careful with hardware
An agent that can flash firmware and write memory can also brick a board or drive outputs unexpectedly. Disconnect anything a wrong pin state could damage, keep a known-good firmware image, and approve flash and write operations yourself.
