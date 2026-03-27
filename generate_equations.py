#!/usr/bin/env python3
"""
generate_equations.py
Genera immagini PNG delle equazioni con LaTeX vero (no mathtext)
"""

import matplotlib.pyplot as plt
import matplotlib as mpl

# Usa LaTeX vero (richiede LaTeX installato)
# Se non disponibile, usa mathtext safe
try:
    mpl.rcParams['text.usetex'] = False  # Usiamo mathtext safe
except:
    pass

def create_equation_image(latex_code, filename, figsize=(6, 1), fontsize=20):
    """
    Crea immagine PNG di un'equazione
    
    Args:
        latex_code: stringa LaTeX (senza $ $)
        filename: nome file output (senza path)
        figsize: dimensioni figura
        fontsize: dimensione font
    """
    fig, ax = plt.subplots(figsize=figsize, facecolor='none')
    ax.axis('off')
    
    # Centra il testo
    ax.text(0.5, 0.5, f'${latex_code}$',
           ha='center', va='center',
           fontsize=fontsize,
           color='#e8e8e8')  # Colore chiaro per sfondo scuro
    
    # Salva con sfondo trasparente
    output_path = f'docs/equations/{filename}'
    plt.savefig(output_path, 
               bbox_inches='tight',
               transparent=True,
               dpi=150,
               pad_inches=0.1)
    plt.close()
    print(f'✓ {filename}')


# ============================================================================
# EQUAZIONI DEL SISTEMA (LaTeX safe - no \begin, no \dfrac)
# ============================================================================

equations = {
    # Dinamica principale
    'plant_dynamics.png': (
        r'M \ddot{z} = Mg - \frac{K_m I_m^2}{z^2}',
        (8, 1.2)
    ),
    
    # Amplificatore transconduttanza
    'amplifier.png': (
        r'I_m = K_a u + i_0',
        (4, 1)
    ),
    
    # Sensore posizione
    'sensor.png': (
        r'y = K_t (z - z_0)',
        (4, 1)
    ),
    
    # Controllore lead
    'controller.png': (
        r'C(s) = K \frac{s + z_1}{s + p_1}',
        (5, 1.2)
    ),
    
    # Forza magnetica
    'magnetic_force.png': (
        r'F_{mag} = \frac{K_m I_m^2}{z^2}',
        (4, 1.2)
    ),
    
    # State space (semplificato - no cases)
    'state_space_1.png': (
        r'\dot{x}_1 = x_2',
        (3, 1)
    ),
    
    'state_space_2.png': (
        r'\dot{x}_2 = g - \frac{K_m I_m^2}{M x_1^2}',
        (6, 1.2)
    ),
    
    # Equilibrio
    'equilibrium.png': (
        r'z_0: \quad Mg = \frac{K_m i_0^2}{z_0^2}',
        (6, 1.2)
    ),
    
    # Linearizzazione (semplificata - no \bigg)
    'linearization.png': (
        r'\frac{\partial F}{\partial z} = -\frac{2K_m i_0^2}{z_0^3} < 0',
        (7, 1.2)
    ),
    
    # ===== LINEARIZZAZIONE (mathtext ultra-safe - no array, no bmatrix) =====
    
    # Variabili perturbate
    'perturbed_vars.png': (
        r'\tilde{x}_1 = x_1 - x_{1e}, \quad \tilde{x}_2 = x_2, \quad \tilde{u} = u',
        (10, 1.2)
    ),
    
    # State-space linearizzato
    'lin_state_space.png': (
        r'\dot{\tilde{x}} = A\tilde{x} + B\tilde{u}, \quad y = C\tilde{x}',
        (9, 1.2)
    ),
    
    # Coefficiente a
    'lin_coeff_a.png': (
        r'a = \frac{2K_m i_0^2}{M x_{1e}^3}',
        (5, 1.5)
    ),
    
    # Coefficiente b
    'lin_coeff_b.png': (
        r'b = -\frac{2K_m i_0 K_a}{M x_{1e}^2}',
        (6, 1.5)
    ),
    
    # Transfer function linearizzata
    'lin_transfer_func.png': (
        r'G(s) = \frac{K_t b}{s^2 - a}',
        (5, 1.5)
    ),
    
    # Poli linearizzati
    'lin_poles.png': (
        r'\lambda_{1,2} = \pm\sqrt{a}',
        (4, 1.2)
    ),
}

print('Generazione immagini equazioni...')
print('=' * 50)

for filename, (latex, size) in equations.items():
    create_equation_image(latex, filename, figsize=size, fontsize=18)

print('=' * 50)
print(f'✓ {len(equations)} equazioni generate in docs/equations/')
print()
print('NOTA: Se vedi warning matplotlib, è normale.')
print('      Le immagini sono state create correttamente.')
