from pathlib import Path

# Site: NOAA station and location

data = Path(__file__).parents[2] / "data"  # folder with the station file and fitted data
station = "USC00042294.csv"  # NOAA 1991-2020 daily normals, Davis 2 WSW Exp Farm, CA
lat = 38.5350  # station latitude (degrees north)
rain = "DLY-PRCP-PCTALL-GE010HI"  # NOAA column: percent of days with >= 0.10 in of rain

# Crop and field: almond

phi = 0.995  # share of foragers working the crop
v = 2400.0  # flowers one forager visits per day
rho = 2e6  # flowers per acre
q = 2.0  # visits each flower needs per day
A_0 = 20.0  # field area (acres)

# Weather fit

H = 3  # number of waves in the Fourier fit of T_n

# Brood

S_e = 0.97  # daily survival of an egg
t_e = 3  # days as an egg
S_l = 0.99  # daily survival of a larva
t_l = 5  # days as a larva
S_p = 0.999  # daily survival of a pupa
t_p = 12  # days as a pupa

# Workers and foragers

S_w = 0.985  # daily survival of a worker
S_f = 1 - 1 / 7.4  # daily survival of a forager on a flying day
T_min = 10.0  # lowest mean temperature at which bees fly (C)
r_bar = 1 / (1 + 2.3)  # forager share of adults in a healthy colony

# Drones

S_d = 1.0  # daily survival of a drone
t_d = 54  # days as a drone
