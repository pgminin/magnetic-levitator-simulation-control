"""
core/disturbances.py
====================
Process Disturbance and Measurement Noise (SRS v1.1 Extension)

Non-invasive extension for robustness testing.
Fully backward compatible (F0=0, sigma=0 → original behavior).
"""

import numpy as np


class ProcessDisturbance:
    """
    External force disturbance applied to the ball.
    
    Added as acceleration term in state equation 2:
    ẍ = g - F_mag/M + F_dist/M
    
    where F_dist is the disturbance force.
    """
    
    def __init__(self, F0=0.0, t_on=0.0, disturbance_type='step'):
        """
        Args:
            F0: disturbance amplitude [N] (0 = disabled)
            t_on: activation time [s]
            disturbance_type: 'step' or 'impulse'
        """
        self.F0 = float(F0)
        self.t_on = float(t_on)
        self.disturbance_type = disturbance_type
        
        # For impulse
        self.impulse_duration = 0.1  # [s] default
        
    def get_force(self, t):
        """
        Get disturbance force at time t.
        
        Args:
            t: current time [s]
        
        Returns:
            float: disturbance force [N]
        """
        if self.F0 == 0.0 or t < self.t_on:
            return 0.0
        
        if self.disturbance_type == 'step':
            # Step disturbance: constant after t_on
            return self.F0
        
        elif self.disturbance_type == 'impulse':
            # Rectangular impulse: active for impulse_duration
            if t < self.t_on + self.impulse_duration:
                return self.F0
            else:
                return 0.0
        
        else:
            raise ValueError(f"Unknown disturbance type: {self.disturbance_type}")
    
    def set_impulse_duration(self, duration):
        """Set impulse duration [s]"""
        self.impulse_duration = float(duration)
    
    def is_active(self):
        """Check if disturbance is enabled"""
        return self.F0 != 0.0


class MeasurementNoise:
    """
    Additive Gaussian noise on position measurement.
    
    Measurement seen by controller:
    y_meas = y_true + n(t)
    
    where n(t) ~ N(0, sigma^2)
    
    Plant continues to work with true state (no internal modification).
    """
    
    def __init__(self, sigma=0.0, t_on=0.0, seed=None):
        """
        Args:
            sigma: standard deviation [m] (0 = disabled)
            t_on: activation time [s]
            seed: random seed for reproducibility (None = random)
        """
        self.sigma = float(sigma)
        self.t_on = float(t_on)
        
        # Random number generator
        if seed is not None:
            np.random.seed(seed)
        
    def get_noise(self, t):
        """
        Get noise sample at time t.
        
        Args:
            t: current time [s]
        
        Returns:
            float: noise sample [m]
        """
        if self.sigma == 0.0 or t < self.t_on:
            return 0.0
        
        # Gaussian white noise
        return np.random.normal(0.0, self.sigma)
    
    def is_active(self):
        """Check if noise is enabled"""
        return self.sigma != 0.0


class DisturbanceManager:
    """
    Manager for process disturbance and measurement noise.
    
    Provides unified interface for simulation engine.
    """
    
    def __init__(self):
        """Initialize with no disturbances"""
        self.process_disturbance = ProcessDisturbance(F0=0.0)
        self.measurement_noise = MeasurementNoise(sigma=0.0)
    
    def set_process_disturbance(self, F0, t_on, disturbance_type='step', impulse_duration=0.1):
        """
        Configure process disturbance.
        
        Args:
            F0: amplitude [N]
            t_on: activation time [s]
            disturbance_type: 'step' or 'impulse'
            impulse_duration: duration for impulse [s]
        """
        self.process_disturbance = ProcessDisturbance(F0, t_on, disturbance_type)
        if disturbance_type == 'impulse':
            self.process_disturbance.set_impulse_duration(impulse_duration)
    
    def set_measurement_noise(self, sigma, t_on, seed=None):
        """
        Configure measurement noise.
        
        Args:
            sigma: standard deviation [m]
            t_on: activation time [s]
            seed: random seed (None = random)
        """
        self.measurement_noise = MeasurementNoise(sigma, t_on, seed)
    
    def get_disturbance_force(self, t):
        """Get process disturbance force [N]"""
        return self.process_disturbance.get_force(t)
    
    def get_measurement_noise(self, t):
        """Get measurement noise [m]"""
        return self.measurement_noise.get_noise(t)
    
    def apply_noise_to_measurement(self, y_true, t):
        """
        Apply noise to true measurement.
        
        Args:
            y_true: true measurement value
            t: current time
        
        Returns:
            float: noisy measurement y_meas = y_true + n(t)
        """
        return y_true + self.get_measurement_noise(t)
    
    def has_disturbances(self):
        """Check if any disturbance is active"""
        return (self.process_disturbance.is_active() or 
                self.measurement_noise.is_active())
    
    def summary(self):
        """Generate text summary"""
        lines = []
        lines.append("=" * 50)
        lines.append("DISTURBANCE CONFIGURATION")
        lines.append("=" * 50)
        
        # Process disturbance
        if self.process_disturbance.is_active():
            lines.append(f"Process Disturbance: ENABLED")
            lines.append(f"  Type: {self.process_disturbance.disturbance_type}")
            lines.append(f"  Amplitude F0: {self.process_disturbance.F0:.4f} N")
            lines.append(f"  Activation t_on: {self.process_disturbance.t_on:.2f} s")
            if self.process_disturbance.disturbance_type == 'impulse':
                lines.append(f"  Duration: {self.process_disturbance.impulse_duration:.3f} s")
        else:
            lines.append("Process Disturbance: DISABLED")
        
        lines.append("")
        
        # Measurement noise
        if self.measurement_noise.is_active():
            lines.append(f"Measurement Noise: ENABLED")
            lines.append(f"  Std deviation σ: {self.measurement_noise.sigma:.6f} m")
            lines.append(f"  Activation t_on: {self.measurement_noise.t_on:.2f} s")
        else:
            lines.append("Measurement Noise: DISABLED")
        
        lines.append("=" * 50)
        
        return "\n".join(lines)
