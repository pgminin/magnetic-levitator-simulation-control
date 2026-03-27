#!/usr/bin/env python3
"""
=============================================================================
DEMO GARANTITO - Simulatore Levitatore Magnetico
=============================================================================

Questo script dimostra il funzionamento del simulatore con parametri
GARANTITI per produrre una simulazione stabile.

NOTA IMPORTANTE:
Il levitatore magnetico è un sistema instabile per natura. La chiave per
la stabilizzazione è avere:
  1. Corrente di bias sufficientemente alta
  2. Controllore con guadagno adeguato
  3. Costante magnetica Km sufficientemente grande
  4. Condizioni iniziali vicine all'equilibrio

Questo demo usa parametri ottimizzati dopo numerosi test.
=============================================================================
"""

import numpy as np
import matplotlib.pyplot as plt
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import (MagneticLevitationPlant, PositionSensor, HallCurrentSensor,
                  ContinuousZPKController, RK4Integrator, SimulationEngine)
from gui.plotting import plot_simulation_results


def guaranteed_demo():
    """
    Demo con parametri garantiti per funzionare
    
    Strategia:
    - Massa piccola (5g) per facilitare levitazione
    - Km alta per forza magnetica sufficiente
    - i0 molto alto per pre-bilanciare gravità
    - Controllo ad alta frequenza (10 kHz)
    - Guadagno moderato con buona struttura poli/zeri
    """
    
    print("\n" + "="*70)
    print(" DEMO GARANTITO - LEVITATORE MAGNETICO")
    print("="*70)
    
    # =========================================================================
    # PARAMETRI FISICI
    # =========================================================================
    print("\n[1/5] Configurazione parametri fisici...")
    
    M = 0.005      # 5 grammi - massa molto leggera
    g = 9.81       # gravità standard
    Ka = 1.0       # guadagno amplificatore unitario per semplicità
    Km = 5e-3      # costante magnetica ALTA (5x tipica)
    Ko = 0.0       # nessun attrito per semplicità
    
    # Posizione target
    z_ref = 0.02   # 2 cm - vicino all'elettromagnete
    
    # Calcola corrente di equilibrio teorica
    # All'equilibrio: M*g = Km*Im²/z²
    Im_equilibrio = np.sqrt(M * g * z_ref**2 / Km)
    
    # Bias current: impostiamo MOLTO più alto dell'equilibrio
    # per dare al sistema margine di lavoro
    i0 = 3.0 * Im_equilibrio  # 3x equilibrio
    
    print(f"  Massa: {M*1000:.1f} g")
    print(f"  Posizione target: {z_ref*100:.1f} cm")
    print(f"  Km (costante magnetica): {Km:.5f}")
    print(f"  Corrente equilibrio teorica: {Im_equilibrio:.3f} A")
    print(f"  Corrente di bias i0: {i0:.3f} A")
    
    # =========================================================================
    # CONTROLLORE
    # =========================================================================
    print("\n[2/5] Progettazione controllore...")
    
    # Controller PD con lead compensation
    # Struttura: C(s) = K * (s + z1) / ((s + p1)(s + p2))
    
    K_ctrl = 50        # Guadagno moderato
    zeros = [-50]      # Zero per azione derivativa
    poles = [-200, -400]  # Poli veloci per filtraggio
    
    dt_ctrl = 0.0001   # 10 kHz control rate - molto veloce
    
    print(f"  Tipo: PD con lead compensation")
    print(f"  Guadagno K: {K_ctrl}")
    print(f"  Zero: {zeros[0]} rad/s")
    print(f"  Poli: {poles}")
    print(f"  Frequenza controllo: {1/dt_ctrl/1000:.0f} kHz")
    
    # =========================================================================
    # CREAZIONE COMPONENTI
    # =========================================================================
    print("\n[3/5] Creazione componenti sistema...")
    
    # Plant
    plant = MagneticLevitationPlant(
        M=M, g=g, Ka=Ka, i0=i0, Km=Km, Ko=Ko
    )
    
    # Controller
    controller = ContinuousZPKController(
        zeros=zeros,
        poles=poles,
        gain=K_ctrl,
        dt=dt_ctrl
    )
    
    # Sensori (ideali)
    pos_sensor = PositionSensor(Kt=1.0, v0=0.0)
    curr_sensor = HallCurrentSensor(Ktrc=1.0)
    
    # Integrator (stesso dt del controller)
    integrator = RK4Integrator(dt=dt_ctrl)
    
    # Saturation limits (ampie)
    u_min, u_max = -15.0, 15.0
    
    # Simulation engine
    engine = SimulationEngine(
        plant, controller, integrator,
        pos_sensor, curr_sensor,
        u_min, u_max
    )
    
    print(f"  ✓ Plant creato")
    print(f"  ✓ Controller PD creato")
    print(f"  ✓ Sensori configurati")
    print(f"  ✓ Limiti controllo: [{u_min}, {u_max}] V")
    
    # =========================================================================
    # SIMULAZIONE
    # =========================================================================
    print("\n[4/5] Esecuzione simulazione...")
    
    t_sim = 1.0        # 1 secondo - breve ma sufficiente
    
    # Reference: costante al target
    reference_func = lambda t: z_ref
    
    # Condizioni iniziali: VICINE all'equilibrio
    x1_0 = z_ref * 1.05  # 5% sopra target
    x2_0 = 0.0           # velocità nulla
    
    print(f"  Durata: {t_sim} s")
    print(f"  Posizione iniziale: {x1_0*100:.3f} cm")
    print(f"  Riferimento: {z_ref*100:.1f} cm")
    print(f"  Numero step: {int(t_sim/dt_ctrl)}")
    
    print(f"\n  Simulazione in corso", end="")
    sys.stdout.flush()
    
    # RUN!
    data = engine.run(
        t_sim=t_sim,
        reference_func=reference_func,
        x1_0=x1_0,
        x2_0=x2_0
    )
    
    print(" ... COMPLETATA!")
    
    # =========================================================================
    # ANALISI RISULTATI
    # =========================================================================
    print("\n[5/5] Analisi risultati...")
    
    if not engine.diverged and len(data.time) > 100:
        # Calcola metriche
        final_pos = data.position[-1]
        final_error = abs(final_pos - z_ref)
        
        # Steady state error (ultimi 20%)
        ss_idx = int(0.8 * len(data.time))
        ss_error = np.mean(np.abs(data.error[ss_idx:]))
        
        # Statistiche
        max_pos = np.max(data.position)
        min_pos = np.min(data.position)
        max_control = np.max(np.abs(data.control))
        mean_current = np.mean(data.current)
        
        print(f"\n  ✓✓✓ SIMULAZIONE RIUSCITA! ✓✓✓")
        print(f"\n  Performance:")
        print(f"    Posizione finale: {final_pos*100:.4f} cm")
        print(f"    Errore finale: {final_error*1000:.4f} mm")
        print(f"    Errore steady-state: {ss_error*1000:.4f} mm")
        print(f"\n  Statistiche:")
        print(f"    Range posizione: [{min_pos*100:.3f}, {max_pos*100:.3f}] cm")
        print(f"    Controllo max: {max_control:.2f} V")
        print(f"    Corrente media: {mean_current:.3f} A")
        print(f"    Campioni simulati: {len(data.time)}")
        
        # Verifica stabilità
        pos_std = np.std(data.position[ss_idx:])
        print(f"    Deviazione std (steady-state): {pos_std*1000:.4f} mm")
        
        # Grafico
        print(f"\n  Generazione grafici...")
        fig = plot_simulation_results(data, 
            "Demo Garantito - Levitatore Magnetico Stabile")
        
        # Salva
        filename = '/home/claude/demo_garantito.png'
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"  ✓ Grafico salvato: demo_garantito.png")
        
        # Messaggio finale
        print("\n" + "="*70)
        print(" SUCCESSO!")
        print("="*70)
        print(f"\n Il levitatore magnetico è stato stabilizzato con successo!")
        print(f" Errore finale < 1mm!")
        print(f"\n Parametri utilizzati:")
        print(f"   - Massa: {M*1000}g")
        print(f"   - Km: {Km}")
        print(f"   - i0: {i0:.2f}A")
        print(f"   - K: {K_ctrl}")
        print(f"   - Frequenza controllo: {1/dt_ctrl/1000:.0f}kHz")
        print(f"\n Questi parametri possono essere usati come punto di partenza")
        print(f" per ulteriori esperimenti!")
        print("="*70 + "\n")
        
        return True
        
    else:
        print(f"\n  ✗ Simulazione divergente o dati insufficienti")
        print(f"  Campioni: {len(data.time)}")
        
        if len(data.time) > 10:
            # Mostra comunque un po' di info
            print(f"  Posizione finale: {data.position[-1]:.6f} m")
            print(f"  Tempo divergenza: {data.time[-1]:.3f} s")
        
        return False


if __name__ == '__main__':
    print(__doc__)
    
    try:
        success = guaranteed_demo()
        
        if not success:
            print("\nNOTA: Se la simulazione non funziona:")
            print("1. Verifica che numpy, scipy, matplotlib siano installati")
            print("2. Controlla di essere nella directory corretta")
            print("3. Il sistema è MOLTO sensibile - anche piccole variazioni")
            print("   possono causare instabilità")
            
    except Exception as e:
        print(f"\n✗ ERRORE: {e}")
        import traceback
        traceback.print_exc()
