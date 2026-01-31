from drone_physics import DronePhysics, DroneParams
import copy

class DroneOptimizer:
    def __init__(self, physics: DronePhysics):
        self.physics = physics

    def find_max_payload_for_time(self, target_time_min: float, tolerance_g: float = 1.0) -> float:
        """
        Calculates max additional payload (g) to achieve at least target_time_min in HOVER.
        Uses binary search.
        """
        min_payload = 0.0
        max_payload = 5000.0 # Upper bound 5kg, reasonable for this size
        
        # Quick check: zero payload time
        hover_p = self.physics.calc_hover_power()
        base_time = self.physics.calc_flight_time_min(hover_p)
        
        if base_time < target_time_min:
            return 0.0 # Cannot even fly empty for that long
            
        optimal_payload = 0.0
        
        for _ in range(20): # Binary search
            mid_payload = (min_payload + max_payload) / 2
            total_mass = self.physics.params.mass_g + mid_payload
            
            p_required = self.physics.calc_hover_power(total_mass)
            time_avail = self.physics.calc_flight_time_min(p_required)
            
            # Physics Limits Check
            feasible, _ = self.physics.is_hover_feasible(total_mass)
            
            if time_avail >= target_time_min and feasible:
                optimal_payload = mid_payload
                min_payload = mid_payload # try more weight
            else:
                max_payload = mid_payload # too heavy or infeasible
                
        return optimal_payload

    def find_max_range_speed(self) -> tuple[float, float, float]:
        """
        Finds the speed (m/s) that gives maximum range.
        Range = Speed * Time
        Returns (speed_mps, range_km, flight_time_min)
        """
        best_range = 0.0
        best_speed = 0.0
        best_time = 0.0
        
        # Scan speeds from 1 m/s to 30 m/s (~100km/h)
        for v in range(1, 31):
            speed = float(v)
            power = self.physics.calc_flight_power(speed)
            time_min = self.physics.calc_flight_time_min(power)
            
            range_km = (speed * (time_min * 60)) / 1000.0
            
            if range_km > best_range:
                best_range = range_km
                best_speed = speed
                best_time = time_min
                
        return best_speed, best_range, best_time

    def calc_flight_time_at_speed(self, speed_mps: float) -> float:
        """Helper to explain flight time at specific speed."""
        power = self.physics.calc_flight_power(speed_mps)
        return self.physics.calc_flight_time_min(power)
