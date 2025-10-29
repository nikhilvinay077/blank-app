import numpy as np
from .constants import AIR_DENSITY, WATER_DENSITY, CD_WIND_TRANSVERSE, CD_WIND_LONGITUDINAL, CD_CURRENT
from .geometry import angle_to_unit

def wind_force(wind_speed_knots, wind_dir_from_deg, A_long, A_trans):
    V = wind_speed_knots * 0.514444
    u_to = -angle_to_unit(wind_dir_from_deg)   # “from” → reverse
    Fx_mag = 0.5 * AIR_DENSITY * CD_WIND_TRANSVERSE  * A_trans * V**2 * abs(u_to[0])
    Fy_mag = 0.5 * AIR_DENSITY * CD_WIND_LONGITUDINAL * A_long  * V**2 * abs(u_to[1])
    Fx = Fx_mag * np.sign(u_to[0]);  Fy = Fy_mag * np.sign(u_to[1])
    return np.array([Fx, Fy])

def current_force(current_speed_knots, current_dir_from_deg, A_long_sub, A_trans_sub):
    V = current_speed_knots * 0.514444
    u_to = -angle_to_unit(current_dir_from_deg)
    Fx_mag = 0.5 * WATER_DENSITY * CD_CURRENT * A_trans_sub * V**2 * abs(u_to[0])
    Fy_mag = 0.5 * WATER_DENSITY * CD_CURRENT * A_long_sub  * V**2 * abs(u_to[1])
    Fx = Fx_mag * np.sign(u_to[0]);  Fy = Fy_mag * np.sign(u_to[1])
    return np.array([Fx, Fy])
