import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import brentq
from pump_system import system_head

pipe = dict(dz=10.0, L=100.0, D=0.05, eps=0.045e-3,
            rho=998.0, mu=1.002e-3, K_total=5.0)

data_Qh = np.array([0, 10, 20, 30, 40])
data_H  = np.array([35, 33, 29, 22, 12])
coeffs = np.polyfit(data_Qh, data_H, 2)


def pump_single(Qh):
    return np.polyval(coeffs, Qh)

def pump_series(Qh):
    return  2*np.polyval(coeffs, Qh)

def pump_parallel(Qh):
    return  np.polyval(coeffs, Qh / 2)

print("Q (m^3/h)  single  series  parallel")
for Qh in [0, 20, 40]:
    print(f"{Qh:8d}  {pump_single(Qh):6.2f}  {pump_series(Qh):6.2f}  {pump_parallel(Qh):8.2f}")

def find_op(pump_func, p, Qh_max):
    def gap(Qh):
            return pump_func(Qh) - system_head(Qh / 3600, p)
    Qh_op = brentq(gap, 0 ,Qh_max)
    return Qh_op, pump_func(Qh_op)

print()
print("Arrangement  Flow (m^3/h)  Head(m)")
for name, f, Qmax in [("single",  pump_single,  40),
                      ("series", pump_series,  40),
                      ("parallel", pump_parallel,  80)]:
    Qh_op, H_op = find_op(f, pipe, Qmax)
    print(f"{name:10s}  {Qh_op:10.2f}   {H_op:8.2f}")


Q40 = np.linspace(0, 40, 100)     # single and series: each pump carries the full flow
Q80 = np.linspace(0, 80, 200)     # parallel: each pump carries half
H_sys = [system_head(q / 3600, pipe) for q in Q80]

plt.plot(Q80, H_sys, "k--", label="System curve")
plt.plot(Q40, pump_single(Q40), label="Single pump")
plt.plot(Q40, pump_series(Q40), label="Two in series")
plt.plot(Q80, pump_parallel(Q80), label="Two in parallel")


for f, Qmax in [(pump_single, 40), (pump_series, 40), (pump_parallel, 80)]:
    Qh_op, H_op = find_op(f, pipe, Qmax)
    plt.plot(Qh_op, H_op, "ko")

plt.ylim(0, 80)
plt.xlabel("Flow Q (m³/h)")
plt.ylabel("Head (m)")
plt.title("Single pump vs two pumps in series and parallel")
plt.legend()
plt.grid(True)
plt.savefig("pump_arrangements.png", dpi=150)
plt.show()