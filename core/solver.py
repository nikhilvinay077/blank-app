import numpy as np
from .geometry import line_direction
from .constants import DEFAULT_PRETENSION_FRAC

def distribute_load(F, lines, fenders):
    Fx, Fy = float(F[0]), float(F[1])
    # simple fender model: only take +Fy (into pier), shared by stiffness
    fender_forces = {fd['id']: 0.0 for fd in fenders}
    Fy_to_pier = max(0.0, Fy)
    if fenders and Fy_to_pier > 0:
        k = np.array([max(1e-6, fd.get('stiffness', 1.0)) for fd in fenders], float)
        share = k / k.sum()
        for s, fd in zip(share, fenders):
            fender_forces[fd['id']] = s * Fy_to_pier
        Fy_res = Fy - Fy_to_pier
    else:
        Fy_res = Fy

    F_res = np.array([Fx, Fy_res], float)

    weights = []
    for ln in lines:
        u, _ = line_direction(ln['fairlead'], ln['bollard'])
        proj = float(np.dot(F_res, u))
        weights.append(max(0.0, proj))  # tension-only

    weights = np.array(weights, float)
    tensions = {ln['id']: 0.0 for ln in lines}
    if weights.sum() > 1e-9:
        for w, ln in zip(weights, lines):
            frac = w / weights.sum()
            base = ln.get('pretension_frac', DEFAULT_PRETENSION_FRAC) * ln['mbl']
            tensions[ln['id']] = base + frac * np.linalg.norm(F_res)
    else:
        for ln in lines:
            tensions[ln['id']] = ln.get('pretension_frac', DEFAULT_PRETENSION_FRAC) * ln['mbl']

    return tensions, fender_forces, F_res

def status_from_tension(tension, mbl):
    pct = 100.0 * tension / mbl if mbl > 0 else 0.0
    if pct < 40: return "OK", pct
    if pct < 70: return "Elevated", pct
    if pct < 90: return "High", pct
    return "Overload", pct
