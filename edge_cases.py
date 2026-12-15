import numpy as np
from scipy.optimize import brentq
from pump_system import system_head

pipe = dict(dz=10.0, L=100.0, D=0.05, eps=0.045e-3,
            rho=998.0, mu=1.002e-3, K_total=5.0)

data_Qh = np.array([0, 10, 20, 30, 40])
data_H  = np.array([35, 33, 29, 22, 12])
coeffs = np.polyfit(data_Qh, data_H, 2)


def find_operating_point(p):
    def gap(Qh):
        return np.polyval(coeffs, Qh) - system_head(Qh / 3600, p)
    Qh_op = brentq(gap, 0, 40)
    return Qh_op, np.polyval(coeffs, Qh_op)


# Case 1: pump too weak (40 m lift, pump shut-off head is only 34.9 m)
weak_pump_case = {**pipe, "dz": 40.0}

# Case 2: crossing beyond the datasheet (very wide pipe)
wide_pipe_case = {**pipe, "D": 0.12}


for name, case in [("weak_pump_case", weak_pump_case),
                   ("wide_pipe_case", wide_pipe_case)]:
    try:
        print(name, "->", find_operating_point(case))
    except ValueError as e:
        print(name, "-> ValueError:", e)