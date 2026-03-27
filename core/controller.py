"""
Controller Models
Implements continuous (analog) and discrete-time controllers
"""
import numpy as np
from scipy import signal


class BaseController:
    """Base class for all controllers"""
    
    def compute(self, error, t):
        """
        Compute control output
        
        Args:
            error: Control error e(t) = r(t) - y(t)
            t: Current time
            
        Returns:
            u: Control signal
        """
        raise NotImplementedError
        
    def reset(self):
        """Reset controller internal state"""
        pass


class ContinuousZPKController(BaseController):
    """
    Continuous-time controller in Zero-Pole-Gain form
    
    C(s) = K * prod(s - zi) / prod(s - pi)
    
    Implemented using state-space representation for simulation
    """
    
    def __init__(self, zeros, poles, gain, dt=0.001):
        """
        Args:
            zeros: List of zeros
            poles: List of poles
            gain: Controller gain K
            dt: Simulation time step (for discrete integration)
        """
        self.zeros = np.array(zeros) if len(zeros) > 0 else np.array([])
        self.poles = np.array(poles)
        self.gain = gain
        self.dt = dt
        
        # Convert ZPK to state-space for time-domain simulation
        self._create_state_space()
        
    def _create_state_space(self):
        """Convert ZPK to state-space representation"""
        if len(self.poles) == 0:
            # Pure gain
            self.A = np.array([[]])
            self.B = np.array([[]])
            self.C = np.array([[]])
            self.D = np.array([[self.gain]])
            self.state = np.array([])
        else:
            # Create state-space from ZPK
            num, den = signal.zpk2tf(self.zeros, self.poles, self.gain)
            
            # Convert to state-space
            self.ss = signal.TransferFunction(num, den)
            A, B, C, D = signal.tf2ss(num, den)
            
            self.A = A
            self.B = B.flatten()
            self.C = C.flatten()
            self.D = float(D.flatten()[0]) if hasattr(D, 'flatten') else float(D)
            
            # Initialize state
            self.state = np.zeros(len(self.poles))
    
    def compute(self, error, t):
        """
        Compute control output using state-space representation
        
        Args:
            error: Control error
            t: Current time (not used for time-invariant system)
            
        Returns:
            u: Control output
        """
        if len(self.state) == 0:
            # Pure gain
            return self.gain * error
        
        # Output equation: u = C*x + D*e
        u = np.dot(self.C, self.state) + self.D * error
        
        # State update: x_dot = A*x + B*e (using Euler for simplicity)
        # For better accuracy, could use RK4 here too
        x_dot = np.dot(self.A, self.state) + self.B * error
        self.state = self.state + x_dot * self.dt
        
        return u
    
    def reset(self):
        """Reset controller state"""
        if len(self.state) > 0:
            self.state = np.zeros(len(self.poles))
    
    def get_transfer_function(self):
        """
        Get transfer function for analysis
        
        Returns:
            scipy.signal.TransferFunction object
        """
        num, den = signal.zpk2tf(self.zeros, self.poles, self.gain)
        return signal.TransferFunction(num, den)


class ContinuousTFController(BaseController):
    """
    Continuous-time controller in Transfer Function form (numerator/denominator).
    
    C(s) = N(s) / D(s) = (a_n*s^n + ... + a_1*s + a_0) / (b_m*s^m + ... + b_1*s + b_0)
    
    This form supports controllers with complex conjugate poles/zeros,
    such as PID controllers, lead-lag networks, etc.
    
    Implemented using state-space representation for simulation.
    """
    
    def __init__(self, num, den, dt=0.001):
        """
        Args:
            num: Numerator coefficients [a_n, a_{n-1}, ..., a_1, a_0] (high to low order)
            den: Denominator coefficients [b_m, b_{m-1}, ..., b_1, b_0] (high to low order)
            dt: Simulation time step (for discrete integration)
        """
        self.num = np.array(num).flatten()
        self.den = np.array(den).flatten()
        self.dt = dt
        
        # Convert TF to state-space for time-domain simulation
        self._create_state_space()
    
    def _create_state_space(self):
        """Convert transfer function to state-space representation"""
        # Handle pure gain case
        if len(self.den) == 1:
            # Pure gain: C(s) = num[0]/den[0]
            gain = float(self.num[0] / self.den[0])
            self.A = np.array([[]])
            self.B = np.array([[]])
            self.C = np.array([[]])
            self.D = np.array([[gain]])
            self.state = np.array([])
        else:
            # Convert to state-space using scipy
            try:
                A, B, C, D = signal.tf2ss(self.num, self.den)
                
                self.A = A
                self.B = B.flatten()
                self.C = C.flatten()
                self.D = float(D.flatten()[0]) if hasattr(D, 'flatten') else float(D)
                
                # Initialize state (order = len(den) - 1)
                self.state = np.zeros(len(self.den) - 1)
                
                # Check stability of A matrix (eigenvalues should have negative real part)
                eigenvalues = np.linalg.eigvals(self.A) if len(self.A) > 0 else []
                max_real = np.max(np.real(eigenvalues)) if len(eigenvalues) > 0 else -np.inf
                
                if max_real > -0.01:
                    print(f"⚠️ WARNING: Controller has poles near imaginary axis!")
                    print(f"   Max real(λ) = {max_real:.6f}")
                    print(f"   This may cause numerical instability in simulation.")
                
                # Check dt suitability (Nyquist-like criterion for integration)
                if len(eigenvalues) > 0:
                    fastest_pole = np.max(np.abs(eigenvalues))
                    recommended_dt = 0.1 / fastest_pole if fastest_pole > 0 else self.dt
                    if self.dt > recommended_dt:
                        print(f"⚠️ WARNING: dt={self.dt:.4f}s may be too large!")
                        print(f"   Fastest pole: {fastest_pole:.2f} rad/s")
                        print(f"   Recommended dt < {recommended_dt:.4f}s")
                        print(f"   Consider reducing simulation dt.")
                
            except Exception as e:
                # Fallback: pure gain
                print(f"Warning: TF to SS conversion failed ({e}), using D term only")
                self.A = np.array([[]])
                self.B = np.array([[]])
                self.C = np.array([[]])
                self.D = float(self.num[-1] / self.den[-1])
                self.state = np.array([])
    
    def compute(self, error, t):
        """
        Compute control output using state-space representation.
        
        Args:
            error: Control error e(t) = r(t) - y(t)
            t: Current time (not used for time-invariant system)
            
        Returns:
            u: Control output
        """
        if len(self.state) == 0:
            # Pure gain
            return self.D * error
        
        # Output equation: u = C*x + D*e
        u = np.dot(self.C, self.state) + self.D * error
        
        # State update using RK4 (more stable for integrators and stiff systems)
        # x_dot = A*x + B*e
        def state_derivative(x, e):
            return np.dot(self.A, x) + self.B * e
        
        # RK4 integration
        k1 = state_derivative(self.state, error)
        k2 = state_derivative(self.state + 0.5 * self.dt * k1, error)
        k3 = state_derivative(self.state + 0.5 * self.dt * k2, error)
        k4 = state_derivative(self.state + self.dt * k3, error)
        
        self.state = self.state + (self.dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
        
        return u
    
    def reset(self):
        """Reset controller state"""
        if len(self.state) > 0:
            self.state = np.zeros(len(self.state))
    
    def get_transfer_function(self):
        """
        Get transfer function for analysis.
        
        Returns:
            scipy.signal.TransferFunction object
        """
        return signal.TransferFunction(self.num, self.den)


class DiscreteController(BaseController):
    """
    Discrete-time controller
    Implements difference equation: u[k] = f(e[k], e[k-1], ..., u[k-1], ...)
    """
    
    def __init__(self, num_coeffs, den_coeffs, Tc):
        """
        Args:
            num_coeffs: Numerator coefficients [b0, b1, b2, ...]
            den_coeffs: Denominator coefficients [1, a1, a2, ...] (a0=1)
            Tc: Sampling time
        """
        self.num_coeffs = np.array(num_coeffs)
        self.den_coeffs = np.array(den_coeffs)
        self.Tc = Tc
        
        # History buffers
        self.error_history = []
        self.output_history = []
        
        self.last_sample_time = -Tc  # Force immediate sample
        
    def compute(self, error, t):
        """
        Compute control output (sample-and-hold)
        
        Args:
            error: Control error
            t: Current time
            
        Returns:
            u: Control output
        """
        # Check if it's time to sample
        if t - self.last_sample_time >= self.Tc - 1e-9:
            # Sample error
            self.error_history.insert(0, error)
            if len(self.error_history) > len(self.num_coeffs):
                self.error_history.pop()
            
            # Compute output using difference equation
            u = 0.0
            
            # Numerator terms (error history)
            for i, b in enumerate(self.num_coeffs):
                if i < len(self.error_history):
                    u += b * self.error_history[i]
            
            # Denominator terms (output history)
            for i, a in enumerate(self.den_coeffs[1:], start=1):
                if i-1 < len(self.output_history):
                    u -= a * self.output_history[i-1]
            
            # Store output
            self.output_history.insert(0, u)
            if len(self.output_history) > len(self.den_coeffs) - 1:
                self.output_history.pop()
            
            self.last_sample_time = t
            self.current_output = u
            
        # Return current output (sample-and-hold)
        return self.current_output if hasattr(self, 'current_output') else 0.0
    
    def reset(self):
        """Reset controller state"""
        self.error_history = []
        self.output_history = []
        self.last_sample_time = -self.Tc
        if hasattr(self, 'current_output'):
            del self.current_output


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_controller_from_control_tf(control_tf, dt=0.001):
    """
    Create a ContinuousTFController from a python-control TransferFunction.
    
    This is useful for converting controllers designed in the frequency domain
    (using python-control library) to time-domain simulation controllers.
    
    Args:
        control_tf: control.TransferFunction object from python-control library
        dt: Simulation time step [s] (default: 0.001)
    
    Returns:
        ContinuousTFController instance ready for simulation
    
    Example:
        >>> import control as ct
        >>> # Design PID in frequency domain
        >>> Gc = ct.TransferFunction([0.006, 0.11, 1.0], [0.001, 0.1, 0.0])
        >>> # Convert for simulation
        >>> controller = create_controller_from_control_tf(Gc, dt=0.001)
        >>> # Use in simulation
        >>> u = controller.compute(error, t)
    """
    # Extract numerator and denominator
    # Handle different formats of control library
    try:
        # Try accessing as nested arrays (newer versions)
        num = control_tf.num[0][0] if hasattr(control_tf.num, '__iter__') and len(control_tf.num) > 0 else control_tf.num
        den = control_tf.den[0][0] if hasattr(control_tf.den, '__iter__') and len(control_tf.den) > 0 else control_tf.den
    except (IndexError, TypeError):
        # Fallback: direct access
        num = control_tf.num
        den = control_tf.den
    
    # Ensure arrays
    num = np.atleast_1d(np.array(num).flatten())
    den = np.atleast_1d(np.array(den).flatten())
    
    return ContinuousTFController(num, den, dt=dt)


def create_zpk_controller(zeros, poles, gain, dt=0.001):
    """
    Create a ContinuousZPKController (backward compatibility helper).
    
    Args:
        zeros: List of controller zeros
        poles: List of controller poles
        gain: Controller gain
        dt: Simulation time step [s]
    
    Returns:
        ContinuousZPKController instance
    """
    return ContinuousZPKController(zeros, poles, gain, dt=dt)
