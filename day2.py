import numpy as np
import matplotlib.pyplot as plt
from pump_system import system_head
from scipy.optimize import brentq

pipe = dict(dz=10.0, L=100.0, D=0.05, eps=0.045e-3,
            rho=998.0, mu=1.002e-3, K_total=5.0)

data_Qh = np.array([0,10,20,30,40])
data_H = np.array([35,33,29,22,12])

coeffs = np.polyfit(data_Qh,data_H,2)
print(coeffs)
print(np.polyval(coeffs,data_Qh))

def gap(Qh):
    pump = np.polyval(coeffs, Qh)
    system = system_head(Qh / 3600, pipe)
    return pump-system
print(gap(0), gap(40))

Qh_op = brentq(gap, 0 ,40)
print("Operating flow (m^3/h):", Qh_op)

H_op_pump = np.polyval(coeffs, Qh_op)
H_op_sys = system_head(Qh_op / 3600, pipe)
print("Pump head at Operating point: ",H_op_pump)
print("System Head at Operating point: ", H_op_sys)

eta = 0.65
Q_op = Qh_op / 3600
P_hyd = pipe["rho"] * 9.81 * Q_op * H_op_pump
P_shaft = P_hyd / eta
print("Hydraulic power (W): ", P_hyd)
print("Shaft power (W): ", P_shaft)


Qh_smooth = np.linspace(0,40,100)
H_smooth = np.polyval(coeffs,Qh_smooth)

H_sys = [system_head(q / 3600, pipe) for q in Qh_smooth]

plt.plot(Qh_smooth, H_sys, label="System curve")
# plt.plot(Qh_smooth, H_smooth, label = "Fitted Curve")
plt.plot(Qh_smooth, H_smooth, label = "Pump curve")
plt.scatter(data_Qh, data_H, color = "Red", label = "Datasheet points")
plt.xlabel("Flow Q (m3/h)")
plt.ylabel("Head (m)")
# plt.title("Pump Curve Fit")
plt.title("Pump curve and System curve")
plt.plot(Qh_op, H_op_pump, "ko", markersize=8, label="Operating point")
plt.annotate(f"{Qh_op:.2f} m³/h, {H_op_pump:.2f} m",
             (Qh_op, H_op_pump), textcoords="offset points", xytext=(15, -25))
plt.legend()
plt.grid(True)
plt.savefig("operating_point.png", dpi=150)
plt.show()


# plt.scatter(data_Qh,data_H)
# plt.xlabel("Flow Q (m^3/h)")
# plt.ylabel("Head (m)")
# plt.title("Pump datasheet points")
# plt.grid(True)
# plt.show()