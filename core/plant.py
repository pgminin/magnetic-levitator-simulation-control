"""
Magnetic Levitation Plant Model
Implements the nonlinear dynamics of the magnetic levitator
"""
import numpy as np


class MagneticLevitationPlant:
    """
    Nonlinear model of magnetic levitator system
    
    State variables:
        x1 = z (position)
        x2 = z_dot (velocity)
    
    Dynamics:
        Im = Ka * u + i0
        x1_dot = x2
        x2_dot = g - (Km * Im^2 + Ko) / (M * x1^2)
    """
    
    def __init__(self, M=0.05, g=9.81, Ka=1.0, i0=0.0, Km=1e-4, Ko=0.0):
        """
        Initialize plant parameters
        
        Args:
            M: Mass of levitating object (kg)
            g: Gravity acceleration (m/s^2)
            Ka: Current amplifier gain
            i0: Bias current (A)
            Km: Magnetic force constant
            Ko: Friction/damping constant
        """
        self.M = M
        self.g = g
        self.Ka = Ka
        self.i0 = i0
        self.Km = Km
        self.Ko = Ko
        
        # State vector [x1, x2] = [position, velocity]
        self.state = np.array([0.1, 0.0])  # Default initial condition
        
    def set_state(self, x1, x2):
        """Set initial conditions"""
        if x1 <= 0:
            raise ValueError("Position x1 must be positive")
        self.state = np.array([x1, x2])
        
    def get_state(self):
        """Get current state"""
        return self.state.copy()
    
    def dynamics(self, state, u):
        """
        Compute state derivatives
        
        Args:
            state: [x1, x2] current state
            u: control input (voltage)
            
        Returns:
            state_dot: [x1_dot, x2_dot]
        """
        x1, x2 = state
        
        # Check positivity constraint
        if x1 <= 0:
            # Collision with electromagnet - stop simulation
            return np.array([0.0, 0.0])
        
        # Current through electromagnet
        Im = self.Ka * u + self.i0
        
        # State derivatives
        x1_dot = x2
        
        # Nonlinear acceleration term
        # Prevent numerical issues with very small x1
        if x1 < 1e-6:
            x1 = 1e-6
            
        magnetic_force = self.Km * Im**2
        x2_dot = self.g - (magnetic_force + self.Ko) / (self.M * x1**2)
        
        return np.array([x1_dot, x2_dot])
    
    def update(self, u, dt):
        """
        Update state with given control input
        
        Args:
            u: control input
            dt: time step
            
        Returns:
            new_state
        """
        # Simple Euler integration (will be replaced by RK4 in integrator)
        state_dot = self.dynamics(self.state, u)
        self.state = self.state + state_dot * dt
        
        # Enforce constraint
        if self.state[0] <= 0:
            self.state[0] = 0.0
            self.state[1] = 0.0
            
        return self.state.copy()


class PositionSensor:
    """Position sensor model y = Kt * (x1 - z0) + v0"""
    
    def __init__(self, Kt=1.0, z0=0.0, v0=0.0):
        """
        Args:
            Kt: Sensor gain [V/m]
            z0: Operating point (equilibrium position) [m]
            v0: Sensor offset [V]
        """
        self.Kt = Kt
        self.z0 = z0
        self.v0 = v0
        
    def measure(self, x1):
        """
        Get position measurement
        Returns bipolar signal centered at z0
        """
        return self.Kt * (x1 - self.z0) + self.v0


class HallCurrentSensor:
    """Hall effect current sensor Vtrc = Ktrc * Im"""
    
    def __init__(self, Ktrc=1.0):
        """
        Args:
            Ktrc: Current sensor gain
        """
        self.Ktrc = Ktrc
        
    def measure(self, Im):
        """Get current measurement"""
        return self.Ktrc * Im
