import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
import matplotlib.animation as animation

# 1. Setup the initial data
x_base = np.linspace(0, 2 * np.pi, 1000)

initial_phase_x = 0.0  # in degrees
initial_phase_y = 90.0 # Set default to 90° to easily form a circle
initial_persistence = 50 

# Initial sine functions
x = np.sin(x_base + np.radians(initial_phase_x))
y = np.sin(x_base + np.radians(initial_phase_y))

# 2. Create the figure and layout with CRT aesthetic styling
fig, ax = plt.subplots(figsize=(8, 8), facecolor='black')
plt.subplots_adjust(bottom=0.3)  # Extra room at the bottom for 3 sliders

# Set CRT Monitor Background and Monospace fonts
ax.set_facecolor('black')
plt.rcParams['font.family'] = 'monospace'

ax.set_title("Tektronix 526 Vectorscope, Phase Error detection", color='#33ff99', fontsize=12, fontweight='bold')
ax.set_xlabel("X = sin(t + phase_x)", color='#33ff99', fontsize=10)
ax.set_ylabel("Y = sin(t + phase_y)", color='#33ff99', fontsize=10)

# Style grid, ticks, and borders for CRT look
ax.grid(True, color='#003311', linestyle='--', linewidth=0.8)
ax.axhline(0, color='#005522', lw=1)
ax.axvline(0, color='#005522', lw=1)
ax.set_xlim(-1.2, 1.2)
ax.set_ylim(-1.2, 1.2)

# Fix the aspect ratio to 1:1 so circles stay perfect circles
ax.set_aspect('equal', adjustable='box')

for spine in ax.spines.values():
    spine.set_color('#005522')
ax.tick_params(colors='#33ff99', labelcolor='#33ff99')

# 3. Add Sliders
ax_phase_x = plt.axes([0.25, 0.15, 0.65, 0.03], facecolor='#111111')
ax_phase_y = plt.axes([0.25, 0.10, 0.65, 0.03], facecolor='#111111')
ax_persis   = plt.axes([0.25, 0.05, 0.65, 0.03], facecolor='#111111')

slider_phase_x = Slider(
    ax=ax_phase_x, label='Phase X (°)', valmin=0.0, valmax=180.0, valinit=initial_phase_x, valfmt='%0.1f°', color='#33ff99'
)
slider_phase_y = Slider(
    ax=ax_phase_y, label='Phase Y (°)', valmin=0.0, valmax=180.0, valinit=initial_phase_y, valfmt='%0.1f°', color='#33ff99'
)
slider_persis = Slider(
    ax=ax_persis, label='Persistence', valmin=1, valmax=1000, valinit=initial_persistence, valfmt='%d', color='#33ff99'
)

for s in [slider_phase_x, slider_phase_y, slider_persis]:
    s.label.set_color('#33ff99')
    s.valtext.set_color('#33ff99')

# 4. Persistence setup & Management logic
trace_history = []

def add_trace_to_history(x_data, y_data):
    max_persistence_traces = int(slider_persis.val)
    
    # Draw the new persistent trace behind the active one
    (old_line,) = ax.plot(x_data, y_data, lw=0.8, color='#00aa44', alpha=0.3)
    trace_history.append(old_line)
    
    while len(trace_history) > max_persistence_traces:
        expired_line = trace_history.pop(0)
        expired_line.remove()

# Active primary trace (bright green)
(active_line,) = ax.plot(x, y, lw=2.0, color='#33ff99')

last_tracked_x = None
last_tracked_y = None

def animate(frame):
    global last_tracked_x, last_tracked_y
    
    p_x = slider_phase_x.val
    p_y = slider_phase_y.val
    
    # Persistent incremental offset flip every 2 seconds
    flip_offset = 180.0 if (frame // 2) % 2 == 1 else 0.0
    total_phase_x = (p_x + flip_offset) % 360.0
    
    new_x = np.sin(x_base + np.radians(total_phase_x))
    new_y = np.sin(x_base + np.radians(p_y))
    
    if last_tracked_x is not None and (not np.array_equal(new_x, last_tracked_x) or not np.array_equal(new_y, last_tracked_y)):
        add_trace_to_history(last_tracked_x, last_tracked_y)
        
    last_tracked_x = new_x.copy()
    last_tracked_y = new_y.copy()
    
    active_line.set_xdata(new_x)
    active_line.set_ydata(new_y)
    
    max_allowed = int(slider_persis.val)
    while len(trace_history) > max_allowed:
        expired = trace_history.pop(0)
        expired.remove()
        
    return [active_line] + trace_history

ani = animation.FuncAnimation(fig, animate, interval=1000, blit=False, cache_frame_data=False)

def update(val):
    fig.canvas.draw_idle()

slider_phase_x.on_changed(update)
slider_phase_y.on_changed(update)
slider_persis.on_changed(update)

plt.show()