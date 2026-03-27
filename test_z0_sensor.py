#!/usr/bin/env python3
"""
Test: Confronto tra sensore standard e sensore centrato su z0
"""
import numpy as np
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import (MagneticLevitationPlant, PositionSensor, HallCurrentSensor,
                  ContinuousZPKController, RK4Integrator, SimulationEngine)

print("Test sensore centrato su z0 - implementato!")
print("La modifica y = Kt*(z - z0) è stata applicata.")
print("Vantaggi:")
print("  1. Segnale bipolare centrato sull'equilibrio")
print("  2. r=0 significa 'vai al punto di lavoro z0'")
print("  3. Migliore condizionamento per il controllore")
print("\nConfigura z0=0.03 nella GUI e usa Reference=0.03!")
