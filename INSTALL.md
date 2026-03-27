# Istruzioni di Installazione e Uso

## Installazione

### 1. Requisiti di Sistema
- Python 3.7 o superiore
- pip (gestore pacchetti Python)
- Sistema operativo: Windows, macOS, o Linux

### 2. Installazione Dipendenze

Apri un terminale nella cartella `magnetic_levitator` ed esegui:

```bash
pip install numpy scipy matplotlib
```

Oppure usa il file requirements (se presente):

```bash
pip install -r requirements.txt
```

### 3. Verifica Installazione

Testa che tutto funzioni:

```bash
python -c "import numpy, scipy, matplotlib; print('OK!')"
```

## Uso del Simulatore

### Modalità 1: Interfaccia Grafica (Consigliata)

```bash
python main.py
```

Oppure:

```bash
python gui/app.py
```

Si aprirà l'interfaccia grafica con:
- **Tab "Simulation"**: Configurazione e esecuzione simulazioni
- **Tab "Controller Analysis"**: Strumenti di analisi (Bode, poli/zeri, margini)

### Modalità 2: Script Python

Per test rapidi senza GUI:

```bash
python realistic_example.py
```

Questo esegue esempi pre-configurati e salva i grafici come PNG.

### Modalità 3: Uso Programmatico

Crea il tuo script:

```python
from core import (MagneticLevitationPlant, PositionSensor, 
                  HallCurrentSensor, ContinuousZPKController, 
                  RK4Integrator, SimulationEngine)

# Setup (vedi QUICK_START.md per parametri funzionanti)
plant = MagneticLevitationPlant(M=0.01, g=9.81, Ka=2.0, 
                                i0=1.5, Km=1e-3, Ko=0.0)

controller = ContinuousZPKController(zeros=[-20], 
                                     poles=[-100, -200], 
                                     gain=200, dt=0.0005)

integrator = RK4Integrator(dt=0.0005)
pos_sensor = PositionSensor(Kt=1.0, v0=0.0)
curr_sensor = HallCurrentSensor(Ktrc=1.0)

engine = SimulationEngine(plant, controller, integrator,
                         pos_sensor, curr_sensor, -10, 10)

# Esegui
reference = lambda t: 0.03  # 3 cm
data = engine.run(t_sim=2.0, reference_func=reference, 
                  x1_0=0.04, x2_0=0.0)

# Risultati
print(f"Posizione finale: {data.position[-1]*100:.2f} cm")
```

## Workflow Tipico

### 1. Prima Simulazione (GUI)

1. Apri `python main.py`
2. Vai al tab "Simulation"
3. Usa i parametri da `QUICK_START.md` (Configurazione 1)
4. Clicca "Run Simulation"
5. Osserva i grafici

### 2. Analisi Controllore

1. Vai al tab "Controller Analysis"
2. Clicca "Show Bode Diagram" per vedere risposta in frequenza
3. Clicca "Show Poles/Zeros" per visualizzare mappa poli/zeri
4. Clicca "Compute Margins" per margini di stabilità

### 3. Tuning Iterativo

1. Modifica parametri controller (K, poli, zeri)
2. Run simulation
3. Osserva performance
4. Ripeti fino a risultato soddisfacente

## Struttura File Generati

Quando esegui gli script, vengono creati file:

```
/home/claude/
├── realistic_levitator.png   # Da realistic_example.py
├── step_response.png          # Da realistic_example.py
├── working_example.png        # Da find_stable.py
└── example1/2/3.png          # Da examples.py
```

## Risoluzione Problemi

### "ModuleNotFoundError: No module named..."
```bash
pip install numpy scipy matplotlib
```

### GUI non si apre
Verifica che tkinter sia installato:
```bash
python -m tkinter
```

Se manca, su Ubuntu/Debian:
```bash
sudo apt-get install python3-tk
```

### "System diverged" sempre
Leggi `QUICK_START.md` e usa parametri suggeriti.
Il sistema è MOLTO instabile - è normale che molte configurazioni divergano.

### Grafici non si vedono
Se usi modalità script e grafici non appaiono:
```python
import matplotlib.pyplot as plt
plt.show()  # Aggiungi alla fine
```

### Simulazione troppo lenta
Riduci `t_sim` o aumenta `dt` (ma attenzione alla stabilità numerica).

## Struttura Progetto

```
magnetic_levitator/
├── core/                    # Motore di simulazione
│   ├── plant.py            # Modello fisico
│   ├── controller.py       # Controllori
│   ├── integrator.py       # Integrazione numerica
│   ├── simulation.py       # Engine
│   └── utils.py            # Utilità
├── analysis/                # Strumenti analisi
│   └── controller_analysis.py
├── gui/                     # Interfaccia grafica
│   ├── app.py              # GUI principale
│   └── plotting.py         # Grafici
├── main.py                  # Entry point GUI
├── realistic_example.py     # Esempi funzionanti
├── find_stable.py          # Tool ricerca parametri
├── examples.py             # Vari esempi
├── test_simulation.py      # Test base
├── README.md               # Documentazione
├── QUICK_START.md          # Parametri funzionanti
└── INSTALL.md              # Questo file
```

## Sviluppo Futuro

Per estendere il simulatore:

1. **Nuovi controllori**: Aggiungi classi in `core/controller.py`
2. **Analisi custom**: Estendi `analysis/controller_analysis.py`
3. **Plot personalizzati**: Modifica `gui/plotting.py`
4. **Nuovi modelli**: Estendi `core/plant.py`

## Supporto

Per problemi:
1. Verifica di aver letto `QUICK_START.md`
2. Controlla che dipendenze siano installate
3. Prova gli esempi pre-configurati
4. Verifica versione Python (>= 3.7)

## Licenza

Software fornito "as-is" per scopi educativi.

---

**Buon lavoro! 🎓**
