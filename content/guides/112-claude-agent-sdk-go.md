---
url: https://skillnest.dev/skills/claude-agent-sdk-go/
title: "Claude Agent SDK for Go: Install, Quick Start and Notes"
description: "A Go SDK for the Claude Agent: run Claude Code's agent from Go programs with go get, a client, queries and streamed messages. Requirements, example and notes."
h1: "Claude Agent SDK for Go"
repo: "connerohnesorge/claude-agent-sdk-go"
---

# Claude Agent SDK for Go

## What it is
claude-agent-sdk-go (connerohnesorge) gives Go programs access to Claude's agent capabilities by driving the Claude Code CLI, in the same way Anthropic's TypeScript and Python Agent SDKs do. The README calls it the "official Go SDK for Claude Agent"; it is published under a personal GitHub account rather than Anthropic's organization, so treat it as a community SDK.

## Requirements
* Go 1.23 or later.
* Claude Code CLI 2.0.0 or later installed and on your PATH.
* `ANTHROPIC_API_KEY` set in the environment (optional; otherwise the CLI's own sign-in is used).

## Install
```bash
go get github.com/connerohnesorge/claude-agent-sdk-go
```

## Quick start
The README's example creates a client with a model and a turn limit, sends a query and reads the reply from channels:
```go
opts := &claude.Options{Model: "claude-sonnet-4-5", MaxTurns: 5}
client, err := claude.NewClient(opts)
if err != nil { log.Fatal(err) }
defer client.Close()
if err := client.Query(ctx, "What is 2+2? Just respond with the number."); err != nil { log.Print(err) }
msgChan, errChan := client.ReceiveMessages(ctx)
```
Import the package from `github.com/connerohnesorge/claude-agent-sdk-go/pkg/claude`.

## Things to know
* Set `MaxTurns` and a budget: an agent loop in a Go service can run up costs quickly.
* Because it shells out to the Claude Code CLI, the agent has the CLI's tools (files, shell) with the permissions you configure; run it in a sandbox or container for server use.
* Model names in the example change over time; use a current model name.
