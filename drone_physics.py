import math
import copy
import tomli
from dataclasses import dataclass
from typing import Optional, TYPE_CHECKING, Tuple

if TYPE_CHECKING:
    from calculation_logger import CalculationLogger

@dataclass
class BatteryParams:
    cell_mass_g: float
    cell_voltage_nominal: float
    capacity_per_cell_mah: float
    s_series: int
    p_parallel: int
    
    @property
    def total_mass_g(self) -> float:
        return self.cell_mass_g * self.s_series * self.p_parallel
        
    @property
    def pack_voltage(self) -> float:
        return self.cell_voltage_nominal * self.s_series
        
    @property
    def pack_capacity_mah(self) -> float:
        return self.capacity_per_cell_mah * self.p_parallel

    @property
    def pack_energy_wh(self) -> float:
        return (self.pack_capacity_mah / 1000.0) * self.pack_voltage

@dataclass
class MotorParams:
    name: str
    kv: float # RPM/Volt
    no_load_current_a: float # Io
    resistance_ohm: float # Rm
    max_power_w: float
    mass_g: float

@dataclass
class PropellerParams:
    name: str
    diameter_inch: float
    pitch_inch: float
    num_blades: int
    mass_g: float

@dataclass
class FrameParams:
    mass_g: float # Frame + Avionics + Wiring mass (Dry weight without components)
    drag_coefficient: float
    frontal_area_m2: float
    avionics_power_w: float

@dataclass
class DroneParams:
    """Aggregated parameters for the drone."""
    name: str
    num_props: int
    battery: BatteryParams
    motor: MotorParams
    prop: PropellerParams
    frame: FrameParams
    
    # Legacy calibration (optional)
    hover_power_calibration_w: float = None

    @property
    def mass_g(self) -> float:
        """Total AUW."""
        motors_mass = self.motor.mass_g * self.num_props
        props_mass = self.prop.mass_g * self.num_props
        return self.frame.mass_g + self.battery.total_mass_g + motors_mass + props_mass

    @property
    def weight_n(self) -> float:
        return (self.mass_g / 1000.0) * 9.81
    
    @property
    def disk_area_m2(self) -> float:
        diameter_m = self.prop.diameter_inch * 0.0254
        single_prop_area = math.pi * (diameter_m / 2)**2
        return single_prop_area * self.num_props

    @classmethod
    def load_from_toml(cls, path: str) -> 'DroneParams':
        """Loads drone parameters from a TOML file."""
        with open(path, "rb") as f:
            data = tomli.load(f)
            
        d = data["drone"]
        b = data["battery"]
        m = data["motor"]
        p = data["prop"]
        fr = data["frame"]
        
        fs_batt = BatteryParams(
            cell_mass_g=b["cell_mass_g"],
            cell_voltage_nominal=b["cell_voltage_nominal"],
            capacity_per_cell_mah=b["capacity_per_cell_mah"],
            s_series=b["s_series"],
            p_parallel=b["p_parallel"]
        )
        
        fs_motor = MotorParams(
            name=m["name"],
            kv=m["kv"],
            no_load_current_a=m["no_load_current_a"],
            resistance_ohm=m["resistance_ohm"],
            max_power_w=m["max_power_w"],
            mass_g=m["mass_g"]
        )
        
        fs_prop = PropellerParams(
            name=p["name"],
            diameter_inch=p["diameter_inch"],
            pitch_inch=p["pitch_inch"],
            num_blades=p["num_blades"],
            mass_g=p["mass_g"]
        )
        
        fs_frame = FrameParams(
            mass_g=fr["mass_g"],
            drag_coefficient=fr["drag_coefficient"],
            frontal_area_m2=fr["frontal_area_m2"],
            avionics_power_w=fr["avionics_power_w"]
        )
        
        return cls(
            name=d["name"],
            num_props=d["num_props"],
            battery=fs_batt,
            motor=fs_motor,
            prop=fs_prop,
            frame=fs_frame
        )


@dataclass
class Environment:
    """Environmental parameters."""
    air_density: float = 1.225  # kg/m^3 at sea level
    gravity: float = 9.81


class DronePhysics:
    """Component-based physics calculator."""
    
    def __init__(self, params: DroneParams, env: Environment = Environment()):
        self.params = params
        self.env = env

    def log_configuration(self, logger: 'CalculationLogger'):
        """Logs the detailed configuration."""
        if not logger: return
        
        logger.log_section("Drone Configuration")
        logger.log_input("Name", self.params.name)
        
        # Breakdown
        logger.log_text(f"\n**Mass Breakdown:**")
        logger.log_input("Frame & Avionics", f"{self.params.frame.mass_g:.1f}", "g")
        logger.log_input(f"Motors (x{self.params.num_props})", f"{self.params.motor.mass_g * self.params.num_props:.1f}", "g")
        logger.log_input(f"Props (x{self.params.num_props})", f"{self.params.prop.mass_g * self.params.num_props:.1f}", "g")
        logger.log_input("Battery Pack", f"{self.params.battery.total_mass_g:.1f}", "g")
        logger.log_input("Total AUW ($m$)", f"{self.params.mass_g:.1f}", "g")
        
        logger.log_text(f"\n**Component Specs:**")
        logger.log_input("Motor", f"{self.params.motor.name} ({self.params.motor.kv} KV)", "")
        logger.log_input("Prop", f"{self.params.prop.name} ({self.params.prop.diameter_inch}x{self.params.prop.pitch_inch})", "")
        logger.log_input("Battery", f"{self.params.battery.s_series}S{self.params.battery.p_parallel}P ({self.params.battery.pack_capacity_mah:.0f} mAh)", "")

    def calc_battery_stats(self, logger: 'CalculationLogger' = None):
        """Calculates and logs battery pack details."""
        if logger:
            logger.log_section("Battery Pack Calculation")
            b = self.params.battery
            
            logger.log_step("Pack Voltage", 
                            f"V_{{pack}} = V_{{cell}} \\times S = {b.cell_voltage_nominal} \\times {b.s_series}", 
                            f"{b.pack_voltage:.1f} V")
            
            logger.log_step("Pack Capacity", 
                            f"C_{{pack}} = C_{{cell}} \\times P = {b.capacity_per_cell_mah} \\times {b.p_parallel}", 
                            f"{b.pack_capacity_mah:.0f} mAh")
            
            logger.log_step("Pack Energy", 
                            f"E_{{pack}} = \\frac{{C_{{pack}} \\times V_{{pack}}}}{{1000}}", 
                            f"{b.pack_energy_wh:.1f} Wh")

    def calculate_ct(self, pitch_inch: float, diameter_inch: float) -> float:
        """
        Calculates Thrust Coefficient (Ct) based on P/D ratio.
        Model: Ct = 0.04 + 0.08 * (Pitch / Diameter)
        """
        if diameter_inch <= 0: return 0.1
        pd_ratio = pitch_inch / diameter_inch
        return 0.04 + 0.08 * pd_ratio

    def calc_hover_power(self, total_mass_g: float = None, logger: 'CalculationLogger' = None) -> float:
        """Calculate power required to hover using component model."""
        if total_mass_g is None:
            total_mass_g = self.params.mass_g
            
        weight_n = (total_mass_g / 1000.0) * self.env.gravity
        
        if logger:
            logger.log_section("Hover Power Calculation (Component Model)")
            logger.log_input("Total Mass ($m$)", f"{total_mass_g:.1f}", "g")
            logger.log_input("Weight ($W$)", f"{weight_n:.2f}", "N")
        
        # 1. Thrust per Prop
        thrust_per_prop_n = weight_n / self.params.num_props
        
        # 2. Propeller RPM (Momentum Theory + Real World Constants)
        # Power_shaft = Thrust * (sqrt(Thrust / (2 rho A_disk))) / FOM_prop
        # But we need RPM for Motor model.
        # Approx: Thrust_N = Ct * rho * n^2 * D^4
        # n (rev/sec) = sqrt( T / (Ct * rho * D^4) )
        # Ct is approx dependent on P/D ratio. 
        # Ct ~= 0.1 +/- for typical static. Let's use a P/D estimation.
        # Very rough estimator: Ct ~= 0.08 + 0.05 * (Pitch/Diameter) for small props?
        # Let's stick to the simpler Power approach first, then back-calc RPM for motor losses.
        
        # Prop diameter in meters
        d_m = self.params.prop.diameter_inch * 0.0254
        area_m2 = math.pi * (d_m/2)**2
        
        # Induced Power Ideal per Prop
        p_ind_ideal_per_prop = (thrust_per_prop_n ** 1.5) / math.sqrt(2 * self.env.air_density * area_m2)
        
        # Profile Power (Drag on blades) - often 20-30% of induced in hover
        # Let's assume a Prop Figure of Merit (FOM) based on P/D
        # For P/D ~ 0.5-0.8, FOM ~ 0.55 - 0.70
        pd_ratio = self.params.prop.pitch_inch / self.params.prop.diameter_inch
        prop_fom = 0.50 + (0.15 * pd_ratio) # Adjusted: Base 0.50 yields ~0.63 for P/D=0.85
        prop_fom = min(0.75, prop_fom)
        
        p_shaft_per_prop = p_ind_ideal_per_prop / prop_fom
        
        if logger:
             logger.log_step("Propeller Shaft Power (per prop)", 
                            f"P_{{shaft}} = \\frac{{P_{{ideal}}}}{{FOM_{{prop}}}} (FOM \\approx {prop_fom:.2f})", 
                            f"{p_shaft_per_prop:.2f} W")

        # 3. Estimate RPM (Needed for Motor Back-EMF)
        # P_shaft = Cp * rho * n^3 * D^5
        # Cp = Power Coeff. 
        # Alternatively use: P_shaft = Torque * omega
        # Let's use the physical relationship: 
        # T = 4.392e-8 * RPM * (D^3.5) / sqrt(pitch)?? No standard formulas vary.
        # Let's use the simple relation: Mechanical Power ~ Thrust * Pitch * Speed_Constant ?
        # Let's use a robust approximation:
        # V_tip = RPM * pi * D
        # A good approx for small props: RPM = 3500 * sqrt(Thrust_kg) / D_inch ??
        # Let's use: RPM = sqrt( Thrust_N / (Ct * rho * D^4) ) * 60
        # Ct approx 0.1 for standard props.
        
        # Unified Ct Model
        ct = self.calculate_ct(self.params.prop.pitch_inch, self.params.prop.diameter_inch)
        n_rps = math.sqrt(thrust_per_prop_n / (ct * self.env.air_density * d_m**4))
        rpm = n_rps * 60
        
        if logger:
            logger.log_step("Estimated RPM", 
                            "RPM \\approx \\text{Derived from } C_t", 
                            f"{rpm:.0f}")

        # 4. Motor Model
        # Torque = P_shaft / omega
        omega = n_rps * 2 * math.pi
        torque_nm = p_shaft_per_prop / omega
        
        # Current I = Torque / Kt + I0
        # Kt = 9.55 / KV
        kt = 9.55 / self.params.motor.kv
        current_a = (torque_nm / kt) + self.params.motor.no_load_current_a
        
        # Volts Required = RPM / KV + I * Rm
        # In reality, battery voltage is fixed, throttle adjusts effective voltage.
        # P_elec = I * V_batt ? Or I * V_effective?
        # Power drawn from battery is mostly V_batt * I_avg (PWM).
        # Losses = I^2 * R + No_Load_Power
        
        # Resistive Loss
        p_resistive = (current_a ** 2) * self.params.motor.resistance_ohm
        # No load power (roughly) = Io * V_applied (or just assume Io friction torque handled above?)
        # Let's simple model: P_elec = P_shaft + P_resistive + (I0 * V_batt_nominal * duty?)
        # Simplest accurate model: P_elec = V_batt * Current
        # But we need to know if V_batt is sufficient.
        
        v_emf = rpm / self.params.motor.kv
        v_loss = current_a * self.params.motor.resistance_ohm
        v_required = v_emf + v_loss
        
        if v_required > self.params.battery.pack_voltage:
             if logger: logger.log_text(f"**WARNING:** Motor requires {v_required:.1f}V but pack is {self.params.battery.pack_voltage:.1f}V. Saturation.")
        
        esc_efficiency = 0.95 # 5% loss in ESC switching/FETs
        p_elec_per_motor = (v_required * current_a) / esc_efficiency
        
        if logger:
            logger.log_step("Motor Current", 
                            f"I_{{motor}} = \\frac{{Torque}}{{K_t}} + I_0", 
                            f"{current_a:.2f} A")
            logger.log_step("Motor Power (Electrical)", 
                            f"P_{{elec}} = \\frac{{(V_{{emf}} + I R_m) \\times I}}{{\\eta_{{esc}}}}", 
                            f"{p_elec_per_motor:.2f} W")

        total_hover_power = (p_elec_per_motor * self.params.num_props) + self.params.frame.avionics_power_w
        
        # Store for feasibility checking if needed
        self._last_hover_voltage_req = v_required
        self._last_hover_motor_pwr = p_elec_per_motor

        if logger:
            logger.log_step("Total System Power", 
                           f"P_{{total}} = (P_{{motor}} \\times N) + P_{{avionics}}", 
                           f"{total_hover_power:.2f} W")
            
        return total_hover_power

    def is_hover_feasible(self, total_mass_g: float) -> tuple[bool, str]:
        """
        Checks if hover is physically possible given motor power and battery voltage.
        Must be called AFTER calc_hover_power for that specific mass.
        """
        self.calc_hover_power(total_mass_g) # Update internal state
        
        if self._last_hover_voltage_req > self.params.battery.pack_voltage:
            return False, f"Voltage exceeded ({self._last_hover_voltage_req:.1f}V > {self.params.battery.pack_voltage:.1f}V)"
        
        if self._last_hover_motor_pwr > self.params.motor.max_power_w:
             return False, f"Motor power exceeded ({self._last_hover_motor_pwr:.0f}W > {self.params.motor.max_power_w:.0f}W)"
             
        return True, "OK"

    def calc_flight_power(self, speed_mps: float, total_mass_g: float = None, logger: 'CalculationLogger' = None) -> float:
        """
        Calculates flight power using the new component model.
        Approximates Thrust required then feeds into Prop/Motor model.
        """
        if total_mass_g is None:
            total_mass_g = self.params.mass_g
            
        weight_n = (total_mass_g / 1000.0) * self.env.gravity
        
        # 1. Drag & Thrust
        drag_n = 0.5 * self.env.air_density * (speed_mps**2) * self.params.frame.drag_coefficient * self.params.frame.frontal_area_m2
        thrust_total_n = math.sqrt(weight_n**2 + drag_n**2)
        thrust_per_prop = thrust_total_n / self.params.num_props
        
        # 2. Advance Ratio & Inflow (Simplified)
        # We need P_shaft.
        # For forward flight, efficiency improves (transitional lift).
        # P_ind = T * v_induced.
        # v_induced decreases with V.
        # Use simple Glauert:
        d_m = self.params.prop.diameter_inch * 0.0254
        area_m2 = math.pi * (d_m/2)**2
        
        v_h = math.sqrt(thrust_total_n / (2 * self.env.air_density * (area_m2 * self.params.num_props)))
        v_induced = v_h / math.sqrt(1 + (speed_mps/v_h)**2)
        
        # P_induced_ideal
        p_ind_ideal_total = thrust_total_n * v_induced
        
        # P_parasite_drag (Body)
        p_parasite = drag_n * speed_mps
        
        # P_shaft (Total)
        # We need to account for Profile power of blades which increases with Speed^2 (mu^2)
        # P_profile ~ P_profile_hover * (1 + 4.65 * mu^2)
        # mu = V / V_tip
        # Need RPM estimate again.
        
        # Rough estimation of Shaft Power directly from Thrust + Speed without full BEMT:
        # P_shaft = (P_induced + P_parasite) / FOM? No.
        # P_shaft = P_induced_ideal * 1.15 (losses) + P_profile_hover * (1 + mu^2) + P_parasite_body
        
        # Let's back-calc from previousHover logic:
        # Hover P_shaft_total
        hover_p_ideal = (weight_n ** 1.5) / math.sqrt(2 * self.env.air_density * (area_m2 * self.params.num_props))
        # assume constant profile drag ratio for now to keep it simple or user slightly better model:
        
        # Total Aerodynamic Power required at prop shaft:
        # P_aero = P_induced_ideal + P_profile + P_parasite
        
        # Let's approximate Profile Power as 30% of Hover Ideal Power, scaled by speed
        # Let's approximate Profile Power as 30% of Hover Ideal Power, scaled by speed
        p_profile_hover = 0.30 * hover_p_ideal

        # Calculate RPM for Tip Speed (V_tip)
        ct = self.calculate_ct(self.params.prop.pitch_inch, self.params.prop.diameter_inch)
        n_rps = math.sqrt(thrust_per_prop / (ct * self.env.air_density * d_m**4))
        rpm = n_rps * 60
        v_tip = rpm * math.pi * d_m / 60.0
        
        # Advance Ratio (mu)
        if v_tip > 0:
            mu = speed_mps / v_tip
        else:
            mu = 0
            
        p_profile = p_profile_hover * (1 + 4.65 * mu**2)
        
        p_shaft_total = p_ind_ideal_total + p_profile + p_parasite
        p_shaft_per_prop = p_shaft_total / self.params.num_props
        
        # Now clean Motor efficiency
        # For forward flight, assuming RPM ~ Hover RPM (roughly constant for multirotor)
        omega = n_rps * 2 * math.pi
        
        torque_nm = p_shaft_per_prop / omega
        kt = 9.55 / self.params.motor.kv
        current_a = (torque_nm / kt) + self.params.motor.no_load_current_a
        
        v_emf = rpm / self.params.motor.kv
        v_loss = current_a * self.params.motor.resistance_ohm
        v_required = v_emf + v_loss
        
        esc_efficiency = 0.95
        p_elec_per_motor = (v_required * current_a) / esc_efficiency
        
        total_p = (p_elec_per_motor * self.params.num_props) + self.params.frame.avionics_power_w
        return total_p

    def calc_flight_time_min(self, power_w: float, logger: 'CalculationLogger' = None) -> float:
        """Calculate flight time in minutes given constant power draw."""
        if power_w <= 0: return float('inf')
        
        # Use energy from battery params
        efficiency_factor = 0.8
        usable_wh = self.params.battery.pack_energy_wh * efficiency_factor
        
        hours = usable_wh / power_w
        return hours * 60.0

    def generate_sensitivity_plots(self, logger: 'CalculationLogger'):
        """Generates regular sensitivity plots for the report."""
        if not logger: return
        
        # 1. Flight Time vs Payload Mass
        logger.log_section("Sensitivity Analysis")
        logger.log_text("Analyzing how flight performance scales with key variables:")
        logger.log_text("1. **Time vs Mass**: Hover power increases non-linearly with mass, reducing flight time.")
        logger.log_text("```math\nP_{hover} \\propto m^{1.5} \\implies t_{flight} \\propto \\frac{E}{m^{1.5}}\n```")
        logger.log_text("2. **Range vs Speed**: Range is maximized at the speed where Lift/Drag ratio is optimal.")
        logger.log_text("```math\nRange = v \\cdot t_{flight}(v)\n```")
        
        masses = []
        times = []
        base_mass = self.params.mass_g
        for m in range(int(base_mass), int(base_mass + 2000), 100):
            p = self.calc_hover_power(total_mass_g=m)
            t = self.calc_flight_time_min(p)
            masses.append(m)
            times.append(t)
            
        logger.add_plot("Hover Time vs Total Mass", masses, times, "Mass (g)", "Time (min)")
        
        # 2. Flight Time vs Speed
        speeds = []
        times_speed = []
        ranges = []
        for v in range(0, 31, 2):
            if v == 0:
                p = self.calc_hover_power()
            else:
                p = self.calc_flight_power(float(v))
            t = self.calc_flight_time_min(p)
            speeds.append(v)
            times_speed.append(t)
            ranges.append((v * t * 60) / 1000.0) # km
            
        logger.add_plot("Flight Time vs Speed", speeds, times_speed, "Speed (m/s)", "Time (min)")
        logger.add_plot("Range vs Speed", speeds, ranges, "Speed (m/s)", "Range (km)")

    def analyze_battery_variations(self, logger: 'CalculationLogger'):
        """Analyzes performance impact of battery cell count/parallel variations."""
        if not logger: return
        
        logger.log_section("Battery Configuration Analysis")
        logger.log_text("Comparison of different battery pack configurations:")
        
        original_batt = self.params.battery
        base_s = original_batt.s_series
        base_p = original_batt.p_parallel
        
        logger.log_text("This section analyzes how battery choice affects flight performance. Key metrics:")
        logger.log_text("1. **Hover Power ($P_{hover}$)**: Power required to lift the drone's weight.")
        logger.log_text("```math\nP_{hover} \\approx \\frac{(m \\cdot g)^{1.5}}{\\sqrt{2 \\rho A}}\n```")
        logger.log_text("2. **Flight Time**: Duration determined by battery energy ($E$) and power draw.")
        logger.log_text("```math\nt = \\frac{E_{pack} \\cdot \\eta}{P_{hover}}\n```")
        logger.log_text("3. **Specific Power**: Power required per unit mass (efficiency metric).")
        logger.log_text("```math\nP_{spec} = \\frac{P_{hover}}{m_{total}} \\quad [W/kg]\n```")
        
        # Scenarios: -1S, Base, +1S, 2P
        scenarios = [
            ("Base - 1S", base_s - 1, base_p),
            ("Base", base_s, base_p),
            ("Base + 1S", base_s + 1, base_p),
            ("Double Capacity (4S2P)", base_s, base_p * 2),
            ("Double Capacity (3S2P)", 3, base_p * 2)
        ]
        
        logger.log_text("\n| Config | Cells | Total Mass (g) | Hover Power (approx) | Est. Hover Time (min) | Specific Pwr (W/kg) |")
        logger.log_text("| :--- | :--- | :--- | :--- | :--- | :--- |")
        
        # Save original state
        original_params = copy.deepcopy(self.params)
        
        for name, s, p in scenarios:
            if s < 1: continue
            
            # Create modified params
            new_batt = copy.deepcopy(original_batt)
            new_batt.s_series = s
            new_batt.p_parallel = p
            
            self.params.battery = new_batt
            
            # Recalculate
            mass = self.params.mass_g
            power = self.calc_hover_power(mass)
            time = self.calc_flight_time_min(power)
            
            pwr_weight = power / (mass / 1000.0) # W / kg
            
            logger.log_text(f"| {name} | {s}S{p}P | {mass:.1f} | {power:.1f} W | {time:.1f} | {pwr_weight:.1f} |")
            
        # Restore original
        self.params = original_params

    def calc_noise_estimate(self, rpm: float, diameter_inch: float) -> Tuple[float, float]:
        """
        Estimates Propeller Tip Speed and Noise Level (Heuristic).
        Returns: (TipSpeed_mps, Est_dBA)
        """
        if rpm <= 0: return 0.0, 0.0
        
        diameter_m = diameter_inch * 0.0254
        # Tip Speed = angular_vel * radius
        # omega = rpm * 2pi / 60
        tip_speed_mps = (rpm * math.pi * diameter_m) / 60.0
        
        # Heuristic Noise Model:
        # Noise scales with TipMach^5 or ^6.
        # Simple regression model from RC data (very rough):
        # 60dBA @ 50 m/s? 80dBA @ 100 m/s?
        # Let's say: dBA = 20 * log10(RPM) + 40 * log10(D_inch) + C ?
        # Let's use Tip speed directly:
        # dBA approx 40 * log10(V_tip) + 10 (tuned to give ~80dBA at 150m/s)
        # 40 * log10(150) = 40 * 2.17 = 86 + 10 = 96? Too loud.
        # 40 * log10(100) = 80 + 10 = 90.
        # 40 * log10(50) = 68 + 10 = 78.
        # This seems plausible for close range (1m).
        est_dba = 40 * math.log10(tip_speed_mps + 1) + 15 
        
        return tip_speed_mps, est_dba

    def analyze_prop_variations(self, logger: 'CalculationLogger'):
        """Sweeps Propeller Pitch and Diameter."""
        if not logger: return
        
        logger.log_section("Propeller Geometry Analysis")
        
        logger.log_text("Analyzing how pitch and diameter affect efficiency, RPM, and noise. Key relationships:")
        logger.log_text("1. **Momentum Theory Efficiency**: Larger props move more air at lower speeds, improving efficiency.")
        logger.log_text("```math\n\\eta \\propto Diameter\n```")
        logger.log_text("2. **Tip Speed & Noise**: Noise increases drastically with tip speed.")
        logger.log_text("```math\nNoise \\propto V_{tip}^5, \\quad V_{tip} = \\omega \\cdot R\n```")
        logger.log_text("3. **RPM**: Higher pitch requires lower RPM for the same thrust, but may stall if too high.")
        logger.log_text("```math\nRPM \\propto \\frac{1}{\\sqrt{Pitch \\cdot Diameter^4}}\n```")
        
        original_prop = self.params.prop
        original_params = copy.deepcopy(self.params)
        
        # 1. Pitch Sweep
        pitches = []
        efficiencies = [] # g/W
        times_pitch = []
        noises_pitch = []
        rpms_pitch = []
        
        base_d = original_prop.diameter_inch
        
        for p_val in [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5]:
            # Modify pitch
            self.params.prop.pitch_inch = p_val
            
            p_hover = self.calc_hover_power()
            t_hover = self.calc_flight_time_min(p_hover)
            eff = self.params.mass_g / p_hover # g/W
            
            # Recalculate RPM 
            d_m = self.params.prop.diameter_inch * 0.0254
            area_m2 = math.pi * (d_m/2)**2
            weight_n = (self.params.mass_g / 1000.0) * self.env.gravity
            thrust_per_prop = weight_n / self.params.num_props
            # Simple linear model: Ct = 0.04 + 0.08 * (Pitch / Diameter)
            this_ct = self.calculate_ct(p_val, base_d)
            
            n_rps = math.sqrt(thrust_per_prop / (this_ct * self.env.air_density * d_m**4))
            rpm = n_rps * 60
            
            v_tip, dba = self.calc_noise_estimate(rpm, base_d)
            
            pitches.append(p_val)
            efficiencies.append(eff)
            times_pitch.append(t_hover)
            noises_pitch.append(dba)
            rpms_pitch.append(rpm)
            
        # Dual Axis Plot: Efficiency (Left) vs Noise (Right)
        logger.add_dual_axis_plot(
            f"Pitch Sweep (Dia={base_d}\"): Efficiency vs Noise",
            pitches,
            efficiencies, "Efficiency (g/W)",
            noises_pitch, "Est. Noise (dBA)",
            "Pitch (inch)"
        )
        
        # Dual Axis Plot: Efficiency (Left) vs RPM (Right)
        logger.add_dual_axis_plot(
            f"Pitch Sweep (Dia={base_d}\"): Efficiency vs RPM",
            pitches,
            efficiencies, "Efficiency (g/W)",
            rpms_pitch, "Hover RPM",
            "Pitch (inch)"
        )
        
        # Restore Logic for next sweep
        self.params = copy.deepcopy(original_params)
        
        # 2. Diameter Sweep
        diameters = []
        efficiencies_d = []
        times_d = []
        noises_d = []
        rpms_d = []
        base_p = original_prop.pitch_inch
        
        for d_val in [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0]:
             # Modify Diameter
             new_prop_mass = original_prop.mass_g * (d_val / original_prop.diameter_inch)**2
             
             self.params.prop.diameter_inch = d_val
             self.params.prop.mass_g = new_prop_mass
             
             p_hover = self.calc_hover_power()
             t_hover = self.calc_flight_time_min(p_hover)
             eff = self.params.mass_g / p_hover
             
             # Re-calc RPM
             d_m = self.params.prop.diameter_inch * 0.0254
             weight_n = (self.params.mass_g / 1000.0) * self.env.gravity
             thrust_per_prop = weight_n / self.params.num_props
             this_ct = self.calculate_ct(base_p, d_val)
             n_rps = math.sqrt(thrust_per_prop / (this_ct * self.env.air_density * d_m**4))
             rpm = n_rps * 60
             
             v_tip, dba = self.calc_noise_estimate(rpm, d_val)
             
             diameters.append(d_val)
             efficiencies_d.append(eff)
             times_d.append(t_hover)
             noises_d.append(dba)
             rpms_d.append(rpm)
             
        # Dual Axis Plot: Efficiency (Left) vs Noise (Right)
        logger.add_dual_axis_plot(
            f"Diameter Sweep (Pitch={base_p}\"): Efficiency vs Noise",
            diameters,
            efficiencies_d, "Efficiency (g/W)",
            noises_d, "Est. Noise (dBA)",
            "Diameter (inch)"
        )
        
        # Dual Axis Plot: Efficiency (Left) vs RPM (Right)
        logger.add_dual_axis_plot(
            f"Diameter Sweep (Pitch={base_p}\"): Efficiency vs RPM",
            diameters,
            efficiencies_d, "Efficiency (g/W)",
            rpms_d, "Hover RPM",
            "Diameter (inch)"
        )
        
        # Restore
        self.params = original_params

    def analyze_motor_variations(self, logger: 'CalculationLogger'):
        """Analyzes KV variations and Motor Size."""
        if not logger: return
        
        logger.log_section("Motor Selection Analysis")
        
        original_motor = self.params.motor
        original_params = copy.deepcopy(self.params)
        
        logger.log_text("Analyzing how Motor KV affects hover performance. Physics principles:")
        logger.log_text("1. **RPM & Noise (Constant)**: Hover requires a fixed Thrust ($W_{total}$). Since Prop is fixed, RPM and Noise are constant regardless of KV.")
        logger.log_text("```math\nRPM_{hover} = f(Weight, Prop)\n```")
        logger.log_text("2. **Throttle Percentage**: Higher KV motors spin faster per volt, requiring less throttle to reach hover RPM.")
        logger.log_text("```math\nThrottle \\% \\approx \\frac{RPM_{hover}}{KV \\cdot V_{batt}} \\cdot 100\n```")
        logger.log_text("3. **Electrical Efficiency**: Higher KV implies lower torque constant ($K_t$). To produce same torque, current ($I$) increases.")
        logger.log_text("```math\nI_{motor} = \\frac{Torque}{K_t} + I_0, \\quad K_t \\approx \\frac{9.55}{KV}\n```")
        
        # 1. KV Sweep
        kvs = []
        powers = []
        rpms = []
        throttles = []
        
        base_kv = original_motor.kv
        
        # Sweep ±50%
        start_kv = int(base_kv * 0.5)
        end_kv = int(base_kv * 1.5)
        step = int((end_kv - start_kv) / 8)
        
        for kv_val in range(start_kv, end_kv + step, step):
             new_motor = copy.deepcopy(original_motor)
             new_motor.kv = kv_val
             self.params.motor = new_motor
             
             p_hover = self.calc_hover_power()
             
             # Get RPM and Throttle from calc_hover logic or re-calculate?
             # We need to peek inside calc_hover_power or re-do clean calculation here
             # Re-calc for plotting accuracy:
             thrust_per_prop = ((self.params.mass_g / 1000.0) * self.env.gravity) / self.params.num_props
             d_m = self.params.prop.diameter_inch * 0.0254
             # Ct model (as used in analyze_prop)
             ct = self.calculate_ct(self.params.prop.pitch_inch, self.params.prop.diameter_inch)
             n_rps = math.sqrt(thrust_per_prop / (ct * self.env.air_density * d_m**4))
             n_rps = math.sqrt(thrust_per_prop / (ct * self.env.air_density * d_m**4))
             rpm_hover = n_rps * 60
             
             # Max RPM (No Load approx)
             v_batt = self.params.battery.cell_voltage_nominal * self.params.battery.s_series
             rpm_max = kv_val * v_batt
             throttle_pct = (rpm_hover / rpm_max) * 100
             if throttle_pct > 100: throttle_pct = 100
             
             kvs.append(kv_val)
             powers.append(p_hover)
             rpms.append(rpm_hover)
             throttles.append(throttle_pct)
        
        # Unified Dual Axis Plot
        logger.add_dual_axis_plot(
            "Motor KV Sweep: Power vs Throttle",
            kvs,
            powers, "Hover Power (W)",
            throttles, "Hover Throttle (%)",
            "Motor KV"
        )
        
        # 1b. Multi-Voltage Optimization (New)
        logger.log_text("\n**Voltage Impact on Optimal KV**")
        logger.log_text("Analyzing how increasing battery voltage (Cell Count) shifts the required KV range.")
        logger.log_text("As voltage ($V$) increases, satisfying $RPM = KV \\cdot V \\cdot Throttle$ means optimal $KV$ decreases.")
        
        
        voltage_scenarios = [
            ("Base", original_params.battery.s_series),
            ("Base + 1S", original_params.battery.s_series + 1),
            ("Base + 2S", original_params.battery.s_series + 2)
        ]
        
        multi_volt_throttles = {}
        
        for v_name, s_count in voltage_scenarios:
            v_throttles = []
            
            # Use same KV range
            for kv_val in kvs:
                # Recalculate max rpm for this new voltage
                # Assuming Battery is strictly just more cells in series, ignoring mass penalty for this theoretical chart?
                # OR should we account for mass increase? 
                # The user asked: "if we go up with one cell... how does optimal KV change?"
                # Usually implies "for this frame/prop". 
                # If we add cells, weight goes up, Hover RPM goes UP.
                # Let's model the weight penalty to be realistic!
                
                # Copy params
                run_params = copy.deepcopy(original_params)
                
                # Update Battery S
                # We need to update mass too. (Cells increase)
                # But if we just change S, does Capacity change? 
                # Usually "4S 1500mah" vs "6S 1100mah" for same energy.
                # Let's assume we keep the PACK WEIGHT roughly constant (swap to lower capacity cells)?
                # OR we strictly Add Cells (Energy & Weight increase).
                # User phrased "go up with one cell". 
                # Let's assume naive "Add a cell" -> Mass increases. Hover RPM increases.
                
                # 1. Update Battery
                run_params.battery.s_series = s_count
                
                # 2. Update Mass (Approximate: Add cell mass)
                # cell_mass?
                # We have run_params.battery.total_mass_g, but that's a property.
                # We assume the BatteryParams are accurate per cell.
                # Mass is auto-calculated property of BatteryParams if we trust it?
                # Yes, total_mass_g uses cell_mass_g.
                
                # 3. Update Motor KV
                run_params.motor.kv = kv_val
                
                self.params = run_params
                
                # Calc Hover RPM (New Weight)
                p_hover_v = self.calc_hover_power() # Updates internal state if needed
                
                thrust_per_prop = ((self.params.mass_g / 1000.0) * self.env.gravity) / self.params.num_props
                d_m = self.params.prop.diameter_inch * 0.0254
                ct = self.calculate_ct(self.params.prop.pitch_inch, self.params.prop.diameter_inch)
                n_rps = math.sqrt(thrust_per_prop / (ct * self.env.air_density * d_m**4))
                rpm_hover_v = n_rps * 60
                
                # Calc Max RPM
                v_nominal = self.params.battery.cell_voltage_nominal * s_count
                rpm_max_v = kv_val * v_nominal
                
                t_pct = (rpm_hover_v / rpm_max_v) * 100
                if t_pct > 100: t_pct = 100
                v_throttles.append(t_pct)
                
            multi_volt_throttles[f"{s_count}S ({v_name})"] = v_throttles

        self.params = original_params # Restore
        
        logger.add_multi_line_plot(
            "Optimal KV Shift vs Battery Voltage",
            kvs,
            multi_volt_throttles,
            "Motor KV",
            "Hover Throttle (%)"
        )
        logger.log_text("\nComparison of standard motor classes (Mass vs Efficiency trade-off):")
        
        # Define some standard motors
        start_motor = original_motor
        motors = [
            ("Small (1404)", 10.0, 0.15, 0.400, 3500), # R, I0, Mass ?? Mass=10g
            ("Medium (T-Motor F2004)", 16.5, 0.11, 0.550, 3000), 
            ("Large (2004)", 20.0, 0.06, 0.800, 2000),
            ("Heavy (2207)", 35.0, 0.04, 1.200, 1800)
        ]
        
        # Re-map correctly
        # name, mass, res, io, kv?
        # dataclass MotorParams: name, kv, no_load_current_a, resistance_ohm, max_power_w, mass_g
        
        logger.log_text("| Motor Class | Mass (g) | Res (Ohm) | Io (A) | Hover Power (W) | Flight Time (min) |")
        logger.log_text("| :--- | :--- | :--- | :--- | :--- | :--- |")
        
        motor_scenarios = [
            MotorParams("Small (1404)", 3800, 0.15, 0.450, 200, 10.0),
            original_motor, # Medium
            MotorParams("Large (2004)", 1950, 0.06, 0.200, 400, 20.0), # Lower res, higher mass
            MotorParams("Heavy (2207)", 1850, 0.04, 1.200, 800, 35.0)
        ]
        
        for m in motor_scenarios:
             self.params.motor = m
             p = self.calc_hover_power()
             t = self.calc_flight_time_min(p)
             logger.log_text(f"| {m.name} | {m.mass_g} | {m.resistance_ohm} | {m.no_load_current_a} | {p:.1f} | {t:.1f} |")

        # Restore
        self.params = original_params

