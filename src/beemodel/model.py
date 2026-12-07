def E(i):
    return 1500 if i >= 0 else 0


def delta(i):
    return 0


S_e, t_e = 0.97, 3


def P_e(i):
    return sum((1 - delta(i - k)) * E(i - k) * S_e**k for k in range(t_e))


S_l, t_l = 0.99, 5


def P_l(i):
    return sum((1 - delta(i - t_e - k)) * E(i - t_e - k) * S_e**t_e * S_l**k for k in range(t_l))


S_p, t_p = 0.999, 12


def P_p(i):
    return sum(
        (1 - delta(i - t_e - t_l - k)) * E(i - t_e - t_l - k) * S_e**t_e * S_l**t_l * S_p**k
        for k in range(t_p)
    )


S_w = 0.985


def t_w(i):
    return 21


def w_0(i):
    return (
        (1 - delta(i - t_e - t_l - t_p)) * E(i - t_e - t_l - t_p) * S_e**t_e * S_l**t_l * S_p**t_p
    )


def w_i(w, i):
    w = [w_0(i)] + [S_w * x for x in w]
    return w[: t_w(i)], sum(w[t_w(i) :])


S_f = 0.955


def t_f(i):
    return 14


def f_i(f, f_0, i):
    f = [f_0] + [S_f * x for x in f]
    return f[: t_f(i)]


def P_w_P_f(days):
    w, f, P_w, P_f = [], [], [], []
    for i in range(days):
        w, f_0 = w_i(w, i)
        f = f_i(f, f_0, i)
        P_w.append(sum(w))
        P_f.append(sum(f))
    return P_w, P_f


S_d, t_d = 1, 54


def P_d(i):
    return sum(delta(i - k) * E(i - k) * S_d**k for k in range(t_d))
