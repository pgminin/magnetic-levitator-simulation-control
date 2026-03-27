#!/usr/bin/env python3
"""
Simple test script for magnetic levitator simulator
Tests core functionality without GUI
"""
import numpy as np
import matplotlib.pyplot as plt
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import (MagneticLevitationPlant, PositionSensor, HallCurrentSensor,
                  ContinuousZPKController, RK4Integrator, SimulationEngine)
from gui.plotting import plot_simulation_results


def test_basic_simulation():
    """Test basic simulation with simple PD controller"""
    
    print("=" * 60)
    print("Magnetic Levitator Simulator - Test Script")
    print("=" * 60)
    
    # Plant parameters (typical values)
    M = 0.05      # Mass (kg)
    g = 9.81      # Gravity (m/s²)
    Ka = 1.0      # Current gain
    i0 = 0.0      # Bias current
    Km = 1e-4     # Magnetic constant
    Ko = 0.0      # Friction
    
    # Sensor parameters
    Kt = 1.0      # Position sensor gain
    v0 = 0.0      # Position sensor offset
    Ktrc = 1.0    # Current sensor gain
    
    # Controller: PD-like controller
    # C(s) = K * (s + z) / ((s + p1)(s + p2))
    K = 150       # Controller gain
    zeros = [-5]  # One zero
    poles = [-10, -20]  # Two poles for proper transfer function
    
    # Saturation limits
    u_min = -10.0
    u_max = 10.0
    
    # Simulation parameters
    t_sim = 10.0   # Simulation time (seconds)
    dt = 0.001     # Integration step
    x1_0 = 0.15    # Initial position (m)
    x2_0 = 0.0     # Initial velocity (m/s)
    reference = 0.1  # Desired position (m)
    
    print("\nPlant Parameters:")
    print(f"  Mass M = {M} kg")
    print(f"  Gravity g = {g} m/s²")
    print(f"  Magnetic constant Km = {Km}")
    
    print("\nController Parameters:")
    print(f"  Type: Continuous ZPK")
    print(f"  Gain K = {K}")
    print(f"  Zeros = {zeros}")
    print(f"  Poles = {poles}")
    
    print("\nSimulation Parameters:")
    print(f"  Duration = {t_sim} s")
    print(f"  Time step dt = {dt} s")
    print(f"  Initial position x1(0) = {x1_0} m")
    print(f"  Reference position = {reference} m")
    
    # Create components
    print("\nCreating simulation components...")
    plant = MagneticLevitationPlant(M, g, Ka, i0, Km, Ko)
    pos_sensor = PositionSensor(Kt, v0)
    curr_sensor = HallCurrentSensor(Ktrc)
    controller = ContinuousZPKController(zeros, poles, K, dt)
    integrator = RK4Integrator(dt)
    
    # Create simulation engine
    engine = SimulationEngine(plant, controller, integrator,
                             pos_sensor, curr_sensor, u_min, u_max)
    
    # Reference function (step input)
    def reference_func(t):
        return reference
    
    # Run simulation
    print("\nRunning simulation...")
    data = engine.run(t_sim, reference_func, x1_0, x2_0)
    
    if engine.diverged:
        print("\nWARNING: Simulation diverged!")
    else:
        print("\nSimulation completed successfully!")
    
    # Compute performance metrics
    steady_state_idx = int(0.8 * len(data.time))  # Last 20% of simulation
    steady_state_error = np.mean(np.abs(data.error[steady_state_idx:]))
    max_overshoot = np.max(data.position) - reference
    
    print("\nPerformance Metrics:")
    print(f"  Steady-state error: {steady_state_error:.6f} m")
    print(f"  Max overshoot: {max_overshoot:.6f} m")
    print(f"  Final position: {data.position[-1]:.6f} m")
    print(f"  Final control: {data.control[-1]:.3f} V")
    
    # Plot results
    print("\nGenerating plots...")
    fig = plot_simulation_results(data, "Magnetic Levitator Test Simulation")
    plt.show()
    
    print("\nTest completed!")
    print("=" * 60)


if __name__ == '__main__':
    test_basic_simulation()
