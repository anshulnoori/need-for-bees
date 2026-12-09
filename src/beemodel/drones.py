from beemodel.brood import E

# Drones

S_d = 1.0
t_d = 54


def delta(i: int) -> float:
    return 0.0


def P_d(i: int) -> float:
    return sum(delta(i - k) * E(i - k) * S_d**k for k in range(t_d))
