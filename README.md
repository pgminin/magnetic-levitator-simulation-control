# Magnetic Levitator Simulator

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Control Systems](https://img.shields.io/badge/control-systems-orange.svg)]()

An educational control systems simulator for magnetic levitation, featuring nonlinear dynamics, multiple controller design methods, and real-time 2D animation.

---

## 📸 Screenshots

### Main Simulation Interface
![Main Interface](docs/images/main_interface.png)
*Complete simulation environment with controller configuration and real-time plotting*

### Root Locus Design - Lead & Lead-Lag Compensators
![Root Locus Design](docs/images/root_locus_design.png)
*Dual sections for comparing Lead and Lead-Lag compensator designs side-by-side*

### 2D Real-Time Animation
![2D Animation](docs/images/animation_2d.png)
*Visual feedback with magnetic field lines, levitating sphere, and system state display*

### PID Guided Tuning
![PID Guided Tuning](docs/images/pid_guided_tuning.png)
*Educational guided tuning with multiple methods and ZPK pole-zero placement*

---

## 🎯 Features

### Core Simulation
- **Nonlinear Dynamics**: Full physics-based simulation with RK4 integration
- **Real-time 2D Animation**: Visual feedback with magnetic field lines and coil current visualization
- **State-Space Representation**: Complete system modeling with constraints and saturation

### Analysis Tools
- **Linearization**: Automatic linearization around equilibrium point
- **Stability Analysis**: Pole-zero analysis, eigenvalue computation
- **Transfer Function Analysis**: Bode, Nyquist, and Root Locus plots

### Controller Design
- **Root Locus Design**:
  - Lead compensator (1st order)
  - Lead-Lag compensator (2nd order)
  - Interactive pole-zero placement
  - Performance metrics (overshoot, settling time, rise time)

- **PID Controller Design**:
  - Guided tuning with multiple methods
  - ZPK (Zero-Pole-K) design for unstable plants
  - Educational insights on method limitations
  - Real-time performance visualization

### Educational Features
- **Workflow Guidance**: Step-by-step instructions throughout the interface
- **Method Comparisons**: Learn why certain tuning methods fail on unstable systems
- **Interactive Learning**: Immediate visual feedback on design choices

---

## 🚀 Quick Start

### Prerequisites
```bash
python >= 3.8
pip install numpy scipy control matplotlib
```

### Installation
```bash
# Clone the repository
git clone https://github.com/yourusername/magnetic-levitator.git
cd magnetic-levitator

# Install dependencies
pip install -r requirements.txt

# Run the simulator
python main.py
```

---

## 📖 Usage Guide

### Basic Workflow

1. **Run Simulation** (Tab 1: Simulation)
   - Configure initial conditions (position, velocity)
   - Choose controller type (Lead, Lead-Lag, or PID)
   - Set controller parameters (zeros, poles, gain)
   - Click **▶ RUN SIMULATION**
   - View real-time results and optional 2D animation

2. **Linearization** (Tab 4: Linearization)
   - Click **Calculate Linearization**
   - Analyze open-loop transfer function
   - Verify unstable poles (±30.23 rad/s)
   - Extract system matrices (A, B, C, D)

3. **Design Controller**
   
   **Option A: Root Locus Design** (Tab 5)
   - Choose **Lead** or **Lead-Lag** section
   - Enter zeros and poles
   - Adjust gain with slider
   - Click **🔄 Update Design**
   - Click **📊 Root Locus + Step** to verify
   - Note the design results (poles, metrics)

   **Option B: PID Design** (Tab 6)
   - Click **🎯 Guided Tuning**
   - Select **Method 3: ZPK Design** (recommended)
   - Click **Root Locus + Step** to verify
   - Click **✓ Apply & Close**

4. **Test on Nonlinear System** (Tab 1)
   - Enter designed controller parameters
   - Check ✓ **Use PID from Tab 6** (if using PID)
   - Click **▶ RUN SIMULATION**
   - Watch 2D animation (click **▶ Run Playback**)
   - Compare linear vs nonlinear performance

### Advanced Features

- **Square Wave Testing**: Test controller tracking with step changes
- **Disturbance Analysis**: Bode plot of Y/D transfer function
- **Noise Sensitivity**: Bode plot of Y/N transfer function

---

## 🎓 Educational Insights

### Why This Simulator?

This tool teaches control systems through **hands-on experimentation** with a real, unstable system. Students discover:

1. **Why Magnetic Levitation is Unstable**
   - Open-loop poles at ±30.23 rad/s (unstable!)
   - Requires active feedback control

2. **Method Limitations**
   - ❌ Ziegler-Nichols **fails** (plant starts at -180°)
   - ⚠️ Empirical methods need adjustment
   - ✅ Pole-zero placement **works best**

3. **Design Trade-offs**
   - **Lead**: Fast response, phase boost
   - **Lead-Lag**: Balanced performance, better disturbance rejection
   - **PID**: Zero steady-state error, simple structure

4. **Linear vs Nonlinear**
   - Linear design is approximate
   - Always verify on full nonlinear model
   - Saturation effects matter

---

## 📊 System Model

### Physical System
```
┌─────────────┐
│  Coil       │  ← Electromagnetic (fixed, top)
│  (fixed)    │
└─────────────┘
      ↓ Magnetic force F_mag
    ┌───┐
    │ ● │  ← Ferromagnetic sphere (levitating)
    └───┘
      ↓ Gravity (mg)
```

### Equations of Motion
```
State: x = [z, ż, i]ᵀ

Dynamics:
  m·z̈ = mg - F_mag(z, i)
  L·di/dt = u - R·i

where:
  F_mag = K_m · i² / z²
```

### Linearized Model (@ equilibrium)
```
Transfer Function:
  Gp(s) = -7224.6 / (s² - 913.6)

Poles: ±30.23 rad/s (UNSTABLE!)
DC Gain: 7.91
```

---

## 🛠️ Project Structure

```
magnetic_levitator/
├── main.py                    # Entry point
├── README.md                  # This file
├── requirements.txt           # Dependencies
├── LICENSE                    # MIT License
│
├── gui/
│   └── app.py                 # Main GUI (6 tabs)
│
├── simulation/
│   ├── model.py               # Nonlinear dynamics
│   └── integrator.py          # RK4 numerical integration
│
├── controllers/
│   ├── lead_compensator.py    # Lead controller
│   ├── pid_controller.py      # PID controller
│   └── continuous_tf.py       # Transfer function controller
│
├── analysis/
│   ├── linearization.py       # Jacobian linearization
│   ├── root_locus_design.py   # Root locus tools
│   └── pid_design.py          # PID design algorithms
│
└── animation/
    └── animator.py            # 2D matplotlib animation
```

---

## 📈 Performance Examples

### Lead Compensator
**Design:** K=-0.227, z=-29, p=-150

**Results:**
- Overshoot: ~25%
- Settling time: ~0.4s
- Phase margin: 45°

### Lead-Lag Compensator
**Design:** α=-27, αβ=-150, γ=-4.5, γδ=-0.5, K=-1.0

**Results:**
- Overshoot: ~15%
- Settling time: ~0.3s
- Phase margin: 55°
- ✅ Better disturbance rejection than Lead

### PID Controller (ZPK)
**Design:** Kp=-0.213, Ti=0.234, Td=0.025, Tf=0.007

**Results:**
- Overshoot: ~18%
- Settling time: ~0.35s
- Zero steady-state error

---

## 💡 Tips for Best Results

1. **Always Start with Linearization**
   - Go to Tab 4 first
   - Calculate linearization before designing

2. **Use ZPK Design for Unstable Plants**
   - Tab 6 → Guided Tuning → Method 3: ZPK Design
   - Best method for magnetic levitator

3. **Verify on Nonlinear System**
   - Linear design is approximate
   - Always test in Tab 1 simulation

4. **Watch the Animation**
   - Visual feedback reveals behavior
   - See saturation, oscillations, convergence

5. **Compare Lead vs Lead-Lag**
   - Both sections always visible in Tab 5
   - Design both, compare results side-by-side

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Simulation diverges | Check controller gains, verify closed-loop poles in LHP |
| "No linearization" warning | Run linearization in Tab 4 first |
| Animation doesn't open | Check matplotlib backend for your OS |
| Poor nonlinear performance | Linear design is approximate—reduce bandwidth or increase robustness |
| Controller saturates | Increase voltage/current limits or redesign with lower gain |

---

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### High-Priority Enhancements
- [ ] Loop shaping frequency design (Tab 7)
- [ ] Digital controller design (Tab 8)
- [ ] LQR/LQG state-space control (Tab 9-10)
- [ ] Export results to CSV/PDF
- [ ] Enhanced 3D visualization

---

## 📝 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) for details.

---

## 📚 References

### Theory
1. Ogata, K. (2010). *Modern Control Engineering*. Prentice Hall.
2. Franklin, G. F., et al. (2019). *Feedback Control of Dynamic Systems*. Pearson.
3. Åström, K. J., & Murray, R. M. (2021). *Feedback Systems*. Princeton University Press.

### Implementation
- [Python Control Systems Library](https://python-control.readthedocs.io/)
- [NumPy Documentation](https://numpy.org/doc/)
- [Matplotlib Documentation](https://matplotlib.org/)

---

## 🎯 Roadmap

### ✅ Version 1.0 (Current)
- Nonlinear simulation with RK4
- Linearization tools
- Root Locus design (Lead/Lead-Lag)
- PID design with guided tuning
- 2D animation
- Educational features

### ⏳ Version 1.1 (Planned)
- Loop shaping frequency design
- Digital controller design
- Enhanced animation
- Export functionality

### 🔮 Version 2.0 (Future)
- State-space control (LQR/LQG)
- Robust control (H∞)
- Model Predictive Control
- 3D visualization
- Hardware-in-the-loop

---

## 🙏 Acknowledgments

- **Python Control Community**: For excellent control systems tools
- **Educational Inspiration**: Classic control textbooks and university courses
- **Design Philosophy**: Learning through experimentation and visual feedback

### Development Methodology

This application was developed using the **Vibe Coding** methodology with [**Claude Sonnet 4.5**](https://www.anthropic.com/claude) by Anthropic. Vibe Coding is an AI-assisted development approach where:

- **Human expertise** guides the design vision and educational goals
- **AI assistance** (Claude) implements features, refines code, and generates documentation
- **Iterative collaboration** between human and AI creates robust, well-documented software

This project demonstrates how AI can accelerate educational software development while maintaining high code quality and comprehensive documentation.

*Learn more about Claude at [anthropic.com](https://www.anthropic.com)*

---

## 📞 Contact

**Project Link**: [https://github.com/yourusername/magnetic-levitator](https://github.com/pgminin/magnetic-levitator-simulation-control/)

---

**Made with ❤️ for control systems education**

*Star ⭐ this repo if you find it useful!*
