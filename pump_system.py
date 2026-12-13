import numpy as np

G=9.81 #m/s^2

def velocity(Q,D):
    A = (np.pi * D**2 / 4)
    return Q/A

def reynolds(Q, D, rho, mu):
    return rho * velocity(Q, D) *D / mu

def friction_factor(Re, D, eps):
    fd = 64 / Re
    fs = 0.25 / np.log10(eps / (3.7*D)+ 5.74 / Re**0.9) ** 2
    if Re<2300:
        return fd 
    else:
        return fs

def system_head(Q, p):
    """Head (m) the system needs at flow Q (m^3/s).
    p is a dictionary with keys: dz, L, D, eps, rho, mu, K_total
    """
    if Q <= 0:
        return p["dz"]
    v = velocity(Q, p["D"])
    Re = reynolds(Q, p["D"], p["rho"], p["mu"])
    f = friction_factor(Re, p["D"], p["eps"])
    h_friction = f * (p["L"] / p["D"]) * v**2 / (2 * G)
    h_minor = p["K_total"] * v**2 / (2 * G)
    return p["dz"] + h_friction + h_minor


    
