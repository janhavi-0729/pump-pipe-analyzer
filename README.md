# Pump and Pipe System Analyzer

A Python tool that determines the flow a centrifugal pump actually delivers through a given piping system. It builds the system curve from fluid mechanics, fits the pump curve from datasheet points, and solves for the operating point. It then studies how that point shifts with valve throttling, pipe diameter, and pump arrangement (single, series, parallel).


![Operating point](operating_point.png)

## 1. Background

**Head.** Pump performance is expressed as *head*: the energy added to the fluid per unit weight, written as an equivalent height of fluid in metres. Using head lets the pump and the piping be compared on the same axis, independent of the fluid density.

**Pump curve.** A pump does not deliver a fixed head. The head it can develop is highest at zero flow (the shut-off head) and falls as the flow increases, because internal losses grow and the impeller operates away from its design flow. The manufacturer supplies this relationship as the pump curve.

**System curve.** The piping system requires a certain head to move fluid at a given flow. This requirement has three parts: the static lift (independent of flow), the friction loss in the straight pipe, and the losses in fittings and valves. The last two grow roughly with the square of the flow, so the system curve starts at the static lift and rises steeply.

**Operating point.** At flows below the intersection of the two curves, the pump develops more head than the system needs, so the flow accelerates. At flows above it, the system needs more head than the pump can give, so the flow decelerates. The flow therefore settles at the intersection, which is the operating point.

## 2. Problem statement

Water is pumped from a lower tank to a tank 10 m higher through 100 m of 50 mm pipe containing fittings (total loss coefficient K = 5). Find the flow, head and power at the operating point, and study how they change with valve position, pipe diameter, and the use of two pumps.

## 3. Governing equations

**System head** required at flow Q:

H_sys(Q) = Δz + h_f + h_minor

- Static lift: Δz
- Friction loss (Darcy-Weisbach): h_f = f · (L/D) · v² / (2g)
- Minor losses (bends, valves, entrance, exit): h_minor = ΣK · v² / (2g)
- Velocity: v = Q / (πD²/4)
- Reynolds number: Re = ρvD / μ, which indicates whether the flow is laminar or turbulent

**Friction factor f:**

- Laminar (Re < 2300): f = 64 / Re
- Turbulent: Swamee-Jain, an explicit approximation of the Colebrook equation: f = 0.25 / [log10( ε/(3.7D) + 5.74/Re^0.9 )]²

**Pump curve:** a quadratic H_pump(Q) = aQ² + bQ + c is fitted to the datasheet points with `numpy.polyfit`, so the pump head can be evaluated at any flow.

**Operating point:** the root of H_pump(Q) − H_sys(Q) = 0, found with Brent's method (`scipy.optimize.brentq`). Brent's method combines bisection with faster interpolation steps and needs an interval over which the function changes sign.

**Power:**

- Hydraulic power (useful power delivered to the fluid): P_hyd = ρ g Q H
- Shaft power (power the motor must supply): P_shaft = P_hyd / η, with η = 0.65 (assumed)

**Pump combinations (identical pumps):**

- Series: the same flow passes through both pumps and the heads add, so H(Q) = 2 · H_pump(Q)
- Parallel: the flow splits equally and both pumps work at the same head, so H(Q) = H_pump(Q/2)

## 4. Method

1. For a chosen flow, compute the velocity, Reynolds number and friction factor, and from these the friction and fitting losses. Adding the static lift gives the system head. Repeating this for many flows gives the system curve.
2. Fit the quadratic pump curve to the datasheet points.
3. Define the gap H_pump − H_sys and solve gap = 0 with Brent's method to obtain the operating flow and head.
4. Compute the hydraulic and shaft power at the operating point.
5. Repeat steps 1 to 4 with a modified system (added valve resistance, different diameter) or a modified pump curve (series, parallel) to study the effect.
6. Validate the friction factor against the Colebrook equation and check the code against a hand calculation.

## 5. Inputs used

| Quantity | Value |
|---|---|
| Static lift Δz | 10 m |
| Pipe length L | 100 m |
| Pipe diameter D | 50 mm |
| Roughness ε | 0.045 mm (commercial steel) |
| Fluid | Water at 20 °C (ρ = 998 kg/m³, μ = 1.002 × 10⁻³ Pa·s) |
| Fitting losses ΣK | 5 |
| Pump data (flow, head) | (0, 35), (10, 33), (20, 29), (30, 22), (40, 12) in m³/h and m |

The pump data are **illustrative** and were not taken from a manufacturer's datasheet. The fitted curve is H = −0.01357 Q² − 0.02714 Q + 34.886 (Q in m³/h, H in m).

## 6. Results

### 6.1 System curve

System head for the 50 mm pipe:

| Q (m³/h) | v (m/s) | Re | f | H_sys (m) |
|---|---|---|---|---|
| 5 | 0.71 | 35,227 | 0.0252 | 11.41 |
| 10 | 1.41 | 70,453 | 0.0228 | 15.17 |
| 20 | 2.83 | 140,906 | 0.0213 | 29.44 |
| 30 | 4.24 | 211,359 | 0.0207 | 52.63 |
| 40 | 5.66 | 281,813 | 0.0204 | 84.70 |

The curve starts at the 10 m static lift and rises faster as the flow increases, because friction depends on the square of the velocity. The friction factor decreases slowly with flow because the Reynolds number increases.

![System curve](system_curve.png)

### 6.2 Operating point

| Quantity | Value |
|---|---|
| Flow | 19.78 m³/h |
| Head | 29.04 m |
| Hydraulic power | 1562 W |
| Shaft power (η = 0.65) | 2403 W |

At the operating point, the pump head (29.037 m) and the system head (29.037 m) agree to the numerical precision of the solver, which confirms that the curves intersect there.

### 6.3 Valve throttling

A valve is modelled as an additional loss coefficient K_valve added to ΣK. Closing the valve steepens the system curve and moves the operating point up and to the left along the pump curve.

| K_valve | Flow (m³/h) | Head (m) |
|---|---|---|
| 0 (open) | 19.78 | 29.04 |
| 20 | 17.14 | 30.43 |
| 100 | 12.15 | 32.55 |
| 500 | 6.54 | 34.13 |
| 2000 | 3.42 | 34.63 |

The pump curve does not change, only the system curve does. As the valve closes, the flow falls while the pump head rises towards its shut-off value of about 35 m. Only 10 m of this head is useful lift, and the rest is dissipated across the valve, so throttling controls the flow at the cost of wasted energy.

![Valve throttling](valve_throttling.png)

### 6.4 Pipe diameter

| D (mm) | Flow (m³/h) | Head (m) | Shaft power (W) |
|---|---|---|---|
| 30 | 5.94 | 34.25 | 851 |
| 40 | 12.13 | 32.56 | 1652 |
| 50 | 19.78 | 29.04 | 2403 |
| 65 | 30.16 | 21.72 | 2741 |
| 80 | 36.27 | 16.05 | 2436 |

Friction loss falls steeply as the diameter increases (approximately proportional to 1/D⁵), so larger pipes flatten the system curve and give higher flow. Shaft power rises and then falls with diameter, because the flow increases while the head decreases, and power depends on their product. The energy needed per unit volume pumped decreases steadily with diameter. A practical pipe size therefore balances this running cost against the purchase cost of the pipe.

![Diameter comparison](diameter_comparison.png)

### 6.5 Two pumps: series and parallel

| Arrangement | Flow (m³/h) | Head (m) | Shaft power (kW) | Energy per volume (kWh/m³) |
|---|---|---|---|---|
| Single pump | 19.78 | 29.04 | 2.40 | 0.121 |
| Two in series | 27.93 | 47.09 | 5.50 | 0.197 |
| Two in parallel | 21.81 | 32.98 | 3.01 | 0.138 |

Two pumps do not double the flow in either arrangement, because the friction head grows with the square of the flow. Doubling the flow of this system would require about 83 m of head, far more than either arrangement can supply. For this system, which has a steep system curve, series operation gives more flow than parallel operation but at a higher energy cost per unit volume. In general, series operation is favoured when a high head is needed (large lift or heavy friction), while parallel operation is favoured when a high flow is needed at moderate head.

![Pump arrangements](pump_arrangements.png)

## 7. Validation

- **Hand calculation:** the system head at 10 m³/h was calculated step by step by hand (v = 1.415 m/s, Re ≈ 70,500, f ≈ 0.0229, friction 4.66 m, fittings 0.51 m, lift 10 m, total 15.17 m) and agrees with the code to two decimals.
- **Friction factor:** the Swamee-Jain equation is an explicit approximation, whereas the Colebrook equation is the standard implicit reference. The Swamee-Jain result was therefore compared with the Colebrook equation, solved iteratively with Brent's method.

| Re | Swamee-Jain | Colebrook | Difference (%) |
|---|---|---|---|
| 4,000 | 0.04158 | 0.04081 | 1.89 |
| 10,000 | 0.03250 | 0.03224 | 0.83 |
| 70,453 | 0.02285 | 0.02269 | 0.66 |
| 281,813 | 0.02038 | 0.02024 | 0.71 |
| 1,000,000 | 0.01956 | 0.01947 | 0.45 |

The Swamee-Jain friction factor was checked against the exact Colebrook equation, solved iteratively. For Re from 10,000 to 10⁶ the difference is below 0.9 %, and it is 0.66 % at the operating point (Re ≈ 70,000). The difference grows to 1.9 % at Re = 4000. Swamee-Jain slightly overestimates friction, which gives a slightly conservative flow estimate.

- **Parameter checks:** doubling the pipe diameter removes most of the friction loss, removing the fittings lowers the head by exactly the fitting loss, and a viscous oil gives Re ≈ 615 and uses the laminar branch. Each behaves as the equations predict.

## 8. Edge cases

`edge_cases.py` demonstrates two failure modes of the operating-point search and reports each with a clear message instead of a solver error:

1. **Pump too weak:** the pump shut-off head is lower than the static lift, so no flow is possible.
2. **Operating point beyond the datasheet:** the curves would intersect at a flow above the 40 m³/h limit of the pump data, where the fitted curve would only be an extrapolation.

A normal pipe is included as a third test case to confirm that the checks do not affect valid inputs.

## 9. Limitations

- The pump data are illustrative, not from a real manufacturer.
- Pump efficiency is assumed constant (0.65). Real pumps have an efficiency curve with a peak.
- The friction factor is discontinuous at Re = 2300, where the laminar formula switches to the turbulent one. The transition region (2300 < Re < 4000) is not modelled.
- Operating points are restricted to the datasheet range (up to 40 m³/h per pump). The quadratic fit is not extrapolated.
- The model assumes a single pipe of constant diameter, constant fluid properties, steady incompressible flow, and identical pumps.
- Input checks are implemented in `edge_cases.py` only and are not yet integrated into the other scripts.

## 10. How to run

```
pip install numpy scipy matplotlib
python main.py          # system curve and parameter checks
python day2.py          # pump curve, operating point, power
python day3.py          # valve and diameter studies
python day3_pumps.py    # single, series and parallel pumps
python validate.py      # Swamee-Jain vs Colebrook
python edge_cases.py    # input checks
```

## 11. Files

| File | Purpose |
|---|---|
| `pump_system.py` | Core functions: velocity, Reynolds number, friction factor, system head |
| `main.py` | System curve table and plot, parameter checks |
| `day2.py` | Pump curve fit, operating point, power |
| `day3.py` | Valve throttling and pipe diameter studies |
| `day3_pumps.py` | Series and parallel pump comparison |
| `validate.py` | Friction factor validation against Colebrook |
| `edge_cases.py` | Input checks and clear error messages |

~Janhavi Pawar
