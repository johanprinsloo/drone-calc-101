# **High-level Design: Semi-Autonomous 3.5-Inch Micro-Long-Range UAV Platform**

## **1\. Introduction and Requirements**

The proliferation of unmanned aerial systems (UAS) has diversified into specialized niches. A distinct gap exists for a platform that synthesizes the safety profile of a ducted "CineWhoop," the autonomy of an enterprise-grade flight controller, and the logistical flexibility of field-swappable commodity energy cells.  
This report details the comprehensive design for a **3.5-inch quadcopter** engineered to meet the following agreed-upon requirements:

### **1.1 Requirements Matrix**

| ID | Requirement | Success Criteria | Technical Implication |
| :---- | :---- | :---- | :---- |
| **R1** | **Semi-Autonomous** | Stable Loiter & Waypoint Missions | Requires **Ardupilot** firmware & Compass/Barometer. |
| **R2** | **Long Range Link** | Video & Control \> 2km LOS | High-power VTX (800mW+) & ELRS Control Link. |
| **R3** | **Endurance** | Flight time \> 10 Minutes | High-density **Li-Ion** cells (18650) instead of LiPo. |
| **R4** | **Human Safe** | No exposed propellers | Fully **ducted** frame (CineWhoop architecture). |
| **R5** | **Field Serviceable** | Field-swappable power source | Standard **18650** form factor. |
| **R6** | **Cost & Size** | Minimized footprint & BOM cost | 3.5" Frame Class (Smallest viable for 18650 payload). |
| **R7** | **Indoor Capability** | Non-GPS Position Hold & Altitude | **Optical Flow \+ Lidar** sensor suite. |

To address the constraint of minimizing cost and size while accommodating the substantial mass of 18650 energy storage, this analysis identifies the **3.5-inch propeller class** as the minimum viable airframe size. Smaller 2.5-inch or 3-inch platforms suffer from excessive disc loading when carrying the \~200g payload of a multi-cell Li-Ion pack.

## **2\. Mass Budget Analysis**

This platform prioritizes **capability and flight time**. The estimated All-Up-Weight (AUW) is approximately **473g**.

| Component Category | Selected Part | Qty | Unit Mass (g) | Total Mass (g) | Notes |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **Frame** | SpeedyBee Bee35 (w/ Ducts) | 1 | 138.0 | 138.0 | Robust polycarbonate ducts. |
| **Flight Controller** | **MicoAir F743 V2 AIO** | 1 | 15.0 | 15.0 | H7 Processor, Baro, Blackbox. |
| **Motors** | T-Motor F2004 (3000KV) | 4 | 16.5 | 66.0 | High torque for 3.5" props. |
| **Propellers** | Gemfan D90-3 (3-blade) | 4 | 2.3 | 9.2 | Optimized for duct efficiency. |
| **GPS \+ Compass** | Matek M10Q-5883 | 1 | 10.0 | 10.0 | Essential for Outdoor Autonomy. |
| **Indoor Sensor** | **Matek 3901-L0X** | 1 | 5.0 | 5.0 | **Optical Flow \+ Rangefinder.** |
| **Obstacle Sensor** | **Benewake TF-Luna** | 1 | 5.0 | 5.0 | **Forward Lidar (Optional).** |
| **Receiver** | ELRS EP1 / RP1 | 1 | 2.0 | 2.0 | Negligible weight. |
| **Video TX** | SpeedyBee TX800 | 1 | 5.5 | 5.5 | 800mW Analog. |
| **Camera** | Caddx Ant Nano | 1 | 9.0 | 9.0 |  |
| **Antenna** | 5.8GHz Dipole | 1 | 3.0 | 3.0 |  |
| **Misc** | Hardware, Straps, Solder | 1 | 20.0 | 20.0 | Assembly overhead. |
| **Dry Weight** | *(Drone Only)* |  |  | **287.7 g** |  |
|  |  |  |  |  |  |
| **Battery** | **4S 18650 Pack (Molicel P28A)** | 1 | 185.0 | 185.0 | 4x Cells \+ Wires \+ XT30. |
| **TOTAL AUW** | **All Up Weight** |  |  | **472.7 g** | **Disc Loading: \~18.5 kg/m²** |

## **3\. Cost Breakdown**

The following is an estimated Bill of Materials (BOM) cost based on current average market prices.

| Component | Selected Part | Qty | Unit Price | Total Price |
| :---- | :---- | :---- | :---- | :---- |
| **Flight Controller** | MicoAir F743 V2 AIO | 1 | $85.00 | $85.00 |
| **Frame** | SpeedyBee Bee35 Frame Kit | 1 | $36.00 | $36.00 |
| **Motors** | T-Motor F2004 3000KV | 4 | $18.99 | $75.96 |
| **GPS Module** | Matek M10Q-5883 | 1 | $34.00 | $34.00 |
| **Optical Flow** | Matek 3901-L0X (Lidar/Flow) | 1 | $22.00 | $22.00 |
| **Obstacle Lidar** | Benewake TF-Luna (Optional) | 1 | $25.00 | $25.00 |
| **Video TX** | SpeedyBee TX800 | 1 | $22.00 | $22.00 |
| **Camera** | Caddx Ant Nano | 1 | $19.00 | $19.00 |
| **Receiver** | ELRS EP1 TCXO | 1 | $16.00 | $16.00 |
| **Propellers** | Gemfan D90-3 (Pack of 4\) | 1 | $4.00 | $4.00 |
| **Battery Cells** | Molicel P28A 18650 | 4 | $6.50 | $26.00 |
| **Misc** | Connectors, Wire, Tape | 1 | $15.00 | $15.00 |
| **TOTAL** |  |  |  | \*\*\~$379.96\*\* |

## **4\. Airframe Architecture: The SpeedyBee Bee35**

The **SpeedyBee Bee35** frame is selected as the structural foundation. This frame is explicitly designed for the 3.5-inch standard, featuring a wheelbase of 153mm which offers stability for the ArduPilot inertial navigation system.  
Key architectural advantages include:

1. **Integrated Safety:** The frame utilizes high-toughness injection-molded polycarbonate propeller guards. Unlike carbon fiber rings which can shatter, polycarbonate absorbs energy.  
2. **Avionics Volume:** The Bee35 allows for the 25.5x25.5mm mounting standard required for our MicoAir AIO, with sufficient vertical clearance for the capacitor and wiring harnesses.  
3. **GPS Integration:** The frame design accommodates rear-mounted GPS modules, a critical necessity for ArduPilot's navigation modes.

## **5\. Propulsion System Engineering**

### **5.1 Motor Stator Sizing: 2004 vs. 1404**

For a UAV carrying a 200g battery payload with a total weight approaching 500g, typical 1404 motors lack the thermal mass and torque required.

* **Selected:** **2004 Stator Size (3000KV)**.  
* **Reasoning:** The increased torque of the 2004 motor allows it to spin the heavier 3.5-inch props at the lower, more efficient end of the throttle curve during cruise flight.

### **5.2 Propeller Efficiency**

* **Model:** **Gemfan D90-3**.  
* **Reasoning:** Specifically engineered for 3.5-inch ducts. Its low-profile pitch (3 inches) and specialized tip shape minimize tip vortex generation, maximizing the "effective" thrust produced within the confines of the guard.

## **6\. Avionics and Flight Control**

### **6.1 Flight Controller: MicoAir 743 V2 AIO**

We are utilizing the MicoAir 743 specifically for its **STM32H743** processor.

* **Performance:** The H7 processor runs at 480MHz, vastly outperforming standard F405 boards. This overhead is crucial for ArduPilot's EKF3 (Extended Kalman Filter) to run without "loop time" warnings.  
* **Sensors:** Includes an onboard Barometer, a strict requirement for ArduPilot altitude hold.

### **6.2 Navigation: Matek M10Q-5883**

ArduPilot cannot perform autonomous missions (AUTO) without a 3D position fix and a valid heading.

* **Compass:** Integrated QMC5883L magnetometer is mandatory.  
* **Mounting:** Must be mounted on the rear TPU stalk of the Bee35 to avoid magnetic interference from the battery wires.

### **6.3 Indoor & Obstacle Capability**

To satisfy the requirement for indoor operation and safety:

1. **Optical Flow (Matek 3901-L0X):**  
   * **Function:** This downward-facing sensor acts as an "optical mouse" for the drone. It tracks floor texture to provide horizontal velocity data to the Flight Controller.  
   * **Capability:** Enables **FlowHold** mode. The drone will hover in place indoors without GPS, compensating for drift.  
2. **Obstacle Avoidance (TF-Luna):**  
   * **Function:** A forward-facing Time-of-Flight Lidar sensor.  
   * **Capability:** Enables **Simple Avoidance**. If the drone detects an object within 2 meters (configurable), it will actively brake and refuse to fly forward into the collision.

## **7\. Energy Storage: The 4S Li-Ion Configuration**

To achieve the endurance goals while maintaining authority:

* **Cell Selection:** **Molicel P28A (18650)**. These provide 35A continuous discharge, preventing the voltage sag that plagues standard cells.  
* **Configuration:** **4S (14.8V)**.  
* **Why 4S?** While the user mentioned "at least two batteries," a 2S setup on a 470g drone would require hovering at \>70% throttle, leaving no room for stabilization. A 4S setup allows for a hover at \~35-40% throttle, providing the necessary "overhead" for the flight controller to fight wind gusts.

## **8\. Performance Projections**

* **Hover Wattage:** Est. 125W (Includes Avionics overhead)  
* **Available Energy:** 4S 2800mAh ≈ 41.4 Wh  
* **Theoretical Flight Time:** (41.4 Wh / 125 W) \* 60 ≈ **19.8 Minutes**  
* **Expected Operational Endurance:** **14-16 Minutes** (accounting for drag and maneuvers).

This comfortably exceeds the \>10 minute requirement.

## **9\. References and Component Sources**

1. **Flight Controller:** [MicoAir F743 V2 AIO (MicoAir Store)](https://store.micoair.com/product/micoair743v2-aio-45a/)  
2. **Frame:** [SpeedyBee Bee35 3.5-inch Frame (SpeedyBee)](https://www.google.com/search?q=https://www.speedybee.com/speedybee-bee35-3-5-inch-frame-kit/)  
3. **Motors:** [T-Motor F2004 3000KV (GetFPV)](https://www.getfpv.com/t-motor-f2004-1700kv-3000kv-motor.html)  
4. **GPS & Compass:** [Matek M10Q-5883 GNSS (Matek Systems)](http://www.mateksys.com/?portfolio=m10q-5883)  
5. **Optical Flow Sensor:** [Matek Optical Flow & Lidar 3901-L0X (Matek Systems)](https://www.google.com/search?q=http://www.mateksys.com/?portfolio%3D3901-l0x)  
6. **Obstacle Avoidance Lidar:** [Benewake TF-Luna (Benewake)](https://www.google.com/search?q=https://en.benewake.com/TF-Luna/index_for_pdf.html)  
7. **Propellers:** [Gemfan D90-3 (Gemfan)](https://www.google.com/search?q=https://www.gemfanhobby.com/show/11/181)  
8. **Batteries:** [Molicel P28A 18650 2800mAh 35A (18650BatteryStore)](https://www.google.com/search?q=https://www.18650batterystore.com/products/molicel-p28a-18650-battery)  
9. **ArduPilot Documentation:** [Copter FlowHold Mode (ArduPilot.org)](https://ardupilot.org/copter/docs/flowhold-mode.html)