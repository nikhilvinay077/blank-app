import numpy as np

def unit(v):
    v = np.array(v, dtype=float)
    n = np.linalg.norm(v)
    if n == 0:
        return v, 0.0
    return v/n, n

def angle_to_unit(angle_deg):
    # 0° = +x, 90° = +y (towards pier/top)
    r = np.deg2rad(angle_deg)
    return np.array([np.cos(r), np.sin(r)], dtype=float)

def line_direction(fairlead, bollard):
    v = np.array(bollard) - np.array(fairlead)
    u, n = unit(v)
    return u, n
