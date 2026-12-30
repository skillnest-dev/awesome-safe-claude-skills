# CLAUDE.md — any project
<!-- Starter template from the SkillNest Starter Pack for Claude Code (https://skillnest.dev/starter-pack/).
     Replace every <placeholder>, delete sections you don't need, keep it short (Anthropic suggests under 200 lines; shorter is better).
     Tip: run /init first, then merge the parts of this file that /init didn't find. -->

## Project
- <One sentence: what this project does and who uses it.>
- Main language: <language + version>. Package manager: <npm / pnpm / uv / poetry / cargo>.

## Commands
- Install: `<install command>`
- Run locally: `<dev command>`
- Test (all): `<test command>`
- Test (one file): `<single-test command, e.g. npm test -- path/to/file>`
- Lint + format: `<lint command>` then `<format command>`

## Where things live
- `<src/>`: application code
- `<tests/>`: tests, mirroring the `src/` layout
- `<docs/>`: user-facing docs; update them when behaviour changes

## How to work here
- Before finishing a task, run the tests for the files you changed (`<single-test command>`), then `<lint command>`.
- Keep changes small and focused on the request. Don't refactor unrelated code in the same change.
- When a requirement is unclear, ask one question instead of guessing.
- Don't add a new dependency without saying why and asking first.

## Code style
- <Indentation, e.g. 2 spaces>; <quote style>; max line length <100>.
- Name things for what they do; no abbreviations except <list common ones>.
- Errors: <how errors are handled and logged in this project>.

## Never
- Never commit secrets. Config comes from environment variables listed in `<.env.example>`.
- Never edit generated files in `<path/to/generated>`; change the source and regenerate.
- Never run destructive commands (`rm -rf`, `git push --force`, database resets) without asking.
