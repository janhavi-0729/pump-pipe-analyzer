import numpy as np
import matplotlib.pyplot as plt
from pump_system import velocity, reynolds, friction_factor, system_head


Q= 10 / 3600    #10 m^3/h converted to m^3/s

print(velocity(Q, 0.05))
print(reynolds(Q, 0.05, 998.0, 1.002e-3))
print(friction_factor(70453, 0.05, 0.045e-3))
print(friction_factor(1000, 0.05, 0.045e-3))

pipe = dict(dz=10.0, L=100.0, D=0.05, eps=0.045e-3,
            rho=998.0, mu=1.002e-3, K_total=5.0)

print(system_head(0, pipe))
print(system_head(10 / 3600, pipe))


# Table for a few flows
print("Q (m3/h)   v (m/s)     Re        f      H_sys (m)")
for Qh in [5, 10, 20, 30, 40]:
    Q = Qh / 3600          # convert m3/h -> m3/s
    v = velocity(Q, pipe["D"])
    Re = reynolds(Q, pipe["D"], pipe["rho"], pipe["mu"])
    f = friction_factor(Re, pipe["D"], pipe["eps"])
    print(f"{Qh:7d}   {v:7.2f}  {Re:9.0f}  {f:7.4f}  {system_head(Q, pipe):8.2f}")

# System curve plot
Qh = np.linspace(0, 45, 100)                      # 100 flows from 0 to 45 m3/h
# H = [system_head(q / 3600, pipe) for q in Qh]     # head at each flow4
H = []
for q in Qh:
    H.append(system_head(q / 3600, pipe))

plt.plot(Qh, H)
plt.xlabel("Flow Q (m³/h)")
plt.ylabel("Head (m)")
plt.title("System curve")
plt.grid(True)
plt.savefig("system_curve.png", dpi=150)
plt.show()

Q = 20 / 3600
print("base:      ", system_head(Q, pipe))
print("D = 0.1 m: ", system_head(Q, {**pipe, "D": 0.1}))
print("K = 0:     ", system_head(Q, {**pipe, "K_total": 0}))

oil = {**pipe, "rho": 870.0, "mu": 0.05}
Q_oil = 5 / 3600
print("oil Re:    ", reynolds(Q_oil, oil["D"], oil["rho"], oil["mu"]))
print("oil head:  ", system_head(Q_oil, oil))