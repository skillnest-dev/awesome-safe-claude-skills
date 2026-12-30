# CLAUDE.md — data / analysis / ML (Python)
<!-- Starter template from the SkillNest Starter Pack for Claude Code (https://skillnest.dev/starter-pack/).
     Written for a Python analysis repo with notebooks and scripts. -->

## Project
- <Question this project answers, or the model it trains.>
- Python <3.12>, <pandas / polars>, <scikit-learn / PyTorch>, notebooks in `notebooks/`, environment managed with <uv / conda>.

## Commands
- Environment: `<setup command, e.g. uv sync or conda env create -f environment.yml>`
- Run the pipeline: `<run command, e.g. uv run python -m pipeline.run --config configs/default.yaml>`
- Tests: `<test command, e.g. uv run pytest>`
- Lint + format: `<lint command, e.g. uv run ruff check . && uv run ruff format .>`

## Where things live
- `data/raw/`: original data, read-only. `data/processed/`: outputs the pipeline can rebuild.
- `src/` or `pipeline/`: reusable code. Notebooks import from here instead of copying code.
- `notebooks/`: exploration only; number them (`01-explore.ipynb`).
- `reports/`: figures and results that get shared.

## How to work here
- Write new files to `data/processed/` with a script that can recreate them.
- Set and record random seeds. Note row counts before and after every filter or join.
- When reporting a number, say which data, filter and date range it comes from.
- Charts: label axes with units, start bar charts at zero, and say what each line or bar is.
- Before calling an analysis done, re-run it from a clean state and check the numbers match.

## Code style
- Functions over long notebook cells; anything used twice moves to `src/`.
- Type hints and docstrings on public functions. Paths via `pathlib`, never hard-coded absolute paths.

## Never
- Never modify, move or delete files in `data/raw/`.
- Never commit data files larger than <10 MB> or anything with personal data; they belong in <storage location>.
- Never print or log rows containing personal data; use counts or masked samples.
- Never commit notebooks with outputs; clear them first (`nbstripout` or `jupyter nbconvert --clear-output --inplace`).
- Never present a result from a sample or a failed run as final; say what it is.
