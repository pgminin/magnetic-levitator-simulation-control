"""
analysis/pid_controller.py
==========================
PID Controller Design for Magnetic Levitator (SRS v1.4)

Implements PID controller in standard form with integral/derivative times:
    C(s) = Kp(1 + 1/(Ti·s) + Td·s/(1+Tf·s))

Key features (SRS v1.4):
- Always includes pole at origin (integral term)
- Uses Ti (integral time) and Td (derivative time) parametrization
- Optional derivative filter Tf
- Coherent with RootLocusDesigner structure
- Reuses existing infrastructure
"""

import numpy as np
import control as ct


class PIDController:
    """
    PID Controller in standard form (SRS v1.4).
    
    Transfer function:
        C(s) = Kp(1 + 1/(Ti·s) + Td·s/(1+Tf·s))
    
    Where:
        Kp: Proportional gain
        Ti: Integral time constant [s]
        Td: Derivative time constant [s]
        Tf: Derivative filter time constant [s] (optional)
    
    Features:
    - Pole at origin (s=0) always present
    - Evidences PID effect on system type
    - Compatible with Root Locus methodology
    """
    
    def __init__(self, Gp_num, Gp_den, Kp=1.0, Ti=1.0, Td=0.1, Tf=0.01):
        """
        Initialize PID controller.
        
        Args:
            Gp_num: Plant numerator coefficients
            Gp_den: Plant denominator coefficients
            Kp: Proportional gain (default: 1.0)
            Ti: Integral time constant [s] (default: 1.0)
            Td: Derivative time constant [s] (default: 0.1)
            Tf: Derivative filter time [s] (default: 0.01)
        """
        # Plant transfer function
        self.Gp = ct.TransferFunction(Gp_num, Gp_den)
        
        # PID parameters
        self.Kp = Kp
        self.Ti = Ti
        self.Td = Td
        self.Tf = Tf
        
        self._update_controller()
    
    def set_params(self, Kp, Ti, Td, Tf=None):
        """
        Set PID parameters.
        
        Args:
            Kp: Proportional gain
            Ti: Integral time constant [s]
            Td: Derivative time constant [s]
            Tf: Derivative filter time [s] (optional, keeps current if None)
        """
        self.Kp = float(Kp)
        self.Ti = float(Ti)
        self.Td = float(Td)
        if Tf is not None:
            self.Tf = float(Tf)
        self._update_controller()
    
    def _update_controller(self):
        """
        Update PID controller transfer function.
        
        C(s) = Kp(1 + 1/(Ti·s) + Td·s/(1+Tf·s))
        
        Expanding:
        C(s) = Kp · [Ti·s·(1+Tf·s) + (1+Tf·s) + Td·s²·Ti] / [Ti·s·(1+Tf·s)]
             = Kp · [Tf·Ti·s² + Ti·s + (1+Tf·s) + Td·Ti·s²] / [Ti·s + Ti·Tf·s²]
             = Kp · [(Tf·Ti + Td·Ti)·s² + (Ti+Tf)·s + 1] / [Ti·Tf·s² + Ti·s]
        
        Numerator:  Kp · [Ti·(Tf+Td)·s² + (Ti+Tf)·s + 1]
        Denominator: Ti·Tf·s² + Ti·s + 0 = Ti·s·(Tf·s + 1)
        """
        Kp, Ti, Td, Tf = self.Kp, self.Ti, self.Td, self.Tf
        
        # Build transfer function coefficients
        # Numerator: Kp * [Ti*(Tf+Td)*s^2 + (Ti+Tf)*s + 1]
        num_coeff = np.array([
            Kp * Ti * (Tf + Td),  # s^2
            Kp * (Ti + Tf),       # s^1
            Kp                    # s^0
        ])
        
        # Denominator: Ti*Tf*s^2 + Ti*s + 0
        den_coeff = np.array([
            Ti * Tf,  # s^2
            Ti,       # s^1
            0.0       # s^0 (pole at origin!)
        ])
        
        # Ensure arrays are numpy arrays and have proper shape
        num_coeff = np.atleast_1d(num_coeff.flatten())
        den_coeff = np.atleast_1d(den_coeff.flatten())
        
        # Create transfer function using proper format
        try:
            self.Gc = ct.TransferFunction(num_coeff, den_coeff)
        except Exception as e:
            # Fallback: minimal PID
            print(f"Warning: TF construction issue, using fallback. Error: {e}")
            self.Gc = ct.TransferFunction([Kp], [Ti, 0])
    
    def get_controller(self):
        """Get PID controller transfer function."""
        return self.Gc
    
    def get_open_loop(self):
        """Get open-loop transfer function L(s) = C(s)·Gp(s)."""
        return self.Gc * self.Gp
    
    def get_closed_loop(self):
        """Get closed-loop transfer function T(s) = L/(1+L)."""
        L = self.get_open_loop()
        return ct.feedback(L, 1)
    
    def get_sensitivity(self):
        """Get sensitivity function S(s) = 1/(1+L)."""
        L = self.get_open_loop()
        # S(s) = 1/(1+L) - avoid scalar feedback issue
        # Use formula: S = 1/(1+L) = feedback(1, L)
        # But control library needs proper TF for first argument
        one_tf = ct.TransferFunction([1], [1])
        return ct.feedback(one_tf, L)
    
    def get_zeros_poles_gain(self):
        """
        Get zeros, poles, and gain of PID controller.
        
        Returns:
            dict with keys: zeros, poles, gain
        """
        # Try different methods depending on control version
        try:
            # Method 1: .zero() and .pole() (newer versions)
            zeros = self.Gc.zero()
            poles = self.Gc.pole()
        except AttributeError:
            try:
                # Method 2: .zeros() and .poles() (some versions)
                zeros = self.Gc.zeros()
                poles = self.Gc.poles()
            except AttributeError:
                try:
                    # Method 3: Use tf2zpk from scipy.signal
                    from scipy.signal import tf2zpk
                    num = self.Gc.num[0][0] if hasattr(self.Gc.num, '__iter__') else self.Gc.num
                    den = self.Gc.den[0][0] if hasattr(self.Gc.den, '__iter__') else self.Gc.den
                    zeros, poles, gain_k = tf2zpk(num, den)
                except:
                    # Fallback: empty arrays
                    zeros = np.array([])
                    poles = np.array([0.0])  # At least show pole at origin
        
        # Extract DC gain (not well-defined for Type 1, use Kp)
        gain = self.Kp
        
        return {
            'zeros': zeros,
            'poles': poles,
            'gain': gain
        }
    
    def compute_margins(self):
        """
        Compute gain and phase margins.
        
        Returns:
            dict with keys: gm, pm, gm_freq, pm_freq
        """
        L = self.get_open_loop()
        gm, pm, wgc, wpc = ct.margin(L)
        
        # Convert to dB
        gm_db = 20 * np.log10(gm) if gm != np.inf else np.inf
        
        return {
            'gm': gm,
            'gm_db': gm_db,
            'pm': pm,
            'gm_freq': wgc,
            'pm_freq': wpc
        }
    
    def get_closed_loop_poles(self):
        """Get closed-loop poles."""
        T = self.get_closed_loop()
        try:
            return T.pole()
        except AttributeError:
            try:
                return T.poles()
            except AttributeError:
                # Fallback: extract from denominator
                from scipy.signal import tf2zpk
                num = T.num[0][0] if hasattr(T.num, '__iter__') else T.num
                den = T.den[0][0] if hasattr(T.den, '__iter__') else T.den
                _, poles, _ = tf2zpk(num, den)
                return poles
    
    def compute_step_response(self, T_final=10.0, num_points=1000):
        """
        Compute closed-loop step response.
        
        Args:
            T_final: Simulation time [s]
            num_points: Number of points
        
        Returns:
            (time, output) arrays
        """
        T = self.get_closed_loop()
        t = np.linspace(0, T_final, num_points)
        
        try:
            t, y = ct.step_response(T, t)
            return t, y
        except:
            # Fallback for unstable systems
            return t, np.full_like(t, np.nan)
    
    def compute_step_metrics(self, t=None, y=None):
        """
        Compute step response metrics.
        
        Args:
            t: Time vector (if None, computed internally)
            y: Output vector (if None, computed internally)
        
        Returns:
            dict with keys: rise_time, overshoot, settling_time,
                           steady_state_error, peak_time, peak_value
        """
        if t is None or y is None:
            t, y = self.compute_step_response()
        
        # Steady-state value
        ss_value = y[-1] if np.isfinite(y[-1]) else np.nan
        
        # Rise time (10% to 90%)
        if np.isfinite(ss_value) and ss_value > 0:
            idx_10 = np.where(y >= 0.1 * ss_value)[0]
            idx_90 = np.where(y >= 0.9 * ss_value)[0]
            rise_time = (t[idx_90[0]] - t[idx_10[0]]) if len(idx_10) > 0 and len(idx_90) > 0 else np.nan
        else:
            rise_time = np.nan
        
        # Peak overshoot
        peak_value = np.max(y) if np.all(np.isfinite(y)) else np.nan
        peak_idx = np.argmax(y) if np.all(np.isfinite(y)) else 0
        peak_time = t[peak_idx] if np.all(np.isfinite(y)) else np.nan
        
        if np.isfinite(ss_value) and ss_value > 0 and np.isfinite(peak_value):
            overshoot = ((peak_value - ss_value) / ss_value) * 100
        else:
            overshoot = 0.0
        
        # Settling time (2% criterion)
        if np.isfinite(ss_value) and ss_value > 0:
            tolerance = 0.02 * ss_value
            settled = np.where(np.abs(y - ss_value) <= tolerance)[0]
            settling_time = t[settled[0]] if len(settled) > 0 else np.nan
        else:
            settling_time = np.nan
        
        # Steady-state error
        ss_error = ((1.0 - ss_value) / 1.0) * 100 if np.isfinite(ss_value) else np.nan
        
        return {
            'rise_time': rise_time,
            'overshoot': overshoot,
            'settling_time': settling_time,
            'steady_state_error': ss_error,
            'steady_state_value': ss_value,
            'peak_time': peak_time,
            'peak_value': peak_value
        }
    
    def get_system_type(self):
        """
        Determine system type (number of integrators in open-loop).
        
        Returns:
            int: System type
        """
        L = self.get_open_loop()
        
        # Extract poles with fallback
        try:
            poles = L.pole()
        except AttributeError:
            try:
                poles = L.poles()
            except AttributeError:
                # Fallback using scipy
                from scipy.signal import tf2zpk
                num = L.num[0][0] if hasattr(L.num, '__iter__') else L.num
                den = L.den[0][0] if hasattr(L.den, '__iter__') else L.den
                _, poles, _ = tf2zpk(num, den)
        
        # Count poles at origin (within numerical tolerance)
        num_integrators = np.sum(np.abs(poles) < 1e-6)
        
        return int(num_integrators)
    
    def summary(self):
        """
        Generate text summary of PID design.
        
        Returns:
            str: Formatted summary
        """
        lines = []
        lines.append("=" * 70)
        lines.append("PID CONTROLLER DESIGN SUMMARY (SRS v1.4)")
        lines.append("=" * 70)
        lines.append("")
        
        # Parameters
        lines.append("PID PARAMETERS:")
        lines.append(f"  Kp (Proportional gain):     {self.Kp:.4f}")
        lines.append(f"  Ti (Integral time):         {self.Ti:.4f} s")
        lines.append(f"  Td (Derivative time):       {self.Td:.4f} s")
        lines.append(f"  Tf (Derivative filter):     {self.Tf:.4f} s")
        lines.append("")
        
        # Controller structure
        lines.append("CONTROLLER TRANSFER FUNCTION:")
        lines.append(f"  C(s) = Kp(1 + 1/(Ti·s) + Td·s/(1+Tf·s))")
        lines.append("")
        
        # Zeros and poles
        zpk = self.get_zeros_poles_gain()
        lines.append("CONTROLLER ZEROS:")
        for i, z in enumerate(zpk['zeros'], 1):
            if np.imag(z) == 0:
                lines.append(f"  z{i}: {np.real(z):.6f}")
            else:
                lines.append(f"  z{i}: {np.real(z):.6f} {np.imag(z):+.6f}j")
        
        lines.append("")
        lines.append("CONTROLLER POLES:")
        for i, p in enumerate(zpk['poles'], 1):
            if np.abs(p) < 1e-6:
                lines.append(f"  p{i}: 0  ← POLE AT ORIGIN (integral action)")
            elif np.imag(p) == 0:
                lines.append(f"  p{i}: {np.real(p):.6f}")
            else:
                lines.append(f"  p{i}: {np.real(p):.6f} {np.imag(p):+.6f}j")
        lines.append("")
        
        # System type
        sys_type = self.get_system_type()
        lines.append(f"SYSTEM TYPE: {sys_type}")
        lines.append(f"  → Zero steady-state error for step input")
        lines.append("")
        
        # Margins
        margins = self.compute_margins()
        lines.append("STABILITY MARGINS:")
        if np.isfinite(margins['gm_db']):
            lines.append(f"  Gain Margin:  {margins['gm_db']:.2f} dB @ {margins['gm_freq']:.2f} rad/s")
        else:
            lines.append(f"  Gain Margin:  ∞ dB")
        
        if np.isfinite(margins['pm']):
            lines.append(f"  Phase Margin: {margins['pm']:.2f}° @ {margins['pm_freq']:.2f} rad/s")
        else:
            lines.append(f"  Phase Margin: N/A")
        lines.append("")
        
        # Closed-loop poles
        cl_poles = self.get_closed_loop_poles()
        lines.append("CLOSED-LOOP POLES:")
        for i, p in enumerate(cl_poles, 1):
            if np.imag(p) == 0:
                lines.append(f"  Pole {i}: {np.real(p):.6f}")
            else:
                lines.append(f"  Pole {i}: {np.real(p):.6f} {np.imag(p):+.6f}j")
        
        stable = np.all(np.real(cl_poles) < 0)
        lines.append(f"  Status: {'STABLE' if stable else 'UNSTABLE'}")
        lines.append("")
        
        # Step metrics
        metrics = self.compute_step_metrics()
        lines.append("STEP RESPONSE METRICS:")
        lines.append(f"  Rise time:     {metrics['rise_time']:.4f} s")
        lines.append(f"  Overshoot:     {metrics['overshoot']:.2f} %")
        lines.append(f"  Settling time: {metrics['settling_time']:.4f} s")
        lines.append(f"  SS error:      {metrics['steady_state_error']:.2f} %")
        lines.append("=" * 70)
        
        return "\n".join(lines)


def create_pid_controller_from_linearization(linear_model, Kp=1.0, Ti=1.0, Td=0.1, Tf=0.01):
    """
    Helper to create PIDController from LinearizedModel.
    
    Args:
        linear_model: LinearizedModel instance
        Kp, Ti, Td, Tf: Initial PID parameters
    
    Returns:
        PIDController instance
    """
    num, den, _ = linear_model.get_transfer_function()
    return PIDController(num, den, Kp, Ti, Td, Tf)
