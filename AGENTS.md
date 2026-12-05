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
3. Present choices as suggestions with their trade-offs. The students decide.
4. Explain everything plainly enough that a high school student can explain it again.
5. Add an entry to `AI-USE.md` for every piece of help: date, tool, what it did, and
   what the students must check.

## Project

1. The model is the students' whiteboard model, inspired by Torres, Ricoy & Roybal
   (2015), PLoS ONE 10(7): e0130966. Notation: day $i$, stage lengths $t_e, t_l, \dots$,
   daily survival $S$, age classes $e_{k,i}$. Cite the paper by equation and table.
2. Python with uv: `uv sync`, `uv run pytest`, `uv run bees`. Ruff, line length 100.
3. Report: LaTeX in `report/`, built with `latexmk`. Keep the course structure in
   `report/main.tex` and its page limits.
4. Development shell: `nix develop` (or direnv). Git hooks come from `nix/hooks.nix`.
5. Commits: Conventional Commits. Branches: `<type>/<kebab-description>`.

## Writing the math

Every bucket section is a block of math followed directly by the code for it, with no
explanation in between.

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
   (for example $l_{0,i}$), not a new name.
7. Code only the equations the model uses. Name functions after the math symbols
   (`P_e` for $P_{e,i}$).
8. Notation: day $i$; age class $k$; $e_{k,i}, l_{k,i}, \dots$ for age classes;
   $P_{e,i}, P_{l,i}, \dots$ for bucket totals; $S_e, S_l, \dots$ for daily survival;
   $t_e, t_l, \dots$ for days in a stage. Use "bucket" for a stage and "age class"
   for $e_{k,i}$. Nothing is laid before day 0.
9. Use test numbers until the model works; each real value needs a source the
   students choose.
10. Each code block in the report is copied from `src/beemodel/model.py` and starts
    with a comment linking to those lines on GitHub, e.g.
    `# https://github.com/anshulnoori/need-for-bees/blob/main/src/beemodel/model.py#L4-L9`.
    Update the line numbers whenever `model.py` changes.
