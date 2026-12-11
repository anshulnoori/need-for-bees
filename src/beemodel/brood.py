import numpy as np
from numpy.typing import NDArray

# Eggs

S_e = 0.97
t_e = 3


def E(i: int) -> float:
    # Placeholder until the egg-laying model is done: BEEPOP's temperature and
    # day-length factors (DeGrandi-Hoffman et al. 1989), no forager factor or queen aging.
    from beemodel.drones import D
    from beemodel.temperature import T

    if i < 0:
        return 0.0
    D_i = float(D(np.array([i]))[0])
    m_T = np.clip(-0.000185185 * T(i) ** 2 + 0.0396296 * T(i) - 1.057519, 0, 1)
    m_D = 0.0 if D_i <= 9.5 else np.clip(7.889 * np.log10(0.1 * (D_i + 0.3)), 0, 1)
    return float(2000 * m_T * m_D)


def e_0(days: int) -> NDArray[np.float64]:
    return np.array([E(i) for i in range(days)])


def P_e(days: int) -> NDArray[np.float64]:
    return np.convolve(e_0(days), S_e ** np.arange(t_e))[:days]


def l_0(days: int) -> NDArray[np.float64]:
    return np.convolve(e_0(days), np.r_[np.zeros(t_e), S_e**t_e])[:days]


# Larvae

S_l = 0.99
t_l = 5


def P_l(days: int) -> NDArray[np.float64]:
    return np.convolve(l_0(days), S_l ** np.arange(t_l))[:days]


def p_0(days: int) -> NDArray[np.float64]:
    return np.convolve(l_0(days), np.r_[np.zeros(t_l), S_l**t_l])[:days]


# Pupae

S_p = 0.999
t_p = 12


def P_p(days: int) -> NDArray[np.float64]:
    return np.convolve(p_0(days), S_p ** np.arange(t_p))[:days]


def w_0(days: int) -> NDArray[np.float64]:
    return np.convolve(p_0(days), np.r_[np.zeros(t_p), S_p**t_p])[:days]
