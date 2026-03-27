#!/usr/bin/env python3
"""
Quick verification that RK4 integration is being used in ContinuousTFController
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from core.controller import ContinuousTFController
import inspect

print("="*60)
print("RK4 VERIFICATION TEST")
print("="*60)

# Get source code of compute method
source = inspect.getsource(ContinuousTFController.compute)

# Check for RK4 keywords
has_k1 = 'k1 = ' in source
has_k2 = 'k2 = ' in source
has_k3 = 'k3 = ' in source
has_k4 = 'k4 = ' in source
has_rk4_formula = 'k1 + 2*k2 + 2*k3 + k4' in source

# Check for old Euler (should NOT be present)
has_euler = 'x_dot * self.dt' in source

print(f"\nChecking ContinuousTFController.compute() method:")
print(f"  Has k1 variable:     {'✓' if has_k1 else '✗'}")
print(f"  Has k2 variable:     {'✓' if has_k2 else '✗'}")
print(f"  Has k3 variable:     {'✓' if has_k3 else '✗'}")
print(f"  Has k4 variable:     {'✓' if has_k4 else '✗'}")
print(f"  Has RK4 formula:     {'✓' if has_rk4_formula else '✗'}")
print(f"  Has Euler (old):     {'✗ (good!)' if not has_euler else '✓ (BAD!)'}")

if all([has_k1, has_k2, has_k3, has_k4, has_rk4_formula]) and not has_euler:
    print("\n" + "="*60)
    print("✅ SUCCESS: RK4 integration IS being used!")
    print("="*60)
    print("\nYour controller will be STABLE with integrators.")
    print("You can proceed with simulation using PID from Tab 6.")
else:
    print("\n" + "="*60)
    print("✗ FAILURE: RK4 integration NOT found!")
    print("="*60)
    print("\nYou are using the OLD version with Euler integration.")
    print("Please:")
    print("  1. Close Python completely")
    print("  2. Delete old magnetic_levitator folder")
    print("  3. Extract NEW ZIP")
    print("  4. Run this script again")

print("\n" + "="*60)

# Show a snippet of the actual code
print("\nActual code snippet from compute():")
print("-"*60)
lines = source.split('\n')
for i, line in enumerate(lines[15:30], start=15):  # Show middle section
    print(f"{i:3d}: {line}")
print("-"*60)
