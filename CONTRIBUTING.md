# Contributing to Magnetic Levitator Simulator

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## 🚀 Getting Started

1. **Fork the repository**
2. **Clone your fork**
   ```bash
   git clone https://github.com/yourusername/magnetic-levitator.git
   cd magnetic-levitator
   ```
3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
4. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 💡 Areas for Contribution

### High Priority
- [ ] Loop shaping frequency design tools (Tab 7)
- [ ] Digital controller design and discretization (Tab 8)
- [ ] Export functionality (CSV, PDF reports)
- [ ] Enhanced documentation and tutorials

### Medium Priority
- [ ] State-space controller design (LQR/LQG)
- [ ] Additional test cases and examples
- [ ] Performance optimizations
- [ ] UI/UX improvements

### Advanced
- [ ] Robust control (H∞, μ-synthesis)
- [ ] Model Predictive Control (MPC)
- [ ] 3D visualization
- [ ] Hardware-in-the-loop support

## 📝 Code Guidelines

### Style
- Follow PEP 8 style guide
- Use meaningful variable names
- Add docstrings to all functions and classes
- Keep functions focused and modular

### Documentation
- Update README.md if adding new features
- Add inline comments for complex logic
- Include examples in docstrings

### Testing
- Test new features thoroughly
- Verify on nonlinear simulation
- Check edge cases (saturation, instability)

## 🔧 Development Workflow

1. **Make your changes**
   - Write clean, documented code
   - Follow existing code structure
   - Test thoroughly

2. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add: brief description of changes"
   ```
   
   Commit message format:
   - `Add: ` for new features
   - `Fix: ` for bug fixes
   - `Update: ` for improvements
   - `Docs: ` for documentation changes

3. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

4. **Open a Pull Request**
   - Provide clear description of changes
   - Reference any related issues
   - Include screenshots if UI changes

## 🐛 Bug Reports

When reporting bugs, please include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Error messages or screenshots

## 💬 Questions and Discussions

- Open an issue for questions
- Use GitHub Discussions for general topics
- Be respectful and constructive

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to control systems education! 🎓
