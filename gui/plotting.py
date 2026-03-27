"""
Plotting utilities for simulation results
"""
import matplotlib.pyplot as plt


def plot_simulation_results(data, title="Magnetic Levitator Simulation", z0=None):
    """
    Plot all simulation signals
    
    Args:
        data: SimulationData object
        title: Figure title
        z0: Operating point (equilibrium position) in meters
        
    Returns:
        matplotlib figure
    """
    fig, axes = plt.subplots(3, 2, figsize=(14, 10))
    fig.suptitle(title, fontsize=14, fontweight='bold')
    
    # Position and z0 operating point
    axes[0, 0].plot(data.time, data.position, color='#4a9eff', linewidth=2, label='Position z(t)')  # Bright blue
    if z0 is not None:
        axes[0, 0].axhline(y=z0, color='#ff6b35', linestyle='--', 
                          label=f'Operating Point z₀ = {z0*1000:.1f} mm', linewidth=2)
    axes[0, 0].set_ylabel('Position (m)')
    axes[0, 0].set_xlabel('Time (s)')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    axes[0, 0].set_title('Position Tracking')
    
    # Output signal
    axes[0, 1].plot(data.time, data.output, color='#00d9ff', linewidth=2)  # Cyan
    axes[0, 1].axhline(y=0, color='#ff6b35', linestyle='--', alpha=0.5, label='y = 0 (at z₀)')
    axes[0, 1].set_ylabel('Output y(t) (V)')
    axes[0, 1].set_xlabel('Time (s)')
    axes[0, 1].grid(True, alpha=0.3)
    axes[0, 1].set_title('Sensor Output')
    axes[0, 1].legend()
    
    # Control signal
    axes[1, 0].plot(data.time, data.control, color='#ff6b35', linewidth=2, label='u(t)')  # Orange on dark bg
    axes[1, 0].set_ylabel('Control u(t) (V)')
    axes[1, 0].set_xlabel('Time (s)')
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].set_title('Control Signal')
    axes[1, 0].axhline(y=0, color='gray', linestyle='--', alpha=0.3)
    
    # Add statistics in legend
    if len(data.control) > 0:
        u_mean = data.control.mean()
        u_max = data.control.max()
        u_min = data.control.min()
        axes[1, 0].legend([f'u(t): [{u_min:.3f}, {u_max:.3f}] V, μ={u_mean:.3f}V'], 
                         loc='upper right', fontsize=8)
    
    # Error
    axes[1, 1].plot(data.time, data.error, color='#ff3366', linewidth=2)  # Bright red
    axes[1, 1].set_ylabel('Error e(t) (V)')
    axes[1, 1].set_xlabel('Time (s)')
    axes[1, 1].grid(True, alpha=0.3)
    axes[1, 1].set_title('Tracking Error')
    axes[1, 1].axhline(y=0, color='gray', linestyle='--', alpha=0.5)
    
    # Current
    axes[2, 0].plot(data.time, data.current, color='#ff6bff', linewidth=2)  # Magenta
    axes[2, 0].set_ylabel('Current Im(t) (A)')
    axes[2, 0].set_xlabel('Time (s)')
    axes[2, 0].grid(True, alpha=0.3)
    axes[2, 0].set_title('Electromagnet Current')
    
    # Voltage (Hall sensor)
    axes[2, 1].plot(data.time, data.voltage, color='#00ff88', linewidth=2)  # Bright green
    axes[2, 1].set_ylabel('Voltage Vtrc(t) (V)')
    axes[2, 1].set_xlabel('Time (s)')
    axes[2, 1].grid(True, alpha=0.3)
    axes[2, 1].set_title('Current Sensor Voltage')
    
    plt.tight_layout()
    return fig


def plot_phase_portrait(data):
    """
    Plot phase portrait (position vs velocity)
    
    Args:
        data: SimulationData object
        
    Returns:
        matplotlib figure
    """
    # Compute velocity by numerical differentiation
    velocity = []
    for i in range(len(data.time)):
        if i == 0:
            v = 0.0
        else:
            dt = data.time[i] - data.time[i-1]
            v = (data.position[i] - data.position[i-1]) / dt if dt > 0 else 0.0
        velocity.append(v)
    
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.plot(data.position, velocity, 'b-', linewidth=1.5)
    ax.plot(data.position[0], velocity[0], 'go', markersize=10, label='Start')
    ax.plot(data.position[-1], velocity[-1], 'ro', markersize=10, label='End')
    ax.set_xlabel('Position z (m)')
    ax.set_ylabel('Velocity dz/dt (m/s)')
    ax.set_title('Phase Portrait')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    plt.tight_layout()
    return fig
