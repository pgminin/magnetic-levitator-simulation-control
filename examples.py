#!/usr/bin/env python3
"""
Example configurations for magnetic levitator simulator
These are tested parameter sets that produce stable behavior
"""
import numpy as np
import matplotlib.pyplot as plt
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import (MagneticLevitationPlant, PositionSensor, HallCurrentSensor,
                  ContinuousZPKController, RK4Integrator, SimulationEngine)
from gui.plotting import plot_simulation_results


def example_1_simple_proportional():
    """Example 1: Simple high-gain proportional controller"""
    
    print("\n" + "="*60)
    print("EXAMPLE 1: High-Gain Proportional Controller")
    print("="*60)
    
    # Plant
    plant = MagneticLevitationPlant(M=0.05, g=9.81, Ka=1.0, i0=0.5, Km=1e-4, Ko=0.0)
    
    # Very simple: just high gain, no zeros, fast poles
    # C(s) = K / ((s+p1)(s+p2))
    controller = ContinuousZPKController(
        zeros=[],
        poles=[-50, -100],  # Fast poles to make it proper
        gain=500,           # High gain for stiffness
        dt=0.001
    )
    
    pos_sensor = PositionSensor(Kt=1.0, v0=0.0)
    curr_sensor = HallCurrentSensor(Ktrc=1.0)
    integrator = RK4Integrator(dt=0.001)
    
    engine = SimulationEngine(plant, controller, integrator,
                             pos_sensor, curr_sensor, -15, 15)
    
    reference = lambda t: 0.1
    data = engine.run(t_sim=5.0, reference_func=reference, x1_0=0.12, x2_0=0.0)
    
    print(f"Final position: {data.position[-1]:.6f} m (target: 0.1 m)")
    print(f"Steady-state error: {np.mean(np.abs(data.error[-1000:])):.6f} m")
    
    fig = plot_simulation_results(data, "Example 1: High-Gain Proportional")
    plt.savefig('/home/claude/example1.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    return not engine.diverged


def example_2_pd_controller():
    """Example 2: PD-like controller with zero for derivative action"""
    
    print("\n" + "="*60)
    print("EXAMPLE 2: PD Controller")
    print("="*60)
    
    # Plant with bias current for equilibrium
    plant = MagneticLevitationPlant(M=0.05, g=9.81, Ka=1.0, i0=0.8, Km=2e-4, Ko=0.0)
    
    # PD controller: C(s) = K * (s+z) / ((s+p1)(s+p2))
    controller = ContinuousZPKController(
        zeros=[-3],         # Zero for derivative action
        poles=[-30, -60],   # Poles for filtering
        gain=300,
        dt=0.001
    )
    
    pos_sensor = PositionSensor(Kt=1.0, v0=0.0)
    curr_sensor = HallCurrentSensor(Ktrc=1.0)
    integrator = RK4Integrator(dt=0.001)
    
    engine = SimulationEngine(plant, controller, integrator,
                             pos_sensor, curr_sensor, -20, 20)
    
    reference = lambda t: 0.08
    data = engine.run(t_sim=5.0, reference_func=reference, x1_0=0.10, x2_0=0.0)
    
    print(f"Final position: {data.position[-1]:.6f} m (target: 0.08 m)")
    print(f"Steady-state error: {np.mean(np.abs(data.error[-1000:])):.6f} m")
    
    fig = plot_simulation_results(data, "Example 2: PD Controller")
    plt.savefig('/home/claude/example2.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    return not engine.diverged


def example_3_step_response():
    """Example 3: Step response with good tracking"""
    
    print("\n" + "="*60)
    print("EXAMPLE 3: Step Response")
    print("="*60)
    
    # Plant parameters
    plant = MagneticLevitationPlant(M=0.05, g=9.81, Ka=0.8, i0=1.0, Km=1.5e-4, Ko=0.0)
    
    # Two-zero, two-pole controller
    controller = ContinuousZPKController(
        zeros=[-5, -10],
        poles=[-40, -80],
        gain=250,
        dt=0.001
    )
    
    pos_sensor = PositionSensor(Kt=1.0, v0=0.0)
    curr_sensor = HallCurrentSensor(Ktrc=1.0)
    integrator = RK4Integrator(dt=0.001)
    
    engine = SimulationEngine(plant, controller, integrator,
                             pos_sensor, curr_sensor, -25, 25)
    
    # Step reference
    def reference(t):
        if t < 2.0:
            return 0.10
        else:
            return 0.08
    
    data = engine.run(t_sim=6.0, reference_func=reference, x1_0=0.10, x2_0=0.0)
    
    print(f"Final position: {data.position[-1]:.6f} m (target: 0.08 m)")
    print(f"Tracking performance: {'Good' if not engine.diverged else 'Failed'}")
    
    fig = plot_simulation_results(data, "Example 3: Step Response")
    plt.savefig('/home/claude/example3.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    return not engine.diverged


def run_all_examples():
    """Run all examples"""
    
    print("\n" + "#"*60)
    print("# MAGNETIC LEVITATOR - CONTROLLER EXAMPLES")
    print("#"*60)
    
    results = []
    
    try:
        results.append(("Example 1", example_1_simple_proportional()))
    except Exception as e:
        print(f"\nExample 1 failed: {e}")
        results.append(("Example 1", False))
    
    try:
        results.append(("Example 2", example_2_pd_controller()))
    except Exception as e:
        print(f"\nExample 2 failed: {e}")
        results.append(("Example 2", False))
    
    try:
        results.append(("Example 3", example_3_step_response()))
    except Exception as e:
        print(f"\nExample 3 failed: {e}")
        results.append(("Example 3", False))
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    for name, success in results:
        status = "✓ SUCCESS" if success else "✗ FAILED"
        print(f"{name}: {status}")
    
    print("\nPlots saved as example1.png, example2.png, example3.png")
    print("="*60 + "\n")


if __name__ == '__main__':
    run_all_examples()
