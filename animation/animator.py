"""
animation/animator.py
=====================
2D Animation module for magnetic levitator (SRS v1.0 + Field Lines Extension)

Principle: Deterministic playback of pre-simulated data.
No model recalculation during animation.

Extension: Dynamic magnetic field lines visualization.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch
from matplotlib.animation import FuncAnimation


class LevitatorAnimator:
    """
    Animator for 2D post-simulation visualization.
    
    RF-A1: GUI integration
    RF-A2: Physical system rendering
    RF-A3: Coordinate mapping
    RF-A4: Continuous playback (play/pause/stop/loop)
    RF-A5: On-screen information
    RF-A6: Visual effects (coil color proportional to Im)
    EXTENSION: Magnetic field lines (dynamic with Im)
    """
    
    def __init__(self, time_vector, z_vector, current_vector, z0=0.022):
        """
        Args:
            time_vector: np.array - simulation times [s]
            z_vector: np.array - sphere positions [m]
            current_vector: np.array - coil current [A]
            z0: float - equilibrium point [m]
        
        CL3: Input data validation
        """
        # Validation
        if not isinstance(time_vector, np.ndarray):
            time_vector = np.array(time_vector)
        if not isinstance(z_vector, np.ndarray):
            z_vector = np.array(z_vector)
        if not isinstance(current_vector, np.ndarray):
            current_vector = np.array(current_vector)
        
        if len(time_vector) != len(z_vector) or len(time_vector) != len(current_vector):
            raise ValueError("CL3: Inconsistent data - vectors of different lengths")
        
        if len(time_vector) == 0:
            raise ValueError("CL3: Empty data")
        
        # CL1: Check divergence
        self.diverged = np.any(~np.isfinite(z_vector)) or \
                       np.any(z_vector < 0.001) or \
                       np.any(z_vector > 0.150)
        
        self.time = time_vector
        self.z = z_vector
        self.Im = current_vector
        self.z0 = z0
        
        # Playback state
        self._frame_idx = 0
        self._playing = False
        self._loop = True
        self._speed = 1.0  # Playback speed (1.0 = realtime, 2.0 = 2x, etc)
        
        # RF-A3: Coordinate mapping parameters
        # Range centered on z0 for optimal positioning
        z_range = 0.06  # ±30mm from z0
        self.z_min_visual = max(0.0, self.z0 - z_range)
        self.z_max_visual = self.z0 + z_range
        self.y_canvas_min = 0.10   # canvas coordinates
        self.y_canvas_max = 0.90
        
        # Graphics
        self.fig = None
        self.ax = None
        self.anim = None
        
        # SRS v1.3: Static magnetic field lines (geometry never changes)
        self.static_field_geometry = self._create_static_field_lines()
        self.field_line_artists = []  # Line2D objects
        self.show_field_lines = True
        self.Im_max_ref = 2.0  # Reference current for normalization
        
    def _map_z_to_canvas(self, z_phys):
        """
        RF-A3: Mappatura lineare z fisico → coordinate canvas
        Con gestione saturazione
        
        COORDINATE SYSTEM:
        - z_phys = 0: sphere in contact with coil (top of screen)
        - z_phys increases: sphere moves away (bottom of screen)
        
        INVERTED MAPPING:
        - small z → high y_canvas (0.90) → near coil
        - large z → low y_canvas (0.10) → far from coil
        """
        z_clamped = np.clip(z_phys, self.z_min_visual, self.z_max_visual)
        ratio = (z_clamped - self.z_min_visual) / (self.z_max_visual - self.z_min_visual)
        # INVERTED: z aumenta → y_canvas diminuisce
        return self.y_canvas_max - ratio * (self.y_canvas_max - self.y_canvas_min)
    
    def _get_coil_color(self, Im_value):
        """
        RF-A6: Coil color proportional to Im
        Intensity: from yellow (low current) to red (high current)
        """
        # Normalizza Im tra 0 e 1 (assumendo range 0-2A tipico)
        Im_norm = np.clip(Im_value / 2.0, 0.0, 1.0)
        
        # Interpolazione colore: giallo → arancione → rosso
        r = 1.0
        g = 1.0 - Im_norm * 0.7
        b = 0.1 * (1.0 - Im_norm)
        
        return (r, g, b)
    
    def _create_static_field_lines(self):
        """
        SRS v1.3: Magnetic dipole field lines - MINIMAL curvature
        
        Using cos^0.4 for almost linear extension → both lobes fully visible.
        """
        # Coil bottom position
        coil_y_bottom = 0.90
        coil_x = 0.0
        
        # Angular parameter: 0 to π
        theta = np.linspace(0.01, np.pi - 0.01, 150)
        
        static_lines = []
        
        # INCREASED: 9 pairs instead of 5 for better density
        # Lines closer together → clearer interaction with sphere
        C_values = [0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65]
        
        for C in C_values:
            # MINIMAL curvature: |cos|^0.2 (quasi lineare!)
            # θ=45° → r=93%, θ=60° → r=87% → linee molto estese
            r = C * np.abs(np.cos(theta))**0.2
            
            # Cartesian coordinates
            x_original = r * np.sin(theta)
            y_original = -r * np.cos(theta)
            
            # Rotation 90° clockwise
            x_rotated = y_original
            y_rotated = -x_original
            
            # Translate to coil position
            x_final = coil_x + x_rotated
            y_final = coil_y_bottom + y_rotated
            
            # Keep all points within canvas
            valid = (y_final >= 0.01) & (y_final <= 0.89) & (np.abs(x_final) <= 0.49)
            
            if np.sum(valid) > 3:
                static_lines.append((x_final[valid], y_final[valid]))
        
        return static_lines
    
    def setup_scene(self, figsize=(10, 8)):
        """
        RF-A2: Rendering sistema fisico
        - Coil elettromagnetica fissa superiore
        - Sphere mobile verticale
        - Sensore ottico stilizzato
        + Controlli velocità interattivi
        """
        self.fig = plt.figure(figsize=figsize, facecolor='#0d1117')
        
        # Layout: area principale + barra controlli in basso
        gs = self.fig.add_gridspec(2, 1, height_ratios=[20, 1], 
                                    hspace=0.02, left=0.05, right=0.95,
                                    top=0.96, bottom=0.02)
        
        self.ax = self.fig.add_subplot(gs[0])
        self.ax.set_xlim(-0.5, 0.5)
        self.ax.set_ylim(0, 1)
        self.ax.set_aspect('equal')
        self.ax.axis('off')
        self.ax.set_facecolor('#0d1117')
        
        # Title
        self.ax.text(0, 0.98, 'Magnetic Levitator - 2D Animation',
                    ha='center', va='top', fontsize=14, color='#ff7043',
                    weight='bold')
        
        # ─── Electromagnetic coil (fixed, upper) ───
        coil_y = self.y_canvas_max
        coil_width = 0.3
        coil_height = 0.04
        
        self.coil_rect = FancyBboxPatch(
            (-coil_width/2, coil_y - coil_height),
            coil_width, coil_height,
            boxstyle="round,pad=0.005",
            facecolor='#d4ac2a',
            edgecolor='#8b7d3a',
            linewidth=2,
            zorder=5
        )
        self.ax.add_patch(self.coil_rect)
        
        self.ax.text(0, coil_y - coil_height/2, 'COIL',
                    ha='center', va='center', fontsize=8,
                    color='#0d1117', weight='bold', zorder=6)
        
        # ─── SRS v1.3: Static magnetic field lines ───
        # Lines are pre-computed and never change geometry
        # Only intensity (linewidth/alpha) varies with Im
        if self.show_field_lines:
            for x_line, y_line in self.static_field_geometry:
                line, = self.ax.plot(x_line, y_line,
                                    color='#00d4ff', linewidth=2.0,
                                    alpha=0.6, linestyle='-',
                                    zorder=2)  # Below sphere (zorder=10)
                self.field_line_artists.append(line)
        
        # ─── Sphere (mobile) ───
        z_init = self.z[0]
        y_init = self._map_z_to_canvas(z_init)
        
        self.sphere = Circle((0, y_init), 0.03,
                            facecolor='#c8ccd0',
                            edgecolor='#909498',
                            linewidth=2,
                            zorder=10)
        self.ax.add_patch(self.sphere)
        
        # Riflesso sfera
        self.sphere_highlight = Circle((-0.008, y_init + 0.008), 0.01,
                                       facecolor='white',
                                       alpha=0.6,
                                       zorder=11)
        self.ax.add_patch(self.sphere_highlight)
        
        # ─── Sensore ottico stilizzato ───
        sensor_x_left = -0.35
        sensor_x_right = 0.35
        n_sensors = 8
        
        for i in range(n_sensors):
            y_sensor = self.y_canvas_min + (i / (n_sensors - 1)) * (self.y_canvas_max - self.y_canvas_min)
            
            # LED emettitore (sinistra)
            self.ax.plot(sensor_x_left, y_sensor, 's',
                        color='#00e676', markersize=5, zorder=8)
            
            # Fotodiodo ricevitore (destra)
            self.ax.plot(sensor_x_right, y_sensor, 's',
                        color='#ff5252', markersize=5, zorder=8)
            
            # Fascio ottico (linea tratteggiata)
            self.ax.plot([sensor_x_left + 0.02, sensor_x_right - 0.02],
                        [y_sensor, y_sensor],
                        color='#00e676', alpha=0.3, linestyle='--',
                        linewidth=1, zorder=4)
        
        # Labels sensore
        self.ax.text(sensor_x_left - 0.05, (self.y_canvas_min + self.y_canvas_max)/2,
                    'LED', ha='right', va='center', fontsize=8,
                    color='#00e676', rotation=90)
        self.ax.text(sensor_x_right + 0.05, (self.y_canvas_min + self.y_canvas_max)/2,
                    'FOTO', ha='left', va='center', fontsize=8,
                    color='#ff5252', rotation=90)
        
        # ─── Linea z0 (riferimento) ───
        y_z0 = self._map_z_to_canvas(self.z0)
        self.ax.axhline(y=y_z0, color='#ff7043', linestyle=':',
                       linewidth=1.5, alpha=0.6, zorder=3)
        self.ax.text(0.42, y_z0, f'z₀ = {self.z0*1000:.1f} mm',
                    va='center', fontsize=8, color='#ff7043')
        
        # ─── Scala verticale ───
        # Calcola range in mm per tick appropriati
        z_min_mm = self.z_min_visual * 1000
        z_max_mm = self.z_max_visual * 1000
        z_span_mm = z_max_mm - z_min_mm
        
        # Tick ogni 10mm se range < 80mm, altrimenti ogni 20mm
        tick_step = 10 if z_span_mm < 80 else 20
        
        for z_mm in range(int(z_min_mm), int(z_max_mm) + 1, tick_step):
            z_m = z_mm / 1000.0
            if self.z_min_visual <= z_m <= self.z_max_visual:
                y_scale = self._map_z_to_canvas(z_m)
                self.ax.plot([0.45, 0.47], [y_scale, y_scale],
                            color='#6e7681', linewidth=1, zorder=2)
                self.ax.text(0.48, y_scale, f'{z_mm}',
                            va='center', fontsize=7, color='#6e7681')
        
        self.ax.text(0.48, self.y_canvas_max + 0.02, 'mm',
                    ha='center', fontsize=7, color='#6e7681')
        
        # ─── RF-A5: Info box (dynamic text) ───
        info_y = 0.02
        self.info_text = self.ax.text(
            0, info_y,
            '',
            ha='center', va='bottom',
            fontsize=10,
            color='#c9d1d9',
            family='monospace',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='#161b22',
                     edgecolor='#30363d', linewidth=1),
            zorder=20
        )
        
        # CL1: Warning divergenza
        if self.diverged:
            self.ax.text(0, 0.5, '⚠ DIVERGENZA RILEVATA ⚠',
                        ha='center', va='center', fontsize=16,
                        color='#f85149', weight='bold',
                        bbox=dict(boxstyle='round', facecolor='#0d1117',
                                 edgecolor='#f85149', linewidth=2),
                        zorder=25)
        
        # ─── Barra controlli velocità ───
        from matplotlib.widgets import Button
        
        ax_controls = self.fig.add_subplot(gs[1])
        ax_controls.set_xlim(0, 1)
        ax_controls.set_ylim(0, 1)
        ax_controls.axis('off')
        
        # Label velocità
        ax_controls.text(0.05, 0.5, 'Speed:', ha='left', va='center',
                        fontsize=10, color='#c9d1d9', weight='bold')
        
        # Bottoni velocità
        button_width = 0.07
        button_x_start = 0.20
        speeds = [('0.5x', 0.5), ('1x', 1.0), ('2x', 2.0), ('5x', 5.0), ('10x', 10.0), ('20x', 20.0)]
        
        self._speed_buttons = []
        for i, (label, speed) in enumerate(speeds):
            bx = button_x_start + i * (button_width + 0.015)
            ax_btn = self.fig.add_axes([bx, 0.01, button_width, 0.03])
            
            # Colore: verde se speed corrente, grigio altrimenti
            color = '#2ecc71' if speed == self._speed else '#34495e'
            
            btn = Button(ax_btn, label, color=color, hovercolor='#3498db')
            btn.label.set_fontsize(9)
            btn.label.set_color('white')
            
            # Callback
            btn.on_clicked(lambda event, s=speed: self._on_speed_change(s))
            self._speed_buttons.append((btn, speed, ax_btn))
    
    def _on_speed_change(self, new_speed):
        """Callback per cambio velocità - aggiorna bottoni"""
        self.set_speed(new_speed)
        
        # Aggiorna colori bottoni
        for btn, speed, ax_btn in self._speed_buttons:
            color = '#2ecc71' if speed == self._speed else '#34495e'
            btn.color = color
            btn.ax.set_facecolor(color)
        
        self.fig.canvas.draw_idle()
    
    def play(self):
        """RF-A4: Avvia playback"""
        self._playing = True
    
    def pause(self):
        """RF-A4: Mette in pausa"""
        self._playing = False
    
    def stop(self):
        """RF-A4: Stop and reset"""
        self._playing = False
        self._frame_idx = 0
    
    def set_loop(self, loop):
        """RF-A4: Abilita/disabilita loop automatico"""
        self._loop = loop
    
    def set_speed(self, speed):
        """
        Imposta velocità di playback
        
        Args:
            speed: float - moltiplicatore velocità (1.0 = realtime, 2.0 = 2x, 5.0 = 5x, etc)
        """
        self._speed = max(0.1, float(speed))  # Min 0.1x, no limite superiore
    
    def _update_frame(self, frame_num):
        """
        Callback FuncAnimation - aggiorna posizione sfera e info
        RF-A4: Playback continuo con velocità variabile
        """
        if not self._playing:
            return
        
        # CL1: Stop if divergence
        if self.diverged and self._frame_idx >= len(self.time) - 1:
            self.pause()
            return
        
        # Calcola quanti frame saltare in base alla velocità
        # speed=2.0 → salta 1 frame (ogni 2 frame ne mostra 1)
        # speed=5.0 → salta 4 frame (ogni 5 frame ne mostra 1)
        frame_skip = max(1, int(self._speed))
        
        idx = self._frame_idx
        
        # RF-A4: Loop automatico
        if idx >= len(self.time):
            if self._loop:
                self._frame_idx = 0
                idx = 0
            else:
                self.pause()
                return
        
        # Estrai dati frame corrente
        t = self.time[idx]
        z = self.z[idx]
        Im = self.Im[idx]
        
        # Aggiorna posizione sfera
        y_canvas = self._map_z_to_canvas(z)
        self.sphere.center = (0, y_canvas)
        self.sphere_highlight.center = (-0.008, y_canvas + 0.008)
        
        # RF-A6: Update coil color proportional to Im
        coil_color = self._get_coil_color(Im)
        self.coil_rect.set_facecolor(coil_color)
        
        # SRS v1.3: Update field lines INTENSITY only (geometry is static)
        if self.show_field_lines and len(self.field_line_artists) > 0:
            # Normalize current intensity (0 to 1)
            Im_norm = np.clip(abs(Im) / self.Im_max_ref, 0.0, 1.0)
            
            # All lines scale together (they're already in order: inner to outer)
            for i, line in enumerate(self.field_line_artists):
                # Inner lines slightly more prominent
                if i == 0:  # Innermost
                    base_width = 2.5
                    base_alpha = 0.7
                elif i == 1:
                    base_width = 2.2
                    base_alpha = 0.65
                else:  # Outer lines
                    base_width = 2.0
                    base_alpha = 0.6
                
                # Scale with current (minimum 20% even at Im=0 for visibility)
                new_width = base_width * (0.2 + 0.8 * Im_norm)
                new_alpha = base_alpha * (0.2 + 0.8 * Im_norm)
                
                line.set_linewidth(new_width)
                line.set_alpha(new_alpha)
        
        # RF-A5: Aggiorna info box con velocità
        progress = (idx + 1) / len(self.time) * 100
        speed_str = f'{self._speed:.1f}x' if self._speed != 1.0 else 'realtime'
        info_str = (f't = {t:.3f} s  |  '
                   f'z = {z*1000:.2f} mm  |  '
                   f'Im = {Im:.3f} A  |  '
                   f'{progress:.0f}%  [{speed_str}]')
        self.info_text.set_text(info_str)
        
        # Avanza di frame_skip frames
        self._frame_idx += frame_skip
        
        # Return all updated artists (sphere, coil, info, field lines)
        artists = [self.sphere, self.sphere_highlight, self.coil_rect, self.info_text]
        if self.show_field_lines:
            artists.extend(self.field_line_artists)
        return artists
    
    def start_animation(self, interval=33):
        """
        RF-A4: Avvia FuncAnimation
        
        Args:
            interval: millisecondi tra frame (default 33 ms ≈ 30 FPS)
        
        Time 1:1 with simulation:
        - dt_sim = time[1] - time[0]
        - interval = dt_sim * 1000 (per mantenere tempo reale)
        """
        if self.fig is None:
            raise RuntimeError("Chiamare setup_scene() prima di start_animation()")
        
        # Calcola intervallo per tempo 1:1
        if len(self.time) > 1:
            dt_sim = self.time[1] - self.time[0]
            interval_realtime = int(dt_sim * 1000)
            # Limita per performance (min 20ms = 50 FPS)
            interval = max(interval_realtime, 20)
        
        self._playing = True
        
        self.anim = FuncAnimation(
            self.fig,
            self._update_frame,
            frames=len(self.time),
            interval=interval,
            blit=False,
            repeat=True
        )
        
        plt.show()


# ─── Funzione di utility per integrazione GUI ───

def create_animation_from_simdata(sim_data, z0=0.022):
    """
    Helper per creare animator da SimulationData
    
    RF-A1: Integrazione con GUI esistente
    CL2: Gestione simulazione non eseguita
    
    Args:
        sim_data: oggetto SimulationData dal simulatore
        z0: punto di equilibrio
    
    Returns:
        LevitatorAnimator instance
    """
    # CL2: Check dati disponibili
    if sim_data is None:
        raise ValueError("CL2: Simulazione non eseguita")
    
    if not hasattr(sim_data, 'time') or len(sim_data.time) == 0:
        raise ValueError("CL2: Dati simulazione vuoti")
    
    # Converti a numpy se necessario
    if not isinstance(sim_data.time, np.ndarray):
        sim_data.to_arrays()
    
    # Crea animator
    animator = LevitatorAnimator(
        time_vector=sim_data.time,
        z_vector=sim_data.position,
        current_vector=sim_data.current,
        z0=z0
    )
    
    return animator
