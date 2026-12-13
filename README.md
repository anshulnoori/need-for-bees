# need-for-bees

Our solution to [2022 HiMCM Problem A: The Need for Bees](https://www.contest.comap.com/highschool/contests/himcm/2022_Problems/2022_HiMCM_Problem_A.pdf):

1. a model of a honeybee colony's population over time;
2. a sensitivity analysis of what affects colony size most;
3. the number of hives needed to pollinate a 20-acre (81,000 m²) field;
4. a one-page infographic.

Our colony model is the one from our whiteboard: buckets of eggs, larvae, pupae,
workers, foragers, and drones, stepped one day at a time. It is inspired by Torres,
Ricoy & Roybal (2015), "[Modeling Honey Bee Populations](https://doi.org/10.1371/journal.pone.0130966)",
_PLoS ONE_ 10(7): e0130966.

## Status

We are building the model one section at a time: math first, then code.

| Part | Module | State |
| --- | --- | --- |
| Temperature $T_n$ (Fourier fit to NOAA normals, Davis, CA) | `weather.py` | done |
| Rain probability $R_n$ (NOAA normals, Davis, CA) | `weather.py` | done |
| Worker-to-forager curve $h_w$ (age and temperature, Prado et al. 2020) | `fitting.py` | demand still to add |
| Eggs, larvae, pupae | `brood.py` | done; egg-laying rate $E_n$ from BeePop+ temperature and day length |
| Workers and foragers | `adults.py` | done |
| Drones | `drones.py` | done |
| Hives for a 20-acre field (almond worked example) | `hives.py` | done; foragers passed in |
| Report figures | `plotting.py` | fitted curves |
| Parameters (site, crop, day-0 colony, survival, stage lengths) | `config.py` | done |
| Colony on day 0 (bucket totals spread over ages) | `start.py` | done |

Still to do: the egg-laying rate, the sensitivity analysis, the
infographic, and testing the model against measured colonies.

## Setup

With Nix (flakes enabled) and [direnv](https://direnv.net):

```sh
direnv allow        # or: nix develop
uv sync             # install NumPy, SciPy, Matplotlib, pytest, ruff, mypy from uv.lock
```

The dev shell provides Python 3.14, uv, TeX Live, and the Git hooks. Without Nix,
install [uv](https://docs.astral.sh/uv/) and a TeX distribution with `latexmk` and
`biber`, then run `uv sync`.

## Commands

```sh
uv run pytest           # tests
uv run mypy             # type check
uv run bees             # write report/figures/*.pdf
cd report && latexmk    # build report/build/main.pdf
nix build .#report      # same, from a clean checkout, into result/
nix flake check         # formatting, hooks, tests, as the pre-push hook does
nix fmt                 # format everything
```

## Data

`data/` holds the tables the model reads: NOAA 1991–2020 daily normals for Davis
2 WSW Experimental Farm, the points of Huang & Robinson (1996) Fig. 2, and one row
per bee per day (`prado2020_bee_days.csv`) for the RFID study of Prado et al. (2020),
with the ERA5 temperature at each site.

`prado2020_bee_days.py` rebuilds that table from the raw Dryad download
(`Bee_Life_History_Traits_RSOS.csv`), which is not in the repository.

## Report

[`report/main.tex`](report/main.tex) follows the course structure: cover page, AI
Use Statement (under 1 page), main report (about 8–20 pages), and references. Red
`[placeholders]` mark text to write. The build warns with `Page limit` when a part
is outside its limits; HiMCM also caps the whole PDF at 25 pages, which is checked
too.

## Git conventions

1. Commit messages follow [Conventional Commits](https://www.conventionalcommits.org),
   checked by commitizen: `feat(model): add seasonal egg laying`.
2. Branches are `main` or `<type>/<kebab-description>`, such as `feat/egg-laying`,
   checked before each push.
3. Before each commit: treefmt (ruff, alejandra, prettier, shfmt), statix, deadnix,
   gitleaks, shellcheck. Before each push: `nix flake check`.

## AI use

AI use is allowed but must be cited. The report's AI Use Statement says which tools
we used, what they did, and how we checked their work.
