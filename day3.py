import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import brentq
from pump_system import system_head

pipe = dict(dz=10.0, L=100.0, D=0.05, eps=0.045e-3,
            rho=998.0, mu=1.002e-3, K_total=5.0)

data_Qh = np.array([0, 10, 20, 30, 40])
data_H = np.array([35, 33, 29 , 22, 12])
coeffs = np.polyfit(data_Qh, data_H,2)

# print("coeffs: ",coeffs)
# print("gap(0): ", np.polyval(coeffs,0) - system_head(0, pipe))
# print("gap(40): ", np.polyval(coeffs, 40) - system_head(40 / 3600, pipe))

def find_operating_point(p):
    def gap(Qh):
        return np.polyval(coeffs, Qh) - system_head(Qh / 3600, p)
    Qh_op = brentq(gap, 0 ,40)
    H_op = np.polyval(coeffs, Qh_op)
    return Qh_op, H_op

# print(find_operating_point(pipe))

print("K_valve  Flow(m^3/h  Head(m)")
for K_valve in [0, 20, 100, 500, 2000]:
    p = {**pipe, "K_total": pipe["K_total"] + K_valve}
    Qh_op, H_op = find_operating_point(p)
    print(f"{K_valve:6d}  {Qh_op:10.2f}  {H_op:8.2f}")


print()
print("D(mm  Flow(m^3/h)  Head(m)  Shaft power(W)")
for D in [0.03, 0.04, 0.05, 0.065, 0.08]:
    p = {**pipe, "D": D}
    Qh_op, H_op = find_operating_point(p)
    P_hyd = p["rho"] * 9.81 * (Qh_op / 3600) *H_op
    P_shaft = P_hyd / 0.65
    print(f"{D*1000:6.0f}  {Qh_op:11.2f}  {H_op:8.2f}  {P_shaft:15.0f}")

         


Qh_plot = np.linspace(0, 40, 100)
plt.plot(Qh_plot, np.polyval(coeffs, Qh_plot), "k", linewidth=2, label="Pump curve")

for K_valve in [0, 20, 100, 500, 2000]:
    p = {**pipe, "K_total": pipe["K_total"] + K_valve}
    H_sys = [system_head(q / 3600, p) for q in Qh_plot]
    Qh_op, H_op = find_operating_point(p)
    plt.plot(Qh_plot, H_sys, label=f"System, K_valve = {K_valve}")
    plt.plot(Qh_op, H_op, "ko")


plt.ylim(0, 45)
plt.xlabel("Flow Q (m^3/h)")
plt.ylabel("Head (m)")
plt.title("Valve throttling: operating point moves along the pump curve")
plt.legend()
plt.grid(True)
plt.savefig("Valve_throttling.png", dpi=150)
# plt.show()  # commented so that both the plots can be seen simultaneously



plt.figure()  # makes a new plot
plt.plot(Qh_plot, np.polyval(coeffs, Qh_plot), "k", linewidth=2, label="Pump curve")

for D in [0.03, 0.04, 0.05, 0.065, 0.08]:
    p = {**pipe, "D": D}
    H_sys = [system_head(q / 3600, p) for q in Qh_plot]
    Qh_op, H_op = find_operating_point(p)
    plt.plot(Qh_plot, H_sys, label=f"D = {D*1000:.0f} mm")
    plt.plot(Qh_op, H_op, "ko")


plt.ylim(0, 45)
plt.xlabel("Flow Q(m^3/h)")
plt.ylabel("Head(m)")
plt.title("Effect of pipe diameter on the operating point")
plt.legend()
plt.grid(True)
plt.savefig("diameter_comparison.png", dpi=150)
plt.show()