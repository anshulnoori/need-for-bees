# Our colony model, line by line

This explains the math in [`src/beemodel/colony.py`](src/beemodel/colony.py), which
codes the model from our whiteboard. It is inspired by Torres, Ricoy & Roybal (2015),
"Modeling Honey Bee Populations", _PLoS ONE_ 10(7): e0130966, but is simpler: no
pheromone, nurse, or food terms.

Run it with `uv run bees`. That prints the peak and writes the graphs to
`report/figures/`.

## 1. Buckets and age classes

Bees go through buckets: eggs → larvae → pupae → workers → foragers → death. We have
one queen and leave out drones.

Each bucket is split into **daily age classes**, like the $e_0, e_1, e_2, \dots$ boxes
on the board. In the code, `eggs[k]` is the number of eggs that are $k$ days old.

| Board | Code | Meaning |
| --- | --- | --- |
| $i$ | `day` | day of the year (Jan 1 = 1); the run starts on day 60, Mar 1 |
| $E_i$ | `E` | eggs the queen lays on day $i$ |
| $P_e, P_l, P_p, P_w, P_f$ | `P_e` … `P_f` | bees in each bucket on day $i$ |
| $t_e, t_l, t_p$ | `t_e`, `t_l`, `t_p` | days spent as egg, larva, pupa (fixed) |
| $t_w$ | `t_w` | worker age when it becomes a forager (fixed at 21 days for now) |
| $t_f$ | `t_f` | longest a forager lives |
| $S_e, S_l, S_p, S_w, S_f$ | `S_e` … `S_f` | daily survival rate in each bucket |
| $D = 1 - S$ | — | daily death rate |

## 2. What happens each day

Each day, every bucket does the same thing (the function `advance`):

1. Yesterday's age class $k$ survives one day and becomes today's class $k+1$, so it
   is multiplied by $S$.
2. Yesterday's oldest class survives one day and **leaves** for the next bucket.
3. Today's class 0 holds the new arrivals.

So a bee that is $k$ days into a stage has survived $k$ days of that stage, and has
been multiplied by $S^k$.

### Eggs

Eggs laid on day $i$ are $E_i$ on day $i$, $E_i S_e$ the next day, then $E_i S_e^2$,
and so on. Adding up the $t_e$ age classes:

$$P_{e,i} = \sum_{k=0}^{t_e-1} E_{i-k}\, S_e^{k}$$

Eggs laid on day $i$ hatch on day $i + t_e$, and $E_i S_e^{t_e}$ of them are still
alive. This is the board's "$i + t_e$: $E_i S_e^{t_e}$".

### Larvae (the board's equation)

$$L_i = L_{i-1} S_l \;-\; E_{i-t_e-t_l}\, S_e^{t_e} S_l^{t_l} \;+\; E_{i-t_e}\, S_e^{t_e}$$

Read it term by term:

1. $L_{i-1} S_l$: yesterday's larvae, after one more day of survival.
2. $-E_{i-t_e-t_l} S_e^{t_e} S_l^{t_l}$: the oldest larvae, which become pupae today.
   They were laid $t_e + t_l$ days ago, survived $t_e$ days as eggs and $t_l$ days as
   larvae.
3. $+E_{i-t_e} S_e^{t_e}$: eggs that hatch today.

This is correct when $S_e$ and $S_l$ stay the same every day (see section 5). The
test `test_larvae_match_whiteboard_recursion` checks that the bucket code gives
exactly this $L_i$.

The board's other way of writing the hatching term, $P_e(t_e-1)\cdot S_e$, means
"**yesterday's** oldest egg class, times one more day of survival". Yesterday's age
$t_e - 1$ class is $E_{i-1-(t_e-1)} S_e^{t_e-1} = E_{i-t_e} S_e^{t_e-1}$, and times
$S_e$ that is $E_{i-t_e} S_e^{t_e}$, the same term. In the code it is
`hatched = eggs[-1] * S_e`, taken before the eggs move forward.

### Pupae (added)

The same pattern, one stage later:

$$P_{p,i} = P_{p,i-1} S_p - E_{i-t_e-t_l-t_p}\, S_e^{t_e} S_l^{t_l} S_p^{t_p} + E_{i-t_e-t_l}\, S_e^{t_e} S_l^{t_l}$$

### Workers

Pupae that finish become workers. If $t_w$ were fixed, the pattern would repeat
again:

$$P_{w,i} = P_{w,i-1} S_w \;-\; \underbrace{E_{i-a-t_w}\, S_e^{t_e} S_l^{t_l} S_p^{t_p} S_w^{t_w}}_{\text{become foragers}} \;+\; \underbrace{E_{i-a}\, S_e^{t_e} S_l^{t_l} S_p^{t_p}}_{\text{emerge from pupae}}$$

where $a = t_e + t_l + t_p$ is the egg-to-adult time (20 days). The code moves every
worker whose age is $t_w$ or more to the foragers that day:

$$\text{recruits}_i = \sum_{k \ge t_w} w_{k,i}$$

where $w_{k,i}$ is the number of workers aged $k$ on day $i$. In summer this equals the
one cohort above. It is written as "age $t_w$ or more" because workers keep aging
through winter without leaving, and on the first spring day all of those older than
$t_w$ leave together.

In winter (Sep 17 to Mar 5) nobody becomes a forager, and workers survive better
($S_w = 0.99$ instead of $0.985$).

### Foragers

$$P_{f,i} = P_{f,i-1} S_f - (\text{foragers in their last day, } t_f) + \text{recruits}_i$$

A cohort of foragers shrinks like $S_f^k$ with forager age $k$: $1, 0.955, 0.912,
\dots$. This is the decaying curve drawn next to "death" on the board. Foragers still
alive after $t_f = 14$ days die of old age.

### Eggs laid, $E_i$

$$E_i = 1600 \cdot s(i)$$

$s(i)$ is the seasonal curve from Torres et al. (Eq 32): about 0 in winter, peak 1 in
early June. It is coded in `season.s`. The queen lays nothing in winter.

## 3. When do workers become foragers? ($t_w$)

For now $t_w = 21$ days every day (Torres Table 2). The board says $t_w$ "depends on"
the colony; the group is still working out that rule, so the code does not include
one yet.

## 4. Default values

| Value | Default | Source |
| --- | --- | --- |
| $t_e, t_l, t_p$ | 3, 5, 12 days | Torres Table 2 |
| $t_w$, $t_f$ | 21, 14 days | Torres Table 2 |
| $S_e, S_l, S_p, S_w, S_f$ | 0.97, 0.99, 0.999, 0.985, 0.955 | Torres Table 3, set I |
| $S_w$ in winter | 0.99 | Torres Section 3 |
| Peak eggs per day | 1,600 | Torres Section 2.5 (from Schmickl & Crailsheim) |
| Seasonal curve $x_1..x_5$ | 385, 30, 36, 155, 30 | Torres Eq 32 |
| Winter | days 260–64 (Sep 17 – Mar 5) | Torres Section 3 |
| Start | Mar 1, 8,000 workers spread over ages 0–20 | Torres Section 3 (age spread is our assumption) |

## 5. Checks

1. **Torres Table 4.** With constant laying (1,500 eggs/day) and no winter, the colony settles at 59,824 bees with 7.3% eggs, 11.2% larvae, 26.0%
   pupae, 39.0% workers, and 16.5% foragers. That is the paper's row I. With every
   $S = 1$, it settles at 82,500 bees (row III).
2. **Board equations.** The egg sum and the larvae recursion above match the code to
   rounding.
3. **Timing.** The first adults appear $t_e + t_l + t_p = 20$ days after the first
   eggs.

Run them with `uv run pytest`.

## 6. Results with the defaults

Graphs (`uv run bees` writes them): `report/figures/populations.pdf` shows every bucket on one
graph, and `stages.pdf` gives one graph per bucket.

1. Adults peak at **34,257 on Jul 2** (day 183). Extension sources say 40,000–60,000;
   research colonies measured 27,000–45,000.
2. Adults fall to **1,345 by the next Mar 1**. Real colonies keep 10,000–20,000
   through winter. With these values our colony would not survive a second year.
3. In spring the colony runs out of adults for a while. Every starting worker has
   reached 21 days and left to forage by Mar 21, so there are **no workers from
   Mar 21 to 25**. The first new adults emerge on Mar 26, 20 days after laying
   restarts. Those foragers then die, so there are **no foragers from Apr 4 to 15**.
   Real colonies show a milder dip ("spring dwindling"). How the group's $t_w$ rule
   handles spring will change this.

`uv run pytest -m calibration` checks points 1 and 2, and both currently fail.
Values to look at first: winter survival (0.99 gives a winter bee an average life of
about 100 days, while the parameter table gives 150–200 days and 0.9947 per day), the
start date and size of the colony, and the peak egg rate.

## 7. What did not hold up on the whiteboard

1. **No pupa stage.** With only eggs → larvae → workers and Torres's $t_e = 3$,
   $t_l = 5$, an egg becomes an adult in 8 days instead of about 20. The code adds a
   pupa bucket ($t_p = 12$). To keep the board's four buckets, set `t_p=0` and make
   "larvae" cover larvae and pupae ($t_l = 17$). Then one $S_l$ has to stand for both
   stages.
2. **The larvae equation needs constant survival.** $S_e^{t_e} S_l^{t_l}$ assumes the
   same $S$ on every one of those days. If $S_l$ changes, for example after a
   pesticide spray, the recursion subtracts the wrong number for the next $t_l$ days.
   The error then fades slowly. In a test where $S_l$ dropped from 0.99 to 0.94, it
   overcounted larvae by up to 9%. Moving buckets day by day, as the code does, stays
   exact.
3. **When $t_w$ varies, the subtract-one-cohort form no longer works.** If $t_w$
   shrinks by a day, two cohorts leave at once. Moving "every worker aged $t_w$ or
   more", as the code does, handles that.
4. **Comb cells and "if egg-age ≥ $t_e$".** A cell stays full until the adult emerges
   (about 20 days), not just until the egg hatches. Comb space is not in the model yet.
5. **2%, 5%, 33%.** These are not in the code because their meaning on the board is
   unclear. Possible readings: drones about 5% of adults, foragers about 1/3 of
   adults. Tell us what they were meant to be.
