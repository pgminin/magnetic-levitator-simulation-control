"""
Core simulation components
Extension v1.1: Disturbance and noise support
Extension v1.4: TF controller support for PID
"""
from .plant import MagneticLevitationPlant, PositionSensor, HallCurrentSensor
from .controller import (BaseController, ContinuousZPKController, ContinuousTFController,
                         DiscreteController, create_controller_from_control_tf, create_zpk_controller)
from .integrator import RK4Integrator
from .simulation import SimulationEngine, SimulationData
from .utils import saturate, validate_plant_parameters, validate_initial_conditions
from .disturbances import ProcessDisturbance, MeasurementNoise, DisturbanceManager

__all__ = [
    'MagneticLevitationPlant',
    'PositionSensor', 
    'HallCurrentSensor',
    'BaseController',
    'ContinuousZPKController',
    'ContinuousTFController',  # New v1.4
    'DiscreteController',
    'create_controller_from_control_tf',  # New v1.4
    'create_zpk_controller',  # New v1.4
    'RK4Integrator',
    'SimulationEngine',
    'SimulationData',
    'saturate',
    'validate_plant_parameters',
    'validate_initial_conditions',
    # Extension v1.1
    'ProcessDisturbance',
    'MeasurementNoise',
    'DisturbanceManager',
]
