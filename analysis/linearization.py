"""
analysis/linearization.py
=========================
Linearizzazione del sistema levitatore magnetico (SRS v1.1)

Calcolo deterministico del modello linearizzato intorno al punto di equilibrio.
Formule esplicite - nessuna derivazione simbolica.
"""

import numpy as np
from scipy import signal


class LinearizedModel:
    """
    Modello linearizzato del levitatore magnetico.
    
    Specifica matematica (SRS v1.1 §11):
    - Equilibrio: g = Km·i0²/(M·x1e²)
    - Linearizzazione: ẋ̃ = A·x̃ + B·ũ
    - A = [[0, 1], [a, 0]]  con a = 2·Km·i0²/(M·x1e³)
    - B = [[0], [b]]        con b = -2·Km·i0·Ka/(M·x1e²)
    - C = [Kt, 0]
    - D = 0
    
    RF8: Calcolo modello linearizzato
    RF9: Generazione FDT
    RF10: Analisi stabilità
    """
    
    def __init__(self, M, g, Ka, i0, Km, Kt, x1e):
        """
        Args:
            M: massa sfera [kg]
            g: accelerazione gravità [m/s²]
            Ka: transconduttanza amplificatore [A/V]
            i0: bias corrente [A]
            Km: costante magnetica [N·m²/A²]
            Kt: guadagno sensore [V/m]
            x1e: punto di equilibrio (posizione) [m]
        """
        self.M = M
        self.g = g
        self.Ka = Ka
        self.i0 = i0
        self.Km = Km
        self.Kt = Kt
        self.x1e = x1e
        
        # Verifica coerenza equilibrio (§11.1)
        self._verify_equilibrium()
        
        # Calcola modello linearizzato
        self._compute_linearization()
    
    def _verify_equilibrium(self):
        """
        Verifica coerenza punto di equilibrio.
        All'equilibrio deve valere: g = Km·i0²/(M·x1e²)
        """
        equilibrium_check = self.Km * self.i0**2 / (self.M * self.x1e**2)
        self.equilibrium_error = abs(equilibrium_check - self.g)
        self.equilibrium_valid = self.equilibrium_error < 0.01 * self.g  # 1% tolleranza
        
        if not self.equilibrium_valid:
            import warnings
            warnings.warn(
                f"Equilibrium not satisfied: "
                f"g = {self.g:.3f}, computed = {equilibrium_check:.3f}, "
                f"error = {self.equilibrium_error:.4f}"
            )
    
    def _compute_linearization(self):
        """
        RF8: Calcola coefficienti e matrici del modello linearizzato.
        
        Formule esplicite (§11.2):
        a = 2·Km·i0²/(M·x1e³)
        b = -2·Km·i0·Ka/(M·x1e²)
        """
        # Coefficienti linearizzazione
        self.a = (2 * self.Km * self.i0**2) / (self.M * self.x1e**3)
        self.b = -(2 * self.Km * self.i0 * self.Ka) / (self.M * self.x1e**2)
        
        # Matrici state-space
        self.A = np.array([
            [0.0, 1.0],
            [self.a, 0.0]
        ])
        
        self.B = np.array([
            [0.0],
            [self.b]
        ])
        
        self.C = np.array([
            [self.Kt, 0.0]
        ])
        
        self.D = np.array([[0.0]])
        
        # Sistema state-space scipy
        self.sys = signal.StateSpace(self.A, self.B, self.C, self.D)
    
    def get_transfer_function(self):
        """
        RF9: Genera funzione di trasferimento G(s).
        
        G(s) = Kt·b / (s² - a)
        
        Returns:
            tuple: (num, den, tf_scipy)
                num: coefficienti numeratore
                den: coefficienti denominatore
                tf_scipy: oggetto TransferFunction di scipy
        """
        # Converti state-space → transfer function
        tf = signal.ss2tf(self.A, self.B, self.C, self.D)
        
        num = tf[0][0]  # Numeratore
        den = tf[1]     # Denominatore
        
        # Crea oggetto TransferFunction
        tf_sys = signal.TransferFunction(num, den)
        
        return num, den, tf_sys
    
    def get_poles(self):
        """
        RF10: Calcola poli del sistema linearizzato.
        
        I poli sono gli autovalori di A:
        λ = ±√a
        
        Returns:
            ndarray: array dei poli
        """
        poles = np.linalg.eigvals(self.A)
        return poles
    
    def get_zeros(self):
        """
        Calcola zeri del sistema (se esistono).
        
        Returns:
            ndarray: array degli zeri
        """
        num, den, _ = self.get_transfer_function()
        zeros = np.roots(num)
        return zeros
    
    def is_stable(self):
        """
        RF10: Verifica stabilità del modello lineare.
        
        Il sistema è stabile se Re(λ) < 0 per tutti i poli.
        Nel nostro caso: sistema SEMPRE instabile (a > 0 → polo reale positivo)
        
        Returns:
            bool: False (sempre instabile per design)
        """
        poles = self.get_poles()
        return np.all(np.real(poles) < 0)
    
    def get_unstable_poles(self):
        """
        RF10: Identifica poli instabili (Re(λ) > 0).
        
        Returns:
            ndarray: array dei poli instabili
        """
        poles = self.get_poles()
        unstable = poles[np.real(poles) > 0]
        return unstable
    
    def summary(self):
        """
        Genera summary testuale del modello linearizzato.
        
        Returns:
            str: descrizione completa
        """
        poles = self.get_poles()
        num, den, _ = self.get_transfer_function()
        
        summary = []
        summary.append("=" * 60)
        summary.append("MODELLO LINEARIZZATO - Levitatore Magnetico")
        summary.append("=" * 60)
        summary.append("")
        summary.append(f"Punto di equilibrio: x1e = {self.x1e*1000:.2f} mm")
        summary.append(f"Verifica equilibrio: {'✓ OK' if self.equilibrium_valid else '✗ NON VALIDO'}")
        summary.append("")
        summary.append("Coefficienti linearizzazione:")
        summary.append(f"  a = {self.a:.6f}  (coefficiente instabilità)")
        summary.append(f"  b = {self.b:.6f}  (guadagno controllo)")
        summary.append("")
        summary.append("Matrice A (dinamica):")
        summary.append(f"  [[{self.A[0,0]:8.4f}, {self.A[0,1]:8.4f}]")
        summary.append(f"   [{self.A[1,0]:8.4f}, {self.A[1,1]:8.4f}]]")
        summary.append("")
        summary.append("Matrice B (ingresso):")
        summary.append(f"  [[{self.B[0,0]:8.4f}]")
        summary.append(f"   [{self.B[1,0]:8.4f}]]")
        summary.append("")
        summary.append("Matrice C (uscita):")
        summary.append(f"  [[{self.C[0,0]:8.4f}, {self.C[0,1]:8.4f}]]")
        summary.append("")
        summary.append("Funzione di trasferimento:")
        summary.append(f"  Num: {num}")
        summary.append(f"  Den: {den}")
        summary.append("")
        summary.append("Poli:")
        for i, p in enumerate(poles, 1):
            status = "INSTABILE" if np.real(p) > 0 else "stabile"
            if np.imag(p) == 0:
                summary.append(f"  λ{i} = {np.real(p):+.6f}  ({status})")
            else:
                summary.append(f"  λ{i} = {np.real(p):+.6f} {np.imag(p):+.6f}j  ({status})")
        summary.append("")
        summary.append(f"Stabilità: {'STABILE' if self.is_stable() else 'INSTABILE'}")
        summary.append("=" * 60)
        
        return "\n".join(summary)


# ============================================================================
# FUNZIONI UTILITY
# ============================================================================

def compute_i0_from_equilibrium(M, g, Km, x1e):
    """
    Calcola i0 necessario per equilibrio dato x1e.
    
    Dalla condizione di equilibrio: g = Km·i0²/(M·x1e²)
    Risolviamo per i0: i0 = √(M·g·x1e²/Km)
    
    Args:
        M: massa [kg]
        g: gravità [m/s²]
        Km: costante magnetica [N·m²/A²]
        x1e: posizione equilibrio [m]
    
    Returns:
        float: i0 richiesto [A]
    """
    i0_squared = (M * g * x1e**2) / Km
    i0 = np.sqrt(i0_squared)
    return i0


def compute_x1e_from_i0(M, g, Km, i0):
    """
    Calcola x1e di equilibrio dato i0.
    
    Dalla condizione: g = Km·i0²/(M·x1e²)
    Risolviamo per x1e: x1e = √(Km·i0²/(M·g))
    
    Args:
        M: massa [kg]
        g: gravità [m/s²]
        Km: costante magnetica [N·m²/A²]
        i0: bias corrente [A]
    
    Returns:
        float: x1e di equilibrio [m]
    """
    x1e_squared = (Km * i0**2) / (M * g)
    x1e = np.sqrt(x1e_squared)
    return x1e
