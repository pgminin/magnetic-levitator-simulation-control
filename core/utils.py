"""
Utility Functions
"""
import numpy as np


def saturate(value, min_val, max_val):
    """
    Apply saturation limits to a value
    
    Args:
        value: Input value
        min_val: Minimum allowed value
        max_val: Maximum allowed value
        
    Returns:
        Saturated value
    """
    return np.clip(value, min_val, max_val)


def validate_plant_parameters(params):
    """
    Validate plant parameters
    
    Args:
        params: Dictionary of plant parameters
        
    Returns:
        True if valid, False otherwise
    """
    required = ['M', 'g', 'Ka', 'i0', 'Km', 'Ko']
    
    for key in required:
        if key not in params:
            return False
        if not isinstance(params[key], (int, float)):
            return False
    
    # Physical constraints
    if params['M'] <= 0:
        return False
    if params['g'] <= 0:
        return False
        
    return True


def validate_initial_conditions(x1, x2):
    """
    Validate initial conditions
    
    Args:
        x1: Initial position
        x2: Initial velocity
        
    Returns:
        True if valid, False otherwise
    """
    if x1 <= 0:
        return False
    if not np.isfinite(x1) or not np.isfinite(x2):
        return False
    return True


def check_divergence(state, threshold=100.0):
    """
    Check if system state has diverged
    
    Args:
        state: Current state vector
        threshold: Maximum allowed magnitude
        
    Returns:
        True if diverged, False otherwise
    """
    return np.any(np.abs(state) > threshold) or np.any(~np.isfinite(state))
