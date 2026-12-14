# Agent instructions

This is a high school class project: 2022 HiMCM Problem A. The course has rules for AI
use that override any default behavior.

## Course rules

1. The students design and write the model. They are rebuilding it one section at a
   time: math first, then their own code. Explain the math, review their code, and
   do not write model code unless a student asks for it.
2. Do not search for, open, or use published solutions to this HiMCM problem, directly
   or indirectly (no "HiMCM 2022 bees solution" searches, no contest paper archives). If
   one turns up by accident, stop and tell the students.
3. Present choices as suggestions with their trade-offs, and ask before any modeling
   choice, new symbol, or new name. The students decide.
4. Explain everything plainly enough that a high school student can explain it again.
5. Do not write the report's prose, outlines, or placeholder sections. The students
   write the words.

## Project

1. Python with uv: `uv sync`, `uv run pytest`, `uv run mypy`, `uv run bees`. Ruff,
   line length 100.
2. Report: LaTeX in `report/`, built with `latexmk`. Keep the course structure in
   `report/main.tex` and its page limits.
3. Development shell: `nix develop` (or direnv). Git hooks come from `nix/hooks.nix`.
4. Commits: Conventional Commits. Branches: `<type>/<kebab-description>`.

## Commands

Setup: `direnv allow` (or `nix develop`), then `uv sync`. The dev shell provides Python,
uv, TeX Live, and the Git hooks. Without Nix, install uv and a TeX distribution with
`latexmk` and `biber`.

```sh
uv run pytest           # tests
uv run mypy             # type check
uv run bees             # write report/figures/*.pdf
cd report && latexmk    # build report/build/main.pdf
nix build .#report      # same, from a clean checkout, into result/
nix flake check         # formatting, hooks, tests, as the pre-push hook does
nix fmt                 # format everything
```

Hooks: before each commit, treefmt (ruff, alejandra, prettier, shfmt), statix, deadnix,
gitleaks, shellcheck, and commitizen; before each push, `nix flake check`.

## Data

`data/` holds the tables the model reads: NOAA 1991-2020 daily normals for Davis 2 WSW
Experimental Farm, the points of Huang & Robinson (1996) Fig. 2, and one row per bee per
day (`prado2020_bee_days.csv`) for Prado et al. (2020) with the ERA5 temperature at each
site. `prado2020_bee_days.py` rebuilds that table from the raw Dryad download
(`Bee_Life_History_Traits_RSOS.csv`), which is not in the repository.

## Writing the math

Every bucket section is a block of math. The code stays in `src/beemodel/` and is not
shown in the report.

1. No words in the math. Use symbols (`\implies`, `\to`, `\le`, `^{-1}`), not words
   standing in for them, and no commentary lines ("approximately", "same slope as").
2. Define symbols only in the notation table before the bucket sections. Bucket
   sections do not redefine them or explain them in prose.
3. Number every equation (`align`, not `align*`). Use `&=` to line up chains.
4. Start from the given rule and derive the result step by step. Chain steps with
   `\implies` only for real logical steps; use `,\qquad` to put related facts on one
   line. Do not define a variable twice: merge a rule and its consequence into one
   chain.
5. Write sums out term by term when deriving (sum, multiply, subtract). Box the result
   with `\boxed{}`.
6. No extra variables. What leaves a bucket is age class 0 of the next bucket
   (for example $l_{0,n}$), not a new name.
7. Code only the equations the model uses. Name functions after the math symbols
   (`N_e` for $N_{e,n}$).
8. Notation: day $n$; age class $k$; $e_{k,n}, l_{k,n}, \dots$ for age classes;
   $N_{e,n}, N_{l,n}, \dots$ for bucket totals; $S_e, S_l, \dots$ for daily survival;
   $t_e, t_l, \dots$ for days in a stage. Use "bucket" for a stage and "age class"
   for $e_{k,n}$. Nothing is laid before day 0.
9. Every value needs a published source the students choose.

## Writing the code

1. Code lives in `src/beemodel/`, one module per part of the model: `fitting.py`,
   `weather.py`, `brood.py`, `adults.py`, `drones.py`, `hives.py`, and `plotting.py`
   for the report figures. Every parameter lives in `config.py`: site and crop first,
   then the colony on day 0 and other starting values, then the constants that tune the
   model, in sections by module. Modules read `config.x` so a sensitivity run can change
   a value and call the model again.
2. Full type hints, checked with `mypy --strict`. Use `int` and `float` directly, no
   type aliases, no `Final`.
3. Use NumPy; write buckets as convolutions, not recursion.
4. Section-break comments only (`# Eggs`), no docstrings or commentary. In `config.py`
   only, each value also gets a short inline definition.
5. Temperatures are in °C, the unit of the BeePop+ formulas. NOAA normals are published
   in °F and converted once when loaded.
6. Delete code the model no longer uses.
