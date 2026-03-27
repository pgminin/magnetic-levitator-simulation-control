#!/usr/bin/env python3
"""
Final working example with realistic parameters
Based on actual magnetic levitation systems
"""
import numpy as np
import matplotlib.pyplot as plt
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import (MagneticLevitationPlant, PositionSensor, HallCurrentSensor,
                  ContinuousZPKController, RK4Integrator, SimulationEngine)
from gui.plotting import plot_simulation_results


def realistic_levitator():
    """
    Realistic magnetic levitator with proper parameters
    Based on typical lab setups
    """
    
    print("\n" + "="*70)
    print(" REALISTIC MAGNETIC LEVITATOR SIMULATION")
    print("="*70)
    
    # Physical parameters (realistic for lab setup)
    M = 0.01      # 10g steel ball
    g = 9.81
    Ka = 2.0      # Amplifier gain (A/V)
    Km = 3e-4     # Magnetic force constant (tuned for stability)
    Ko = 1e-5     # Small damping
    
    z_ref = 0.03  # Reference: 3cm gap
    
    # Calculate equilibrium current
    # At equilibrium: Mg = Km * Im^2 / z^2
    Im_eq = np.sqrt(M * g * z_ref**2 / Km)
    print(f"\nPhysical Parameters:")
    print(f"  Mass: {M*1000:.1f} g")
    print(f"  Reference position: {z_ref*100:.1f} cm")
    print(f"  Required equilibrium current: {Im_eq:.3f} A")
    
    # Bias current for equilibrium (with small offset for stability)
    i0 = Im_eq * 1.05  # Slightly higher to start with upward force
    print(f"  Bias current i0: {i0:.3f} A")
    
    # Create plant
    plant = MagneticLevitationPlant(M=M, g=g, Ka=Ka, i0=i0, Km=Km, Ko=Ko)
    
    # PD controller with lead compensation
    # C(s) = K * (s + z1) * (s + z2) / ((s + p1) * (s + p2) * (s + p3))
    controller = ContinuousZPKController(
        zeros=[-10, -30],    # Lead-lag compensation
        poles=[-5, -80, -150],  # Mix of slow and fast poles
        gain=80,             # Moderate gain
        dt=0.0002            # 5kHz control rate
    )
    
    print(f"\nController Design:")
    print(f"  Type: PD with lead compensation")
    print(f"  Gain: 80")
    print(f"  Zeros: -10, -30 rad/s")
    print(f"  Poles: -5, -80, -150 rad/s")
    print(f"  Control frequency: 5000 Hz")
    
    # Sensors
    pos_sensor = PositionSensor(Kt=1.0, v0=0.0)
    curr_sensor = HallCurrentSensor(Ktrc=1.0)
    
    # High-frequency integration
    integrator = RK4Integrator(dt=0.0002)
    
    # Realistic saturation (±5V control, ±10A with Ka=2)
    u_max = 5.0
    engine = SimulationEngine(plant, controller, integrator,
                             pos_sensor, curr_sensor, -u_max, u_max)
    
    # Simulation
    t_sim = 3.0
    reference = lambda t: z_ref
    
    # Start slightly off equilibrium
    z_init = z_ref * 1.05
    
    print(f"\nSimulation Setup:")
    print(f"  Duration: {t_sim} s")
    print(f"  Initial position: {z_init*100:.2f} cm")
    print(f"  Control limits: ±{u_max} V")
    
    print(f"\nRunning simulation...")
    
    data = engine.run(t_sim=t_sim, reference_func=reference, x1_0=z_init, x2_0=0.0)
    
    # Results
    print("\n" + "-"*70)
    
    if not engine.diverged and data.position[-1] > 0:
        final_pos = data.position[-1]
        final_error = abs(data.error[-1])
        ss_error = np.mean(np.abs(data.error[-1000:]))
        max_pos = np.max(data.position)
        min_pos = np.min(data.position)
        
        print(f"✓ SIMULATION SUCCESSFUL!")
        print(f"\nPerformance Metrics:")
        print(f"  Final position: {final_pos*100:.4f} cm (target: {z_ref*100:.2f} cm)")
        print(f"  Final error: {final_error*1000:.4f} mm")
        print(f"  Steady-state error: {ss_error*1000:.4f} mm")
        print(f"  Position range: [{min_pos*100:.3f}, {max_pos*100:.3f}] cm")
        print(f"  Final control: {data.control[-1]:.3f} V")
        print(f"  Final current: {data.current[-1]:.3f} A")
        
        # Save plot
        fig = plot_simulation_results(data, "Realistic Magnetic Levitator")
        plt.savefig('/home/claude/realistic_levitator.png', dpi=150, bbox_inches='tight')
        plt.close()
        print(f"\n✓ Plot saved: realistic_levitator.png")
        
        success = True
    else:
        print(f"✗ SIMULATION FAILED - System diverged")
        success = False
    
    print("="*70 + "\n")
    
    return success, data if success else None


def demonstrate_step_response():
    """Demonstrate step response"""
    
    print("\n" + "="*70)
    print(" STEP RESPONSE DEMONSTRATION")
    print("="*70)
    
    # Same setup as realistic levitator
    M = 0.01
    g = 9.81
    Ka = 2.0
    Km = 3e-4
    Ko = 1e-5
    z_ref = 0.03
    Im_eq = np.sqrt(M * g * z_ref**2 / Km)
    i0 = Im_eq * 1.05
    
    plant = MagneticLevitationPlant(M=M, g=g, Ka=Ka, i0=i0, Km=Km, Ko=Ko)
    controller = ContinuousZPKController(
        zeros=[-10, -30],
        poles=[-5, -80, -150],
        gain=80,
        dt=0.0002
    )
    
    pos_sensor = PositionSensor(Kt=1.0, v0=0.0)
    curr_sensor = HallCurrentSensor(Ktrc=1.0)
    integrator = RK4Integrator(dt=0.0002)
    
    engine = SimulationEngine(plant, controller, integrator,
                             pos_sensor, curr_sensor, -5.0, 5.0)
    
    # Step reference: start at 3cm, step to 2.5cm at t=1s
    def reference(t):
        if t < 1.0:
            return 0.030
        else:
            return 0.025
    
    data = engine.run(t_sim=3.0, reference_func=reference, x1_0=0.0315, x2_0=0.0)
    
    if not engine.diverged:
        print(f"✓ Step response successful")
        fig = plot_simulation_results(data, "Step Response")
        plt.savefig('/home/claude/step_response.png', dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ Plot saved: step_response.png")
        return True, data
    else:
        print(f"✗ Failed")
        return False, None


if __name__ == '__main__':
    # Run realistic example
    success1, data1 = realistic_levitator()
    
    if success1:
        # Run step response
        success2, data2 = demonstrate_step_response()
        
        if success1 and success2:
            print("\n" + "="*70)
            print("✓✓✓ ALL EXAMPLES SUCCESSFUL! ✓✓✓")
            print("="*70)
            print("\nGenerated files:")
            print("  - realistic_levitator.png")
            print("  - step_response.png")
            print("\nYou can now use these parameters in the GUI!")
            print("="*70 + "\n")
    else:
        print("\nNote: The system is very sensitive to parameters.")
        print("Try adjusting:")
        print("  - Increase Km (magnetic constant)")
        print("  - Decrease M (mass)")
        print("  - Adjust controller zeros/poles")
        print("  - Increase i0 (bias current)")
