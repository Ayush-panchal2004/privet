import numpy as np
from mpl_toolkits.mplot3d import Axes3D
import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

#there wasoptiput in terminal, bthere was no visualization
import matplotlib.pyplot as plt

def plot_bloch_sphere(ax, state):
    ax.clear()
    # Draw sphere
    u, v = np.mgrid[0:2*np.pi:100j, 0:np.pi:100j]
    x = np.cos(u)*np.sin(v)
    y = np.sin(u)*np.sin(v)
    z = np.cos(v)
    ax.plot_surface(x, y, z, color='#00bfff', alpha=0.15, linewidth=0, zorder=1)
    # Draw axes
    ax.quiver(0,0,0,1,0,0,length=1,color='#e74c3c',arrow_length_ratio=0.1, linewidth=2, zorder=2)
    ax.quiver(0,0,0,0,1,0,length=1,color='#27ae60',arrow_length_ratio=0.1, linewidth=2, zorder=2)
    ax.quiver(0,0,0,0,0,1,length=1,color='#2980b9',arrow_length_ratio=0.1, linewidth=2, zorder=2)
    ax.text(1.15,0,0,'X',color='#e74c3c',fontsize=16, fontweight='bold')
    ax.text(0,1.15,0,'Y',color='#27ae60',fontsize=16, fontweight='bold')
    ax.text(0,0,1.15,'Z',color='#2980b9',fontsize=16, fontweight='bold')
    # Calculate Bloch vector
    state = np.array(state, dtype=complex)
    state = state / np.linalg.norm(state)
    a, b = state
    x_bloch = 2 * np.real(np.conj(a)*b)
    y_bloch = 2 * np.imag(np.conj(a)*b)
    z_bloch = np.abs(a)**2 - np.abs(b)**2
    ax.quiver(0,0,0,x_bloch,y_bloch,z_bloch,length=1,color='#2c3e50',arrow_length_ratio=0.18, linewidth=4, zorder=3)
    ax.scatter([x_bloch],[y_bloch],[z_bloch],color='#f39c12',s=180, edgecolor='k', zorder=4)
    # Style
    ax.set_xlim([-1.2,1.2])
    ax.set_ylim([-1.2,1.2])
    ax.set_zlim([-1.2,1.2])
    ax.set_box_aspect([1,1,1])
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([])
    ax.grid(False)
    ax.set_facecolor('#f8faff')
    ax.set_title("Bloch Sphere Representation", fontsize=18, fontweight='bold', color='#34495e', pad=20)

def get_state_from_entries(entries):
    try:
        a_real = float(entries['a_real'].get())
        a_imag = float(entries['a_imag'].get())
        b_real = float(entries['b_real'].get())
        b_imag = float(entries['b_imag'].get())
        a = complex(a_real, a_imag)
        b = complex(b_real, b_imag)
        state = [a, b]
        norm = np.linalg.norm(state)
        if norm == 0:
            return [1, 0]  # fallback to |0>
        state = [x / norm for x in state]
        return state
    except Exception:
        return [1, 0]  # fallback to |0>

def update_plot(*args):
    state = get_state_from_entries(entries)
    plot_bloch_sphere(ax, state)
    canvas.draw()
    # Update state label
    a = complex(float(entries['a_real'].get()), float(entries['a_imag'].get()))
    b = complex(float(entries['b_real'].get()), float(entries['b_imag'].get()))
    state_str = f"|ψ⟩ = ({a.real:.2f} {'+' if a.imag >= 0 else '-'} {abs(a.imag):.2f}i)|0⟩ + ({b.real:.2f} {'+' if b.imag >= 0 else '-'} {abs(b.imag):.2f}i)|1⟩"
    state_label.config(text=state_str)

root = tk.Tk()
root.title("Quantum State Analyzer")
root.configure(bg='#eaf6fb')
root.geometry("900x540")
root.resizable(False, False)

style = ttk.Style()
style.theme_use('clam')
style.configure('TFrame', background='#eaf6fb')
style.configure('TLabel', background='#eaf6fb', font=('Segoe UI', 13))
style.configure('TEntry', font=('Segoe UI', 13))
style.configure('TButton', font=('Segoe UI', 13, 'bold'), background='#2980b9', foreground='white')

mainframe = ttk.Frame(root, padding="18 18 18 18", style='TFrame')
mainframe.grid(row=0, column=0, sticky="nsew")
mainframe.columnconfigure(0, weight=1)
mainframe.columnconfigure(1, weight=3)
mainframe.rowconfigure(0, weight=1)

# Left: Entry fields
entry_frame = ttk.Frame(mainframe, style='TFrame')
entry_frame.grid(row=0, column=0, sticky="nsw", padx=(0, 30), pady=(0, 0))

title_label = ttk.Label(entry_frame, text="Enter Qubit State", font=('Segoe UI', 18, 'bold'), foreground='#34495e')
title_label.grid(row=0, column=0, columnspan=2, pady=(0, 18))

labels = {
    'a_real': "Re(a):",
    'a_imag': "Im(a):",
    'b_real': "Re(b):",
    'b_imag': "Im(b):"
}
entries = {}
defaults = {'a_real': '1', 'a_imag': '0', 'b_real': '0', 'b_imag': '0'}

for i, key in enumerate(labels):
    ttk.Label(entry_frame, text=labels[key], font=('Segoe UI', 14, 'bold'), foreground='#2980b9').grid(row=i+1, column=0, sticky="e", pady=8)
    entry = ttk.Entry(entry_frame, width=8, font=('Segoe UI', 14))
    entry.insert(0, defaults[key])
    entry.grid(row=i+1, column=1, sticky="w", pady=8)
    entries[key] = entry

for entry in entries.values():
    entry.bind("<KeyRelease>", update_plot)

# State display
state_label = ttk.Label(entry_frame, text="", font=('Segoe UI', 13, 'italic'), foreground='#7f8c8d', anchor='center')
state_label.grid(row=6, column=0, columnspan=2, pady=(18, 0))

# Right: Bloch sphere
fig = plt.figure(figsize=(5.5,5.5), facecolor='#eaf6fb')
ax = fig.add_subplot(111, projection='3d')
canvas = FigureCanvasTkAgg(fig, master=mainframe)
canvas.get_tk_widget().grid(row=0, column=1, sticky="nsew", padx=(0, 0), pady=(0, 0))

update_plot()

# Footer
footer = ttk.Label(root, text="Quantum State Analyzer © 2024", font=('Segoe UI', 11), foreground='#b2bec3', background='#eaf6fb', anchor='center')
footer.place(relx=0.5, rely=1.0, anchor='s', y=-8)

root.mainloop()