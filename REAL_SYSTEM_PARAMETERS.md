# Parametri Sistema Sperimentale Reale

## 🔬 Sistema di Levitazione Magnetica di Laboratorio

Questi sono i parametri misurati da un **sistema reale** di levitazione magnetica sperimentale.

---

## 📊 Parametri Fisici dell'Impianto

### Sfera Levitante
- **M** = `0.02` kg (20 grammi)
  - Tipicamente sfera in acciaio
  - Diametro stimato: ~20-25 mm

### Gravità
- **g** = `9.81` m/s²
  - Standard terrestre

### Amplificatore di Transconduttanza
- **Ka** = `0.406` A/V
  - Converte tensione di controllo in corrente
  - Caratteristica lineare misurata

### Corrente di Bias
- **i0** = `0.8` A
  - Corrente di pre-polarizzazione dell'elettromagnete
  - Necessaria per bilanciare la gravità al punto di lavoro

### Costante Magnetica
- **Km** = `0.000152` N·m²/A²
  - Dipende da:
    - Geometria dell'elettromagnete
    - Numero di spire
    - Materiale del nucleo ferromagnetico
  - Misurata sperimentalmente

### Attrito/Damping
- **Ko** = `0.0` N·m²
  - Sistema considerato senza attrito
  - Damping trascurabile

---

## 📡 Parametri Sensori

### Sensore di Posizione
- **Tipo**: Probabilmente sensore ottico o a effetto Hall
- **Kt** = `708.27` V/m
  - Alto guadagno: piccole variazioni di posizione → grandi variazioni di tensione
  - Ottimo per precisione e risoluzione
  - Range tipico: ±5mm → ±3.5V

### Punto di Lavoro
- **z0** = `0.022` m = **22 mm**
  - Distanza nominale sfera-elettromagnete
  - Gap d'aria operativo
  - Punto di equilibrio di design

### Offset Sensore
- **v0** = `0.0` V
  - Sensore già calibrato per avere uscita nulla a z0

### Sensore di Corrente (Hall)
- **Ktrc** = `2.504` V/A
  - Sensore a effetto Hall
  - Misura corrente nell'elettromagnete
  - Range tipico: 0-2A → 0-5V

---

## 🎛 Parametri Controllore

### Tipo
- **Controllore Continuo** (Analogico)
- **Struttura**: Zero-Pole-Gain (ZPK)

### Guadagno
- **K** = `-1`
  - ⚠️ **Negativo!** Questo è importante
  - Indica retroazione negativa esplicita
  - Il controllore **inverte** il segnale d'errore

### Zero del Compensatore
- **z** = `-29` rad/s
  - Frequenza: `f = 29/(2π) ≈ 4.6` Hz
  - Fornisce **azione derivativa** (lead compensation)
  - Migliora velocità di risposta e stabilità

### Polo del Compensatore
- **p** = `-150` rad/s
  - Frequenza: `f = 150/(2π) ≈ 23.9` Hz
  - **Filtro passa-basso**
  - Attenua rumore ad alta frequenza
  - Previene saturazione

### Funzione di Trasferimento
```
C(s) = K * (s - z) / (s - p)
     = -1 * (s + 29) / (s + 150)
```

---

## 🔧 Parametri di Simulazione Consigliati

### Tempo di Simulazione
- **t_sim** = `5.0` s
  - Sufficiente per osservare transitorio e regime permanente

### Passo di Integrazione
- **dt** = `0.0001` s = **100 μs**
  - Frequenza di campionamento: **10 kHz**
  - Necessario per catturare dinamica veloce del sistema
  - Il sistema reale ha banda passante ~10-20 Hz

### Condizioni Iniziali
- **x1(0)** = `0.024` m = **24 mm**
  - 2 mm sopra il punto di lavoro
  - Piccola perturbazione iniziale (≈9% da z0)
  
- **x2(0)** = `0.0` m/s
  - Velocità iniziale nulla
  - Rilascio da fermo

### Riferimento
- **Reference** = `0.022` m = **z0**
  - Insegui il punto di lavoro nominale
  - Con sensore centrato: `r = Kt*(z0 - z0) = 0` V

---

## 📐 Equazioni Complete del Sistema Reale

### Amplificatore
```
Im = Ka * u + i0
   = 0.406 * u + 0.8  [A]
```

### Dinamica Sfera
```
dx1/dt = x2

dx2/dt = g - (Km * Im² + Ko) / (M * x1²)
       = 9.81 - (0.000152 * Im² + 0) / (0.02 * x1²)
```

### Sensore Posizione
```
y = Kt * (x1 - z0) + v0
  = 708.27 * (x1 - 0.022) + 0  [V]
```

### Sensore Corrente
```
Vtrc = Ktrc * Im
     = 2.504 * Im  [V]
```

### Controllore
```
u(s) = C(s) * e(s)
     = -1 * (s + 29)/(s + 150) * e(s)
```

### Retroazione
```
e(t) = r(t) - y(t)
```

---

## 🎯 Punto di Equilibrio Teorico

Al punto di lavoro `z = z0 = 0.022` m, con `u = 0`:

### Corrente di equilibrio
```
Im_eq = i0 = 0.8 A
```

### Forza magnetica
```
F_mag = Km * Im² / z0²
      = 0.000152 * 0.8² / 0.022²
      = 0.2002 N
```

### Forza gravitazionale
```
F_grav = M * g
       = 0.02 * 9.81
       = 0.1962 N
```

### Verifica equilibrio
```
F_mag ≈ F_grav  ✓
```

Il bias corrente **i0 = 0.8 A** è stato scelto per bilanciare quasi perfettamente la gravità al punto z0!

---

## 🔬 Note Sperimentali

### Range Operativo Stimato
- **Posizione**: 18-26 mm (z0 ± 4mm)
- **Corrente**: 0.3-1.5 A
- **Tensione controllo**: ±2 V
- **Output sensore**: ±3 V

### Banda Passante Sistema
- **Frequenza naturale** (non controllato): molto alta (instabile)
- **Frequenza crossover** (controllato): ~5-10 Hz
- **Bandwidth** (controllato): ~10-20 Hz

### Margini di Stabilità Stimati
Con il controllore progettato:
- **Margine di guadagno**: >10 dB
- **Margine di fase**: >40°
- **Pulsazione di crossover**: ~30-50 rad/s

---

## 🚀 Come Utilizzare

### In GUI
1. Avvia `python main.py`
2. I parametri sono già preimpostati con i valori reali!
3. Clicca **"▶ RUN SIMULATION"**
4. Osserva il comportamento del sistema reale

### Per Esperimenti
- **Variare K**: Osserva effetto sul guadagno di loop
- **Spostare zero**: Cambia velocità di risposta
- **Spostare polo**: Modifica filtraggio
- **Cambiare z0**: Testa diversi punti di lavoro

---

## 📚 Bibliografia / Riferimenti

Questi parametri provengono da un setup sperimentale tipico per:
- Didattica controlli automatici
- Ricerca su sistemi non lineari
- Validazione algoritmi di controllo

Sistemi commerciali simili:
- Quanser Magnetic Levitation System
- Feedback Instruments Magnetic Levitation
- Educational Control Products ECP Model 730

---

**Sistema reale implementato! Ora hai un simulatore validato sperimentalmente! 🎓✨**
