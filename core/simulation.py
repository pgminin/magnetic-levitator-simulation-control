"""
Simulation Engine
Coordinates plant, controller, and integrator

Extension v1.1: Process disturbance and measurement noise support
"""
import numpy as np
from .utils import saturate, check_divergence
from .disturbances import DisturbanceManager


class SimulationData:
    """Container for simulation results"""
    
    def __init__(self):
        self.time = []
        self.reference = []  # r(t)
        self.position = []   # z(t) - actual position
        self.output = []     # y(t) - sensor output
        self.current = []    # Im(t)
        self.voltage = []    # Vtrc(t)
        self.control = []    # u(t)
        self.error = []      # e(t) = r - y
        
        # Extension v1.1: disturbance tracking
        self.disturbance_force = []  # F_dist(t)
        self.measurement_noise = []  # n(t)
        
    def append(self, t, r, z, y, Im, Vtrc, u, e, F_dist=0.0, noise=0.0):
        """Add data point (backward compatible with v1.0)"""
        self.time.append(t)
        self.reference.append(r)
        self.position.append(z)
        self.output.append(y)
        self.current.append(Im)
        self.voltage.append(Vtrc)
        self.control.append(u)
        self.error.append(e)
        self.disturbance_force.append(F_dist)
        self.measurement_noise.append(noise)
        
    def to_arrays(self):
        """Convert lists to numpy arrays"""
        self.time = np.array(self.time)
        self.reference = np.array(self.reference)
        self.position = np.array(self.position)
        self.output = np.array(self.output)
        self.current = np.array(self.current)
        self.voltage = np.array(self.voltage)
        self.control = np.array(self.control)
        self.error = np.array(self.error)
        self.disturbance_force = np.array(self.disturbance_force)
        self.measurement_noise = np.array(self.measurement_noise)


class SimulationEngine:
    """
    Main simulation engine
    Coordinates plant, controller, integrator, and sensors
    """
    
    def __init__(self, plant, controller, integrator, 
                 position_sensor, current_sensor,
                 u_min=-10.0, u_max=10.0,
                 disturbance_manager=None):
        """
        Args:
            plant: MagneticLevitationPlant instance
            controller: Controller instance
            integrator: RK4Integrator instance
            position_sensor: PositionSensor instance
            current_sensor: HallCurrentSensor instance
            u_min: Minimum control signal
            u_max: Maximum control signal
            disturbance_manager: DisturbanceManager instance (optional, v1.1)
        """
        self.plant = plant
        self.controller = controller
        self.integrator = integrator
        self.position_sensor = position_sensor
        self.current_sensor = current_sensor
        self.u_min = u_min
        self.u_max = u_max
        
        # Extension v1.1: optional disturbance manager
        if disturbance_manager is None:
            disturbance_manager = DisturbanceManager()  # No disturbances by default
        self.disturbance_manager = disturbance_manager
        
        self.data = SimulationData()
        self.diverged = False
        
    def run(self, t_sim, reference_func, x1_0=0.1, x2_0=0.0):
        """
        Run simulation
        
        Args:
            t_sim: Total simulation time (seconds)
            reference_func: Function r(t) that returns reference signal
            x1_0: Initial position
            x2_0: Initial velocity
            
        Returns:
            SimulationData object with results
        """
        # Initialize
        self.plant.set_state(x1_0, x2_0)
        self.controller.reset()
        self.data = SimulationData()
        self.diverged = False
        
        dt = self.integrator.dt
        num_steps = int(t_sim / dt)
        
        t = 0.0
        
        for step in range(num_steps):
            # Get current state
            state = self.plant.get_state()
            x1, x2 = state
            
            # Check for divergence or constraint violation
            if check_divergence(state) or x1 <= 0:
                self.diverged = True
                print(f"Simulation stopped at t={t:.3f}s - System diverged or violated constraints")
                break
            
            # Sensor measurements (TRUE value from plant)
            y_true = self.position_sensor.measure(x1)
            
            # Extension v1.1: Apply measurement noise
            noise = self.disturbance_manager.get_measurement_noise(t)
            y_measured = y_true + noise  # Controller sees noisy measurement
            
            # Reference signal
            r = reference_func(t)
            
            # Control error (based on noisy measurement)
            e = r - y_measured
            
            # Controller output
            u_raw = self.controller.compute(e, t)
            
            # Saturate control signal
            u = saturate(u_raw, self.u_min, self.u_max)
            
            # Compute current
            Im = self.plant.Ka * u + self.plant.i0
            Vtrc = self.current_sensor.measure(Im)
            
            # Store data (y_measured is what controller sees)
            self.data.append(t, r, x1, y_measured, Im, Vtrc, u, e, 
                           self.disturbance_manager.get_disturbance_force(t), noise)
            
            # Extension v1.1: Modified dynamics function with disturbance
            def dynamics_with_disturbance(state, u_control):
                """
                Wrapper for plant dynamics that adds process disturbance.
                Non-invasive: plant.dynamics unchanged.
                """
                # Get base acceleration from plant
                base_dynamics = self.plant.dynamics(state, u_control)
                
                # Add disturbance as acceleration term (F_dist / M)
                F_dist = self.disturbance_manager.get_disturbance_force(t)
                disturbed_dynamics = base_dynamics.copy()
                disturbed_dynamics[1] += F_dist / self.plant.M  # Add to acceleration
                
                return disturbed_dynamics
            
            # Integrate plant dynamics (with disturbance if present)
            new_state = self.integrator.step(dynamics_with_disturbance, state, u)
            self.plant.state = new_state
            
            # Update time
            t += dt
        
        # Convert to arrays
        self.data.to_arrays()
        
        return self.data
    
    def get_results(self):
        """Get simulation results"""
        return self.data
