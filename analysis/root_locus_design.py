"""
analysis/root_locus_design.py
==============================
Root Locus Design for Magnetic Levitator (SRS v1.0)

Lead compensator synthesis using root locus method.
Uses linearized plant model Gp(s) from linearization module.
"""

import numpy as np
import control as ct
from scipy import signal


class RootLocusDesigner:
    """
    Root locus based controller design.
    
    SRS Requirements:
    - RF-S1: Display Gp(s) transfer function
    - RF-S2: Manual entry of lead network parameters (z, p)
    - RF-S3: Continuous gain K adjustment via slider
    - RF-S4: Generate and display root locus of L(s)
    - RF-S5: Highlight closed-loop poles for current K
    - RF-S6: Automatic closed-loop pole calculation
    - RF-S7: Step response computation for T(s)
    - RF-S8: Automatic calculation of rise time, overshoot, settling time, steady-state error
    """
    
    def __init__(self, Gp_num, Gp_den):
        """
        Args:
            Gp_num: numerator coefficients of Gp(s)
            Gp_den: denominator coefficients of Gp(s)
        """
        # Plant transfer function
        self.Gp = ct.TransferFunction(Gp_num, Gp_den)
        
        # Lead compensator (initialized to default)
        self.z = -29.0  # zero
        self.p = -150.0  # pole
        self.K = 1.0    # gain
        
        self._update_compensator()
    
    def _update_compensator(self):
        """
        Update Gc(s) = K * (s - z) / (s - p)
        
        Note: z and p are negative (e.g., z=-29, p=-150)
        DC gain: Gc(0) = K * (-z) / (-p) = K * z / p
        """
        # Gc(s) = K * (s - z) / (s - p)
        # Numerator: K * (s - z) = K*s - K*z
        # Denominator: (s - p) = s - p
        self.Gc = ct.TransferFunction([self.K, -self.K * self.z], [1, -self.p])
    
    def set_compensator_params(self, z, p, K):
        """
        RF-S2, RF-S3: Set lead compensator parameters
        
        Gc(s) = K * (s - z) / (s - p)
        
        Args:
            z: zero location (negative, e.g., -29)
            p: pole location (negative, e.g., -150, |p| > |z| for lead)
            K: gain (can be negative for feedback)
        
        DC Gain: Gc(0) = K * (-z) / (-p) = K * z / p
        """
        self.z = float(z)
        self.p = float(p)
        self.K = float(K)
        self._update_compensator()
    
    def set_compensator_leadlag(self, zeros, poles, K):
        """
        Set Lead-Lag compensator parameters
        
        Gc(s) = K * (s - z1)(s - z2) / [(s - p1)(s - p2)]
        
        Args:
            zeros: list of zero locations [z1, z2] (negative values)
            poles: list of pole locations [p1, p2] (negative values)
            K: overall gain
        
        Example:
            zeros = [-27, -4.5]  # Lead zero, Lag zero
            poles = [-150, -0.5] # Lead pole, Lag pole
            K = -1.0
        """
        # Convert to arrays
        z1, z2 = float(zeros[0]), float(zeros[1])
        p1, p2 = float(poles[0]), float(poles[1])
        self.K = float(K)
        
        # Create compensator transfer function
        # Gc(s) = K * (s - z1)(s - z2) / [(s - p1)(s - p2)]
        num = [self.K, -self.K * (z1 + z2), self.K * z1 * z2]
        den = [1, -(p1 + p2), p1 * p2]
        
        self.Gc = ct.TransferFunction(num, den)
        
        # Store for later reference
        self.z = z1  # Store first zero for compatibility
        self.p = p1  # Store first pole for compatibility
    
    def get_dc_gain(self):
        """
        Get DC gain of compensator
        
        Returns:
            float: Gc(0) = K * (-z) / (-p)
        """
        if self.p == 0:
            return float('inf')
        return self.K * (-self.z) / (-self.p)
    
    def get_open_loop(self):
        """
        RF-S4: Get open-loop system L(s) = Gc(s) * Gp(s)
        
        Returns:
            control.TransferFunction: L(s)
        """
        return self.Gc * self.Gp
    
    def get_closed_loop(self):
        """
        Get closed-loop system T(s) = L(s) / (1 + L(s))
        
        Returns:
            control.TransferFunction: T(s)
        """
        L = self.get_open_loop()
        return ct.feedback(L, 1)
    
    def compute_root_locus(self, kvect=None):
        """
        RF-S4: Compute root locus of L(s)
        
        Args:
            kvect: array of gain values (if None, auto-generated)
        
        Returns:
            tuple: (rlist, klist)
                rlist: root locations for each gain
                klist: corresponding gain values
        """
        L = self.Gc * self.Gp
        
        if kvect is None:
            # Auto-generate gain range
            kvect = np.logspace(-2, 3, 1000)
        
        rlist, klist = ct.root_locus(L, kvect=kvect, plot=False)
        
        return rlist, klist
    
    def get_closed_loop_poles(self, K=None):
        """
        RF-S5, RF-S6: Get closed-loop poles for specific gain
        
        Args:
            K: gain value (if None, uses self.K)
        
        Returns:
            ndarray: closed-loop pole locations
        """
        if K is not None:
            # Temporarily set K
            K_orig = self.K
            self.K = K
            self._update_compensator()
        
        T = self.get_closed_loop()
        poles = ct.poles(T)
        
        if K is not None:
            # Restore original K
            self.K = K_orig
            self._update_compensator()
        
        return poles
    
    def compute_step_response(self, T_final=10.0, num_points=1000):
        """
        RF-S7: Compute step response of closed-loop system T(s)
        
        Args:
            T_final: simulation time [s]
            num_points: number of time points
        
        Returns:
            tuple: (t, y)
                t: time vector
                y: step response
        """
        T = self.get_closed_loop()
        
        t = np.linspace(0, T_final, num_points)
        t, y = ct.step_response(T, t)
        
        return t, y
    
    def compute_step_metrics(self, t=None, y=None):
        """
        RF-S8: Compute step response metrics
        
        Args:
            t: time vector (if None, computes new response)
            y: step response (if None, computes new response)
        
        Returns:
            dict: metrics
                - rise_time: 10-90% rise time [s]
                - overshoot: percentage overshoot [%]
                - settling_time: 2% settling time [s]
                - steady_state_error: error at final time [%]
                - peak_time: time to peak [s]
                - peak_value: peak value
        """
        if t is None or y is None:
            t, y = self.compute_step_response()
        
        metrics = {}
        
        # Final value (steady-state)
        y_final = y[-1]
        metrics['steady_state_value'] = y_final
        
        # Steady-state error (reference = 1)
        metrics['steady_state_error'] = abs(1.0 - y_final) * 100
        
        # Rise time (10% to 90%)
        idx_10 = np.where(y >= 0.1 * y_final)[0]
        idx_90 = np.where(y >= 0.9 * y_final)[0]
        
        if len(idx_10) > 0 and len(idx_90) > 0:
            metrics['rise_time'] = t[idx_90[0]] - t[idx_10[0]]
        else:
            metrics['rise_time'] = np.nan
        
        # Peak overshoot
        y_peak = np.max(y)
        metrics['peak_value'] = y_peak
        metrics['peak_time'] = t[np.argmax(y)]
        
        if y_final > 0:
            metrics['overshoot'] = ((y_peak - y_final) / y_final) * 100
        else:
            metrics['overshoot'] = 0.0
        
        # Settling time (2% criterion)
        settling_band = 0.02 * y_final
        settled = np.abs(y - y_final) <= settling_band
        
        # Find last time outside band
        idx_unsettled = np.where(~settled)[0]
        if len(idx_unsettled) > 0:
            metrics['settling_time'] = t[idx_unsettled[-1]]
        else:
            metrics['settling_time'] = 0.0
        
        return metrics
    
    def get_plant_poles(self):
        """
        RF-S1: Get plant poles
        
        Returns:
            ndarray: pole locations of Gp(s)
        """
        return ct.poles(self.Gp)
    
    def get_plant_zeros(self):
        """
        RF-S1: Get plant zeros
        
        Returns:
            ndarray: zero locations of Gp(s)
        """
        return ct.zeros(self.Gp)
    
    def summary(self):
        """
        Generate text summary
        
        Returns:
            str: formatted summary
        """
        lines = []
        lines.append("=" * 60)
        lines.append("ROOT LOCUS DESIGN SUMMARY")
        lines.append("=" * 60)
        lines.append("")
        
        # Plant info
        lines.append("PLANT Gp(s):")
        plant_poles = self.get_plant_poles()
        for i, p in enumerate(plant_poles, 1):
            if np.imag(p) == 0:
                lines.append(f"  Pole {i}: {np.real(p):.6f}")
            else:
                lines.append(f"  Pole {i}: {np.real(p):.6f} {np.imag(p):+.6f}j")
        lines.append("")
        
        # Compensator
        lines.append("LEAD COMPENSATOR Gc(s) = K*(s-z)/(s-p):")
        lines.append(f"  Zero z: {self.z:.4f}")
        lines.append(f"  Pole p: {self.p:.4f}")
        lines.append(f"  Gain K: {self.K:.4f}")
        lines.append(f"  DC gain: {self.get_dc_gain():.4f}")
        lines.append("")
        
        # Closed-loop poles
        cl_poles = self.get_closed_loop_poles()
        lines.append("CLOSED-LOOP POLES:")
        for i, p in enumerate(cl_poles, 1):
            if np.imag(p) == 0:
                lines.append(f"  {i}: {np.real(p):.6f}")
            else:
                lines.append(f"  {i}: {np.real(p):.6f} {np.imag(p):+.6f}j")
        
        # Stability
        stable = np.all(np.real(cl_poles) < 0)
        lines.append(f"  Status: {'STABLE' if stable else 'UNSTABLE'}")
        lines.append("")
        
        # Step metrics
        metrics = self.compute_step_metrics()
        lines.append("STEP RESPONSE METRICS:")
        lines.append(f"  Rise time:        {metrics['rise_time']:.4f} s")
        lines.append(f"  Overshoot:        {metrics['overshoot']:.2f} %")
        lines.append(f"  Settling time:    {metrics['settling_time']:.4f} s")
        lines.append(f"  SS error:         {metrics['steady_state_error']:.2f} %")
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    # ========================================================================
    # SRS v1.2 EXTENSION: Frequency Analysis (Disturbance & Noise)
    # ========================================================================
    
    def get_disturbance_to_output_tf(self):
        """
        SRS v1.2: Compute Y(s)/D(s) = G(s) / (1 + L(s))
        
        Disturbance rejection transfer function.
        Shows how process disturbances affect the output.
        
        Returns:
            control.TransferFunction: Y/D transfer function
        """
        L = self.get_open_loop()  # L(s) = Gc(s) * Gp(s)
        
        # Y/D = Gp / (1 + L)
        # Sensitivity function S(s) multiplied by Gp
        num = self.Gp.num[0][0]
        den = self.Gp.den[0][0] + L.num[0][0]  # 1 + L in denominator
        
        # Use control library for proper TF algebra
        S = ct.feedback(1, L)  # S(s) = 1/(1+L)
        Y_D = self.Gp * S
        
        return Y_D
    
    def get_noise_to_output_tf(self):
        """
        SRS v1.2: Compute Y(s)/N(s) = -L(s) / (1 + L(s))
        
        Noise sensitivity transfer function.
        Shows how measurement noise propagates to output.
        
        Returns:
            control.TransferFunction: Y/N transfer function
        """
        L = self.get_open_loop()  # L(s) = Gc(s) * Gp(s)
        
        # Y/N = -L / (1 + L) = -T(s)
        # where T(s) is the complementary sensitivity
        T = ct.feedback(L, 1)  # T(s) = L/(1+L)
        Y_N = -T  # Negative sign
        
        return Y_N
    
    def compute_disturbance_rejection_bode(self, omega=None):
        """
        SRS v1.2: Compute Bode plot data for Y(s)/D(s)
        
        Args:
            omega: frequency vector [rad/s] (None = auto)
        
        Returns:
            tuple: (omega, mag_dB, phase_deg)
        """
        Y_D = self.get_disturbance_to_output_tf()
        
        if omega is None:
            omega = np.logspace(-2, 3, 500)
        
        mag, phase, omega = ct.bode(Y_D, omega, plot=False)
        mag_dB = 20 * np.log10(mag)
        phase_deg = np.rad2deg(phase)
        
        return omega, mag_dB, phase_deg
    
    def compute_noise_sensitivity_bode(self, omega=None):
        """
        SRS v1.2: Compute Bode plot data for Y(s)/N(s)
        
        Args:
            omega: frequency vector [rad/s] (None = auto)
        
        Returns:
            tuple: (omega, mag_dB, phase_deg)
        """
        Y_N = self.get_noise_to_output_tf()
        
        if omega is None:
            omega = np.logspace(-2, 3, 500)
        
        mag, phase, omega = ct.bode(Y_N, omega, plot=False)
        mag_dB = 20 * np.log10(mag)
        phase_deg = np.rad2deg(phase)
        
        return omega, mag_dB, phase_deg


def create_designer_from_linearization(linear_model):
    """
    Helper to create RootLocusDesigner from LinearizedModel
    
    Args:
        linear_model: LinearizedModel instance from linearization module
    
    Returns:
        RootLocusDesigner instance
    """
    num, den, _ = linear_model.get_transfer_function()
    return RootLocusDesigner(num, den)
