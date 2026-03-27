#!/usr/bin/env python3
"""
Physical analysis and controller design helper
"""
import numpy as np
import matplotlib.pyplot as plt
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import (MagneticLevitationPlant, PositionSensor, HallCurrentSensor,
                  ContinuousZPKController, RK4Integrator, SimulationEngine)
from gui.plotting import plot_simulation_results


def find_equilibrium(M=0.05, g=9.81, Km=1e-4, z_target=0.1):
    """
    Find required current for equilibrium at given position
    
    At equilibrium: g = Km * Im^2 / (M * z^2)
    So: Im = sqrt(M * g * z^2 / Km)
    """
    Im_eq = np.sqrt(M * g * z_target**2 / Km)
    print(f"\nEquilibrium Analysis:")
    print(f"  Target position: {z_target} m")
    print(f"  Mass: {M} kg")
    print(f"  Required current: {Im_eq:.3f} A")
    print(f"  Magnetic force: {Km * Im_eq**2:.6f} N")
    print(f"  Gravitational force: {M * g:.6f} N")
    
    return Im_eq


def working_example():
    """
    Working example with properly tuned parameters
    The key is to have enough magnetic force capability AND correct bias current
    """
    
    print("\n" + "="*60)
    print("WORKING EXAMPLE: Properly Tuned Levitator")
    print("="*60)
    
    # Physical parameters
    M = 0.02      # Smaller mass (20g) - easier to levitate
    g = 9.81
    Ka = 1.0
    Km = 5e-4     # Stronger magnetic force
    Ko = 0.0
    
    z_target = 0.05  # Target position: 5 cm
    
    # Find required equilibrium current
    Im_eq = find_equilibrium(M, g, Km, z_target)
    
    # Set bias current to provide equilibrium
    # Im = Ka * u + i0
    # At equilibrium with u=0, we want Im = Im_eq, so i0 = Im_eq
    i0 = Im_eq
    
    print(f"  Setting bias current i0 = {i0:.3f} A")
    
    # Plant
    plant = MagneticLevitationPlant(M=M, g=g, Ka=Ka, i0=i0, Km=Km, Ko=Ko)
    
    # Strong controller with derivative action
    controller = ContinuousZPKController(
        zeros=[-20],        # Derivative action
        poles=[-100, -200], # Fast poles
        gain=500,           # High gain
        dt=0.0005           # Smaller time step
    )
    
    pos_sensor = PositionSensor(Kt=1.0, v0=0.0)
    curr_sensor = HallCurrentSensor(Ktrc=1.0)
    integrator = RK4Integrator(dt=0.0005)
    
    # Wider saturation limits
    engine = SimulationEngine(plant, controller, integrator,
                             pos_sensor, curr_sensor, -10, 10)
    
    reference = lambda t: z_target
    
    # Start close to equilibrium
    z_init = z_target + 0.005
    
    print(f"\nStarting simulation...")
    print(f"  Initial position: {z_init} m")
    
    data = engine.run(t_sim=5.0, reference_func=reference, x1_0=z_init, x2_0=0.0)
    
    if not engine.diverged:
        print(f"\n✓ SUCCESS!")
        print(f"  Final position: {data.position[-1]:.6f} m (target: {z_target} m)")
        print(f"  Final error: {data.error[-1]:.6f} m")
        print(f"  Steady-state error: {np.mean(np.abs(data.error[-1000:])):.6f} m")
        print(f"  Final control signal: {data.control[-1]:.3f} V")
        
        fig = plot_simulation_results(data, "Working Magnetic Levitator")
        plt.savefig('/home/claude/working_example.png', dpi=150, bbox_inches='tight')
        plt.close()
        print(f"\nPlot saved as working_example.png")
    else:
        print("\n✗ System diverged - need more tuning")
        # Still save the plot to see what happened
        fig = plot_simulation_results(data, "Failed Attempt")
        plt.savefig('/home/claude/failed_attempt.png', dpi=150, bbox_inches='tight')
        plt.close()
    
    return not engine.diverged


def test_different_gains():
    """Test system with different gains to find stable region"""
    
    print("\n" + "="*60)
    print("GAIN SWEEP TEST")
    print("="*60)
    
    M = 0.02
    g = 9.81
    Km = 5e-4
    z_target = 0.05
    
    gains = [100, 500, 1000, 2000, 5000]
    
    for K in gains:
        print(f"\nTesting gain K = {K}...")
        
        plant = MagneticLevitationPlant(M=M, g=g, Ka=1.0, i0=0.0, Km=Km, Ko=0.0)
        controller = ContinuousZPKController(
            zeros=[],
            poles=[-100, -200],
            gain=K,
            dt=0.0005
        )
        
        pos_sensor = PositionSensor(Kt=1.0, v0=0.0)
        curr_sensor = HallCurrentSensor(Ktrc=1.0)
        integrator = RK4Integrator(dt=0.0005)
        
        engine = SimulationEngine(plant, controller, integrator,
                                 pos_sensor, curr_sensor, -50, 50)
        
        reference = lambda t: z_target
        
        try:
            data = engine.run(t_sim=2.0, reference_func=reference, 
                            x1_0=z_target+0.01, x2_0=0.0)
            
            if not engine.diverged:
                final_error = np.mean(np.abs(data.error[-500:]))
                print(f"  ✓ Stable! Final error: {final_error:.6f} m")
            else:
                print(f"  ✗ Diverged")
        except:
            print(f"  ✗ Simulation error")


if __name__ == '__main__':
    # Test with different gains first
    test_different_gains()
    
    # Then run the working example
    success = working_example()
    
    if success:
        print("\n" + "="*60)
        print("SUCCESS! Working configuration found.")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("System still unstable. Try:")
        print("  1. Increase controller gain further")
        print("  2. Decrease mass M")
        print("  3. Increase magnetic constant Km")
        print("  4. Start closer to equilibrium")
        print("="*60)
