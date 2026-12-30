# CLAUDE.md — CLI tool or library
<!-- Starter template from the SkillNest Starter Pack for Claude Code (https://skillnest.dev/starter-pack/).
     Works for a published package (npm, PyPI, crates.io) or a command-line tool. -->

## Project
- <What it does, in one sentence, and who installs it.>
- Language: <TypeScript / Python / Rust / Go> <version>. Published as `<package-name>` on <registry>.

## Commands
- Build: `<build command>`
- Tests: `<test command>` · one test: `<single-test command>`
- Lint + format: `<lint command>` · `<format command>`
- Try the CLI locally: `<run command>` (e.g. `node dist/cli.js --help`, `uv run mytool --help` or `cargo run -- --help`)

## Where things live
- `<src/>`: library code · `<src/cli>`: argument parsing only, calls into the library.
- `<tests/>`: unit tests · `<tests/fixtures/>`: sample inputs.
- `CHANGELOG.md`: every user-visible change gets a line under "Unreleased".

## How to work here
- The public API is a contract: changing a function signature, flag, output format or exit code is a breaking change. Say so and ask first.
- New flags need `--help` text, a test and a CHANGELOG line.
- Errors go to stderr with a non-zero exit code; normal output goes to stdout so it can be piped.
- Run the full test suite and the lint command before saying a task is done.

## Code style
- Don't add a dependency without asking; use the standard library when it covers the need.
- Pure functions in the library; side effects (files, network, env) at the edges.
- Docstrings / doc comments on every exported item, with one usage example.

## Never
- Never bump the version or publish; releases are done by <maintainer / CI>.
- Never change behaviour silently to make a test pass; fix the code or ask about the test.
