from drone_physics import DroneParams, DronePhysics, BatteryParams, MotorParams, PropellerParams, FrameParams
from optimizer import DroneOptimizer
from calculation_logger import CalculationLogger

def main():
    try:
        drone_params = DroneParams.load_from_toml("drone_spec.toml")
    except FileNotFoundError:
        print("Error: drone_spec.toml not found. Please create it first.")
        return
        
    physics = DronePhysics(drone_params)
    optimizer = DroneOptimizer(physics)
    
    logger = CalculationLogger("Full_Drone_Analysis")
    
    # 1. Configuration
    physics.log_configuration(logger)
    physics.calc_battery_stats(logger)
    
    # 2. Baseline Hover
    logger.log_section("Baseline Hover Performance")
    p_hover = physics.calc_hover_power(logger=logger)
    t_hover = physics.calc_flight_time_min(p_hover, logger=logger)
    print(f"Hover Power: {p_hover:.1f} W, Time: {t_hover:.1f} min")

    # 3. Speed Profile
    logger.log_section("Speed Profile Analysis")
    logger.log_text("This analysis estimates power consumption across a range of forward flight speeds. The model accounts for:")
    logger.log_text("1. **Parasitic Drag**: Aerodynamic resistance of the body, increasing with the square of speed.")
    logger.log_text("```math\nF_{drag} = 0.5 \\cdot \\rho \\cdot v^2 \\cdot C_d \\cdot A\n```")
    logger.log_text("2. **Thrust Requirement**: Total thrust must overcome both Weight and Drag.")
    logger.log_text("```math\nT_{total} = \\sqrt{W^2 + F_{drag}^2}\n```")
    logger.log_text("3. **Transitional Lift**: At higher speeds, the propeller becomes more efficient (lower induced power).")
    logger.log_text("4. **Blade Profile Drag**: As speed increases, the advancing blades experience higher drag.")
    
    print(f"Calculating Speed Profile...")
    speeds = []
    powers = []
    times = []
    ranges = []
    
    for v in [0, 5, 10, 15, 20, 25, 30]:
        if v == 0:
            p = physics.calc_hover_power() # Don't log individual steps for the loop to keep report clean
        else:
            p = physics.calc_flight_power(float(v))
        
        t = physics.calc_flight_time_min(p)
        r = (float(v) * t * 60) / 1000.0
        
        speeds.append(v)
        powers.append(p)
        times.append(t)
        ranges.append(r)
        
    logger.add_plot("Power vs Speed", speeds, powers, "Speed (m/s)", "Power (W)")
    logger.add_plot("Range vs Speed", speeds, ranges, "Speed (m/s)", "Range (km)")

    # 4. Payload Optimization (Stepped)
    logger.log_section("Payload Optimization Scenarios")
    print(f"Calculating Payload Scenarios...")
    
    # Create a summary table in markdown
    logger.log_text("\n| Target Time (min) | Max Additional Payload (g) | Total AUW (g) |")
    logger.log_text("| :--- | :--- | :--- |")
    
    for target in [10, 12.5, 15, 17.5, 20]:
        payload = optimizer.find_max_payload_for_time(target)
        auw = drone_params.mass_g + payload
        logger.log_text(f"| {target} | {payload:.1f} | {auw:.1f} |")

    # 5. Max Range
    logger.log_section("Max Range Optimization")
    print(f"Calculating Max Range...")
    speed, rng, time = optimizer.find_max_range_speed()
    
    # Log the details of the best speed (re-run with logger)
    physics.calc_flight_power(speed, logger=logger)
    physics.calc_flight_time_min(physics.calc_flight_power(speed), logger=logger)
    
    logger.log_text(f"\n**Optimal Cruise Speed:** {speed:.1f} m/s")
    logger.log_text(f"**Max Range:** {rng:.2f} km")

    # 6. Sensitivity Plots
    physics.analyze_battery_variations(logger)
    physics.analyze_prop_variations(logger)
    physics.analyze_motor_variations(logger)
    physics.generate_sensitivity_plots(logger)
    
    report_path = logger.write()
    print(f"\nAnalysis Complete. Report generated: {report_path}")

if __name__ == "__main__":
    main()
