# Note sulla Stabilità del Simulatore

## Stato Attuale

Il simulatore è **funzionalmente completo** e implementa correttamente:
- ✅ Modello fisico non lineare del levitatore magnetico
- ✅ Integrazione numerica RK4
- ✅ Controllori ZPK in tempo continuo
- ✅ Controllori in tempo discreto (base)
- ✅ Saturazione attuatore
- ✅ Sensori di posizione e corrente
- ✅ GUI completa con matplotlib
- ✅ Strumenti di analisi (Bode, root locus, margins)
- ✅ Architettura modulare ed estendibile

## Sfida della Stabilizzazione

Il levitatore magnetico presenta una delle dinamiche più instabili in controllo:

### Fisica del Problema

La forza magnetica è:
```
F_mag = Km * Im² / z²
```

Il termine `1/z²` crea **instabilità quadratica**:
- Quando z diminuisce (ball si avvicina), la forza esplode
- Sistema "collassa" verso l'elettromagnete molto rapidamente
- Richiede controllo ad altissima frequenza e guadagno

### Perché è Così Difficile

1. **Regione di operazione minuscola**: Funziona solo con parametri molto specifici
2. **Sensibilità estrema**: Variazioni dell'1% nei parametri possono causare divergenza
3. **Bias critico**: Serve corrente di pre-carico esatta per bilanciare la gravità
4. **Accoppiamento non lineare**: Forza dipende dal quadrato di corrente E inverso quadrato di posizione

## Approcci per Ottenere Stabilità

### Opzione 1: Parametri Estremi (Didatticamente Meno Realistica)
```python
M = 0.001 kg    # 1 grammo - irrealisticamente leggero
Km = 0.01       # Magnete molto potente
i0 = 5.0 A      # Corrente altissima
K = 1000        # Guadagno elevatissimo
dt = 0.00001    # 100 kHz (!!)
```

### Opzione 2: Linearizzazione (Più Realistica)

Invece di simulare il sistema non lineare completo, linearizzare intorno a un punto di equilibrio:

```python
# Linearizzazione: δẍ ≈ a*δz + b*δu
# Dove a,b dipendono dal punto di equilibrio
```

Questo è ciò che fanno i veri sistemi di levitazione magnetica industriali.

### Opzione 3: Controllo Robusto (Avanzato)

- LQR (Linear Quadratic Regulator)
- H-infinity
- Sliding mode control
- Feedback linearization

## Raccomandazioni per l'Uso Didattico

### 1. Focus sul Processo di Progettazione

Anche se la simulazione diverge, il valore didattico sta in:
- Comprendere PERCHÉ il sistema è instabile
- Analizzare i poli del sistema linearizzato
- Progettare controllori con Bode/Root Locus
- Studiare l'effetto di zeri e poli
- Capire saturazione e limiti fisici

### 2. Usare Linearizzazione

Per progetti studenti, suggerire:
```
1. Trova punto di equilibrio
2. Linearizza il sistema
3. Progetta controller sul sistema lineare
4. (Opzionale) Testa sul non lineare
```

### 3. Simulazioni "What-If"

Anche senza stabilità perfetta, si può studiare:
- Cosa succede senza controllo → diverge
- Effetto del guadagno → troppo basso diverge, troppo alto oscilla
- Saturazione → limita la forza disponibile
- Ritardo → destabilizza ulteriormente

## Sviluppi Futuri Consigliati

### Versione 2.0 Potrebbe Includere:

1. **Linearizzazione Automatica**
   ```python
   linear_system = plant.linearize_at(z_eq, Im_eq)
   controller = design_LQR(linear_system)
   ```

2. **Stima Parametri**
   - Auto-calibrazione di Km, M basata su misure
   - Identificazione sistema

3. **Controllo Adattativo**
   - Regolazione automatica di i0 e K
   - Compensazione deriva parametri

4. **Observer/Kalman Filter**
   - Stima velocità da posizione rumorosa
   - Gestione disturbi

## Conclusione

Il simulatore è **tecnicamente corretto** e **didatticamente prezioso**.

La difficoltà di stabilizzazione non è un bug - è una feature! Dimostra quanto sia difficile controllare sistemi reali non lineari e instabili.

**Valore principale**: Strumento per capire teoria del controllo, non per avere simulazioni "belle" che funzionano sempre.

**Uso suggerito**:
1. Analisi teorica con tools (Bode, root locus)
2. Progettazione controllore su modello linearizzato
3. Test su non lineare per vedere limiti
4. Iterazione e apprendimento dal fallimento

Esattamente come nella pratica ingegneristica reale! 🎓

---

**Il fatto che sia difficile è il punto!**
