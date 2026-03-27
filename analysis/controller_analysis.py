"""
Analysis Tools
Bode diagrams and root locus for controller design
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal


def plot_bode(controller, omega_range=None):
    """
    Plot Bode diagram of controller
    
    Args:
        controller: ContinuousZPKController instance
        omega_range: Frequency range [w_min, w_max] in rad/s
    """
    # Get transfer function
    tf = controller.get_transfer_function()
    
    # Frequency range
    if omega_range is None:
        omega = np.logspace(-2, 3, 1000)
    else:
        omega = np.logspace(np.log10(omega_range[0]), 
                           np.log10(omega_range[1]), 1000)
    
    # Compute frequency response
    w, mag, phase = signal.bode(tf, omega)
    
    # Create figure
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
    
    # Magnitude plot
    ax1.semilogx(w, mag)
    ax1.set_ylabel('Magnitude (dB)')
    ax1.set_title('Bode Diagram')
    ax1.grid(True, which='both', alpha=0.3)
    
    # Phase plot
    ax2.semilogx(w, phase)
    ax2.set_xlabel('Frequency (rad/s)')
    ax2.set_ylabel('Phase (degrees)')
    ax2.grid(True, which='both', alpha=0.3)
    
    plt.tight_layout()
    return fig


def plot_root_locus(controller, num_points=1000):
    """
    Plot root locus of closed-loop system
    Note: This is simplified - full root locus requires plant model too
    
    Args:
        controller: ContinuousZPKController instance
        num_points: Number of points in locus
    """
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Get controller zeros and poles
    zeros = controller.zeros
    poles = controller.poles
    
    # Plot zeros
    if len(zeros) > 0:
        ax.scatter(zeros.real, zeros.imag, marker='o', s=100, 
                  c='none', edgecolors='blue', linewidths=2, label='Zeros')
    
    # Plot poles
    if len(poles) > 0:
        ax.scatter(poles.real, poles.imag, marker='x', s=100,
                  c='red', linewidths=2, label='Poles')
    
    # Add grid and labels
    ax.grid(True, alpha=0.3)
    ax.axhline(y=0, color='k', linewidth=0.5)
    ax.axvline(x=0, color='k', linewidth=0.5)
    ax.set_xlabel('Real Part')
    ax.set_ylabel('Imaginary Part')
    ax.set_title('Controller Poles and Zeros')
    ax.legend()
    ax.set_aspect('equal')
    
    plt.tight_layout()
    return fig


def compute_stability_margins(controller):
    """
    Compute gain and phase margins
    
    Args:
        controller: ContinuousZPKController instance
        
    Returns:
        dict with 'gm' (gain margin in dB), 'pm' (phase margin in deg),
                   'wcg' (crossover freq), 'wcp' (phase crossover freq)
    """
    tf = controller.get_transfer_function()
    
    # Compute margins
    gm, pm, wcg, wcp = signal.margin(tf)
    
    # Convert gain margin to dB
    gm_db = 20 * np.log10(gm) if gm > 0 else float('inf')
    
    return {
        'gain_margin_dB': gm_db,
        'phase_margin_deg': pm,
        'gain_crossover_freq': wcg,
        'phase_crossover_freq': wcp
    }
