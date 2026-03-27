"""
Numerical Integration Methods
"""
import numpy as np


class RK4Integrator:
    """
    4th order Runge-Kutta integrator
    Standard method for ODE integration with good accuracy
    """
    
    def __init__(self, dt=0.001):
        """
        Args:
            dt: Integration time step (seconds)
        """
        self.dt = dt
        
    def step(self, dynamics_func, state, u):
        """
        Perform one RK4 integration step
        
        Args:
            dynamics_func: Function that computes state derivatives f(state, u)
            state: Current state vector
            u: Control input
            
        Returns:
            new_state: Updated state after time dt
        """
        # RK4 coefficients
        k1 = dynamics_func(state, u)
        k2 = dynamics_func(state + 0.5 * self.dt * k1, u)
        k3 = dynamics_func(state + 0.5 * self.dt * k2, u)
        k4 = dynamics_func(state + self.dt * k3, u)
        
        # Weighted average
        new_state = state + (self.dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
        
        return new_state
    
    def set_dt(self, dt):
        """Update integration time step"""
        self.dt = dt
