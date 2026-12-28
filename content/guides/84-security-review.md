---
url: https://skillnest.dev/skills/security-review/
title: "Claude Code Security Review: Anthropic's GitHub Action for PRs"
description: "Anthropic's claude-code-security-review GitHub Action reviews pull requests for vulnerabilities with Claude and comments on the PR. Workflow YAML, inputs, cautions."
h1: "Claude Code Security Review: AI Security Checks on Pull Requests"
repo: "anthropics/claude-code-security-review"
---

# Claude Code Security Review: AI Security Checks on Pull Requests

## What it does
Claude Code Security Review (anthropics/claude-code-security-review) is Anthropic's GitHub Action that uses Claude Code to look for security vulnerabilities in code changes. On a pull request it reads only the changed files, reasons about what the code does rather than matching patterns, filters likely false positives, and leaves its findings as PR comments. It works with any programming language. Anthropic describes it in its post on automating security reviews with Claude Code.

## Set it up
Add a workflow such as `.github/workflows/security.yml`:
```yaml
name: Security Review
permissions:
  pull-requests: write
  contents: read
on:
  pull_request:
jobs:
  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha || github.sha }}
          fetch-depth: 2
      - uses: anthropics/claude-code-security-review@main
        with:
          comment-pr: true
          claude-api-key: ${{ secrets.CLAUDE_API_KEY }}
```
Store your Anthropic API key as a repository secret named `CLAUDE_API_KEY`.

## Important caution
Anthropic states that the action is **not hardened against prompt injection** and should only review trusted pull requests. A pull request from a stranger can contain text that steers the model. Turn on GitHub's "Require approval for all external contributors" setting so workflows run only after a maintainer has looked at the PR.

## How it fits with other checks
It complements, not replaces, dependency scanners and static analysis. For agent skills and plugins in a repo, the free [SkillNest skill-scan Action](/tools/skill-scan-action/) checks for risky patterns such as credential reads and remote scripts without an API key.

Commands are copied from the project's README; check it for updates before you run them.
