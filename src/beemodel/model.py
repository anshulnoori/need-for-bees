def E(i):
    return 1500 if i >= 0 else 0


S_e, t_e = 0.97, 3


def P_e(i):
    return sum(E(i - k) * S_e**k for k in range(t_e))


S_l, t_l = 0.99, 5


def P_l(i):
    return sum(E(i - t_e - k) * S_e**t_e * S_l**k for k in range(t_l))


S_p, t_p = 0.999, 12


def P_p(i):
    return sum(E(i - t_e - t_l - k) * S_e**t_e * S_l**t_l * S_p**k for k in range(t_p))
