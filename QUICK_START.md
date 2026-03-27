# Guida Rapida - Parametri Sistema Reale

## 🔬 IMPORTANTE: Parametri da Sistema Sperimentale

Il simulatore è ora configurato con parametri **misurati da un sistema reale di laboratorio**!

## Parametri di Default (Sistema Reale)

### Configurazione: Sistema Sperimentale di Laboratorio

**Parametri Impianto:**
- M (massa): `0.02` kg (20g - sfera acciaio)
- g: `9.81` m/s²
- Ka (guadagno amplificatore): `0.406` A/V
- i0 (corrente bias): `0.8` A ⬅️ **CRITICO per equilibrio!**
- Km (costante magnetica): `0.000152` 
- Ko (attrito): `0.0`

**Sensori:**
- Kt (guadagno posizione): `708.27` V/m ⬅️ **Alto guadagno!**
- **z0 (punto di lavoro)**: `0.022` m (22 mm) ⬅️ **Equilibrio nominale**
- v0: `0.0` V
- Ktrc (guadagno corrente): `2.504` V/A

**Controllore (ZPK Continuo):**
- Tipo: `Continuous`
- Gain K: `-1` ⬅️ **Negativo = retroazione negativa esplicita**
- Zeros: `-29` rad/s (compensatore lead)
- Poles: `-150` rad/s (filtro passa-basso)
- Tc: `0.001` s

**Saturazione:**
- u_min: `-10` V
- u_max: `10` V

**Simulazione:**
- Time (s): `5.0`
- dt: `0.0001` s (10 kHz) ⬅️ **Alta frequenza per dinamica veloce**
- x1(0): `0.024` m (24 mm - vicino a z0)
- x2(0): `0.0` m/s
- **Reference: `0.022` m (= z0)** ⬅️ **Insegue punto di lavoro**

## 🚀 Avvio Rapido

1. **Avvia GUI**: `python main.py`
2. **Verifica parametri** (già preimpostati con valori reali!)
3. **Clicca "▶ RUN SIMULATION"**
4. **Osserva** il comportamento del sistema reale simulato

## 📊 Cosa Aspettarsi

Con i parametri reali:
- ✅ Sistema **dovrebbe stabilizzarsi** a z0 = 22 mm
- ✅ Transitorio rapido (settling time ~0.5-1s)
- ✅ Piccolo overshoot possibile
- ✅ Errore steady-state minimo (< 0.1 mm)

## 🎛 Esperimenti Suggeriti

### 1. Step Response
- Cambia Reference da `0.022` a `0.020` (20 mm)
- Osserva il tracking

### 2. Variazione Guadagno
- Prova K = -0.5, -1, -2
- Osserva velocità di risposta e stabilità

### 3. Spostamento Zero
- Prova Zeros = -20, -29, -40
- Osserva effetto sulla risposta

### 4. Analisi Frequenziale
- Vai a tab "Controller Analysis"
- Clicca "📊 Bode Diagram"
- Verifica margini di stabilità

## 🔧 Tuning (Se Necessario)

| Problema | Soluzione |
|----------|-----------|
| "System diverged" immediatamente | Aumenta i0 (bias current) a 1.5-2.5 A |
| Oscillazioni | Aggiungi poli veloci (-100, -200, -300) |
| Va a +infinito | Aumenta Km a 1e-3 o 2e-3 |
| Va verso l'elettromagnete (x1→0) | Riduci i0 o aumenta K |
| Errore stazionario alto | Aumenta K o aggiungi integrale |
| Satura sempre | Aumenta u_max o riduci K |

## Note Fisiche

La dinamica è:
```
d²z/dt² = g - (Km * Im²) / (M * z²)
```

Il termine `1/z²` rende il sistema **molto** instabile:
- Più il ball si avvicina (z↓), più aumenta la forza magnetica (∝ 1/z²)
- Effetto "collasso" molto rapido
- Serve controllo ad alto guadagno e alta frequenza

## Esperimenti Suggeriti

### Esperimento 1: Step Response
1. Parti da reference = 0.03 m
2. A t=1s cambia a 0.025 m
3. Osserva settling time e overshoot

### Esperimento 2: Effetto Saturazione
1. Riduci u_max a 5V
2. Osserva come cambia la risposta
3. Identifica regioni di saturazione

### Esperimento 3: Tuning del PD
1. Inizia con solo P (zeros=[])
2. Aggiungi D (zeros=[-10])
3. Confronta risposte

## Limitazioni Versione 1.0

- ⚠️ Non c'è ancora autotuning
- ⚠️ Nessuna gestione robusta del rumore
- ⚠️ Controller discreto non completamente implementato
- ⚠️ Linearizzazione manuale richiesta

## Prossimi Passi

Il codice è **modulare ed estendibile**. Versioni future potranno includere:
- Autotuning del controllore
- Linearizzazione automatica
- LQR e controllo ottimo
- Osservatori di stato
- Gestione disturbi e rumore

---

**Buona sperimentazione! 🚀**

Per domande o problemi, verifica sempre:
1. ✓ i0 è abbastanza alto (1-2.5 A)
2. ✓ Km è sufficiente (1e-3 o maggiore)
3. ✓ dt è piccolo (< 0.001)
4. ✓ K è alto (200-500)
5. ✓ Condizioni iniziali vicine a equilibrio
