import numpy as np
from scipy.optimize import brentq
from pump_system import system_head
from pump_system import friction_factor

D = 0.05
eps = 0.045e-3

def colebrook(Re):
    def g(f):
        return 1 / np.sqrt(f) + 2*np.log10(eps / (3.7 * D) + 2.51 / (Re*np.sqrt(f)))
    return brentq(g, 0.008, 0.1)

print("  Re  Swamee-Jain  Colebrook  diff(%)")
for Re in [4000, 10000, 70453, 281813, 1e6]:
    fs = friction_factor(Re, D, eps)
    fc = colebrook(Re)
    print(f"{Re:8.0f}   {fs:11.5f}   {fc:9.5f}   {100 * (fs - fc) / fc:8.2f}")