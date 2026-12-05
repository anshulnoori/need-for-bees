"""Colony model, one bucket at a time. Each block matches a section of the report.

Values: Torres, Ricoy & Roybal (2015), PLoS ONE 10(7): e0130966.
E from Table 4 (E_0 = 1500); t from Table 2; S from Table 3, row I.
"""

# Eggs
E, S_e, t_e = 1500, 0.97, 3


def P_e(i):
    n = min(i + 1, t_e)
    return E * (1 - S_e**n) / (1 - S_e)


# Larvae
S_l, t_l = 0.99, 5


def P_l(i):
    n = max(0, min(i - t_e + 1, t_l))
    return E * S_e**t_e * (1 - S_l**n) / (1 - S_l)


# Pupae
S_p, t_p = 0.999, 12


def P_p(i):
    n = max(0, min(i - t_e - t_l + 1, t_p))
    return E * S_e**t_e * S_l**t_l * (1 - S_p**n) / (1 - S_p)
