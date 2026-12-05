"""Colony model, one bucket at a time. Each block matches a section of the report."""

# Eggs
E, S_e, t_e = 100, 0.9, 3


def P_e(i):
    n = min(i + 1, t_e)
    return E * (1 - S_e**n) / (1 - S_e)


# Larvae
S_l, t_l = 0.8, 5


def P_l(i):
    n = max(0, min(i - t_e + 1, t_l))
    return E * S_e**t_e * (1 - S_l**n) / (1 - S_l)


# Pupae
S_p, t_p = 0.95, 4


def P_p(i):
    n = max(0, min(i - t_e - t_l + 1, t_p))
    return E * S_e**t_e * S_l**t_l * (1 - S_p**n) / (1 - S_p)
