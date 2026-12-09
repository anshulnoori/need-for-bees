# need-for-bees

Our solution to [2022 HiMCM Problem A: The Need for Bees](https://www.contest.comap.com/highschool/contests/himcm/2022_Problems/2022_HiMCM_Problem_A.pdf):

1. a model of a honeybee colony's population over time;
2. a sensitivity analysis of what affects colony size most;
3. the number of hives needed to pollinate a 20-acre (81,000 m²) field;
4. a one-page infographic.

Our colony model is the one from our whiteboard: buckets of eggs, larvae, pupae,
workers, and foragers, stepped one day at a time. It is inspired by Torres, Ricoy &
Roybal (2015), "[Modeling Honey Bee Populations](https://doi.org/10.1371/journal.pone.0130966)",
_PLoS ONE_ 10(7): e0130966, and takes its default values from that paper.


## Status

We are rebuilding the colony model from scratch, one section at a time: math first,
then code in `src/beemodel/`: `fitting.py`, `temperature.py`, `brood.py`, `adults.py`, `drones.py`. Earlier versions are in the Git history.
`season.py`, `parameters.py`, and the stubs for the full Torres model are still here.

## Setup

With Nix (flakes enabled) and [direnv](https://direnv.net):

```sh
direnv allow        # or: nix develop
uv sync             # install NumPy, SciPy, Matplotlib, pytest, ruff from uv.lock
```

The dev shell provides Python 3.14, uv, TeX Live, and the Git hooks. Without Nix,
install [uv](https://docs.astral.sh/uv/) and a TeX distribution with `latexmk` and
`biber`, then run `uv sync`.

## Commands

```sh
uv run pytest                   # tests; stubs show as "skipped"
uv run pytest -m calibration    # compare the model with measured colony sizes
uv run bees                     # run the model, write report/figures/*.pdf
cd report && latexmk            # build report/build/main.pdf and infographic.pdf
nix build .#report              # same, from a clean checkout, into result/
nix flake check                 # formatting, hooks, tests, as the pre-push hook does
nix fmt                         # format everything
```

## Report

[`report/main.tex`](report/main.tex) follows the course structure: cover page, AI
Use Statement (under 1 page), Executive Summary (at most 1 page), table of contents,
main report (about 8–20 pages), infographic, references, appendices. Red
`[placeholders]` mark text to write. The build warns with `Page limit` when a part
is outside its limits; HiMCM also caps the whole PDF at 25 pages, which is checked
too.

## Git conventions

1. Commit messages follow [Conventional Commits](https://www.conventionalcommits.org),
   checked by commitizen: `feat(model): add seasonal egg laying`.
2. Branches are `main` or `<type>/<kebab-description>`, such as `feat/steady-state`,
   checked before each push.
3. Before each commit: treefmt (ruff, alejandra, prettier, shfmt), statix, deadnix,
   gitleaks, shellcheck. Before each push: `nix flake check`.

## AI use

AI use is allowed but must be cited. Log every use in [`AI-USE.md`](AI-USE.md) as
it happens; the report's AI Use Statement summarizes it.
