# Agent instructions

This is a high school class project: 2022 HiMCM Problem A. The course has rules for AI
use that override any default behavior.

## Course rules

1. The students design the model. Code only what they ask for, by name, and explain
   every line of math in `MODEL.md` so they can defend it. Do not implement other
   functions that raise `NotImplementedError` in `src/beemodel/` unprompted.
2. Do not search for, open, or use published solutions to this HiMCM problem, directly
   or indirectly (no "HiMCM 2022 bees solution" searches, no contest paper archives). If
   one turns up by accident, stop and tell the students.
3. Present choices as suggestions with their trade-offs. The students decide.
4. Explain everything plainly enough that a high school student can explain it again.
5. Add an entry to `AI-USE.md` for every piece of help: date, tool, what it did, and
   what the students must check.

## Project

1. The model is the students' whiteboard model (`colony.py`, notation in `MODEL.md`),
   inspired by Torres, Ricoy & Roybal (2015), PLoS ONE 10(7): e0130966. Keep the
   whiteboard notation; cite the paper's equations and tables by number.
2. Python with uv: `uv sync`, `uv run pytest`, `uv run bees`. Ruff, line length 100.
3. Report: LaTeX in `report/`, built with `latexmk`. Keep the course structure in
   `report/main.tex` and its page limits.
4. Development shell: `nix develop` (or direnv). Git hooks come from `nix/hooks.nix`.
5. Commits: Conventional Commits. Branches: `<type>/<kebab-description>`.
