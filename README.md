# Drone Capability Calculator

## Project Overview
This project provides a **First-Principles Physics Calculator** for estimating the performance of quadcopter drones. Unlike simple calculators that rely on database lookups, this tool calculates flight performance based on fundamental aerodynamic and electrical equations.

The goal is to allow engineers and hobbyists to:
1.  **Estimate Flight Time**: Predicting hover and cruise durations based on battery energy and power draw.
2.  **Optimize Components**: Analyzing how changes in Propeller (Pitch/Diameter), Motor (KV/Size), and Battery (Voltage/Capacity) affect performance.
3.  **Perform Sensitivity Analysis**: Understanding trade-offs (e.g., "How much flight time do I lose if I add 100g of payload?").

## Physics Approach

The calculator models the drone as a system of coupled components:

### 1. Propeller Aerodynamics (Momentum Theory)
We use **Actuator Disk Theory** to estimate the power required to produce thrust.
-   **Ideal Power**: Calculated from thrust ($T$) and air density ($\rho$).
    $$ P_{ideal} = \frac{T^{1.5}}{\sqrt{2 \rho A}} $$
-   **Real Shaft Power**: We apply a **Figure of Merit (FOM)** (typically ~0.7-0.75) to account for real-world inefficiencies (turbulence, blade profile drag).
    $$ P_{shaft} = \frac{P_{ideal}}{FOM} $$
-   **RPM Estimation**: We estimate RPM based on a thrust coefficient ($C_t$) derived from pitch and diameter.

### 2. Motor Electrical Model
Motors are modeled as DC machines:
-   **Torque**: Required torque is derived from shaft power and RPM.
-   **Current ($I$)**: Calculated from Torque and the Motor Velocity Constant ($K_v$).
    $$ I = \frac{Torque}{K_t} + I_{idle} $$
-   **Electrical Power**: Includes resistive losses ($I^2 R$) and voltage drop.
    $$ P_{elec} = V \cdot I $$

### 3. Battery Model
-   **Energy**: Total Watt-hours available ($V_{nominal} \times Capacity$).
-   **Discharge**: Flight time is derived by dividing Total Energy by Average Power Draw (assuming a constant discharge efficiency).
    $$ t_{flight} = \frac{E_{battery} \cdot \eta_{discharge}}{P_{avg}} $$

## Features
-   **Comprehensive Reporting**: Generates Markdown reports with rich plots (via `matplotlib`).
-   **Sensitivity Analysis**: Automatically sweeps variables (Mass, Speed, KV, Prop Size) to visualize trade-offs.
-   **Multi-Voltage Simulation**: Predicts how changing cell counts (4S vs 6S) shifts optimal motor KV.
-   **Noise Estimation**: Provides a heuristic dBA estimate based on Tip Speed ($V_{tip}^5$).

## Accuracy & Limitations

While this "First-Principles" approach is powerful for observing **trends**, absolute accuracy is limited by several assumptions:

### 1. Aerodynamic Simplifications
-   **Constant Drag Coefficient ($C_d$)**: We assume a fixed $C_d$ for the drone body. In reality, $C_d$ changes with Angle of Attack (pitching forward for speed).
-   **Static FOM**: The Figure of Merit for propellers is treated as constant. Real propellers have efficiency curves that vary significantly with RPM and advance ratio.

### 2. Motor Linearity
-   We assume $K_t$ and $K_v$ are perfectly constant and inverse. Real motors experience magnetic saturation and efficiency losses at high currents that this linear model ($V=IR + EMF$) doesn't capture fully.
-   **Thermal Effects**: We do not simulate motor heating, which increases resistance and degrades performance over a flight.

### 3. Battery Idealization
-   **Voltage Sag**: We calculate using "Nominal Voltage". Real flight/hover times will be shorter because voltage drops under load (sag) and decreases as the pack empties.
-   **Peukert Effect**: We assume constant capacity regardless of discharge rate. High-current draws effectively reduce usable capacity.

### 4. Environmental Factors
-   Calculations assume **Standard Day** conditions (Sea Level air density). High-altitude performance will differ.
