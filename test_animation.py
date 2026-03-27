#!/usr/bin/env python3
"""
test_animation.py
=================
Test standalone dell'animatore 2D (SRS v1.0)
Criteri di accettazione: sfera segue esattamente z(t), tempo coerente, nessun ricalcolo
"""

import numpy as np
from animation import LevitatorAnimator

# Genera dati simulazione sintetica (simula stabilizzazione + oscillazione)
duration = 5.0
dt = 0.01
time = np.arange(0, duration, dt)

z0 = 0.022
amplitude = 0.005
freq = 0.5  # Hz

# z(t) = z0 + oscillazione smorzata
z = z0 + amplitude * np.exp(-time / 2.0) * np.sin(2 * np.pi * freq * time)

# Im(t) varia in base alla distanza da z0
Im = 0.8 + 0.4 * np.abs((z - z0) / amplitude)

print("Test Animazione 2D")
print("==================")
print(f"Durata: {duration} s")
print(f"Punti: {len(time)}")
print(f"z range: [{z.min()*1000:.1f}, {z.max()*1000:.1f}] mm")
print(f"Im range: [{Im.min():.3f}, {Im.max():.3f}] A")
print()
print("Creazione animator...")

# Crea animator
animator = LevitatorAnimator(time, z, Im, z0=z0)

print("✓ Animator creato")
print(f"Divergenza rilevata: {animator.diverged}")
print()
print("Setup scena...")

# Setup scena
animator.setup_scene(figsize=(10, 8))

print("✓ Scena configurata")
print()
print("Avvio animazione...")
print("  - Play/Pause: metodi animator.play() / animator.pause()")
print("  - Loop automatico: ATTIVO")
print("  - Target FPS: ~30")
print()
print("Chiudi la finestra matplotlib per terminare.")
print()

# Avvia animazione
animator.start_animation()
