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
[`MODEL.md`](MODEL.md) explains every equation.

## Status

The colony model ([`colony.py`](src/beemodel/colony.py)) and its graphs work. It is
not calibrated yet: see MODEL.md section 6. The other functions that raise
`NotImplementedError` are still to write; their tests are skipped until then.
`castes.py`, `steady_state.py`, and `transient.py` are stubs for the full Torres
model, which our model replaces. Keep them only if you want to compare the two.

| File | What goes in it | Paper |
| --- | --- | --- |
| [`colony.py`](src/beemodel/colony.py) | Our model: buckets stepped day by day (done) | Tables 2, 3; Sec. 3 |
| [`season.py`](src/beemodel/season.py) | `s(t)`, `B0(t)`: seasonal egg laying (done) | Eqs 14, 32 |
| [`parameters.py`](src/beemodel/parameters.py) | Torres-model inputs, crop data (done; check each) | Tables 2, 3, 6 |
| [`castes.py`](src/beemodel/castes.py) | `caste_totals`: sum age classes into E, L, P, N, Q, H, F | Table 7, Eq 16 |
| [`steady_state.py`](src/beemodel/steady_state.py) | `steady_state`: long-run colony from geometric series | Section 1 |
| [`transient.py`](src/beemodel/transient.py) | `derivatives`, `simulate`: the colony over time | Section 2 |
| [`sensitivity.py`](src/beemodel/sensitivity.py) | `elasticity`: rank inputs by effect | Section 3.1 |
| [`pollination.py`](src/beemodel/pollination.py) | `hives_needed` for the 20-acre field | — |
| [`plotting.py`](src/beemodel/plotting.py), [`cli.py`](src/beemodel/cli.py) | Figures for the report (done) | — |

Next: calibrate the colony model, then write `sensitivity.py` and `pollination.py`.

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
