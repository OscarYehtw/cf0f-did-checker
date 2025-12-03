#python -m venv venv
#.\venv\Scripts\Activate.ps1
#pip install pandas numpy plotly openpyxl
#pip install -r requirements.txt
#!/usr/bin/env python3
import matplotlib
matplotlib.use("TkAgg")  # Force TkAgg backend

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.patches import Ellipse
from colour.plotting import plot_chromaticity_diagram_CIE1976UCS, colour_style
import warnings

# ---------- Suppress colour-science standalone/show warnings ----------
warnings.filterwarnings("ignore", category=UserWarning, module="colour.utilities.verbose")

# ---------- Math: point in ellipse ----------
def is_point_in_ellipse(x, y, cx, cy, major, minor):
    a = major / 2.0
    b = minor / 2.0
    if a == 0 or b == 0:
        return False
    return ((x - cx)**2) / (a**2) + ((y - cy)**2) / (b**2) <= 1.0

# ---------- GUI CLASS ----------
class EllipseCheckerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CIE 1976 Ellipse Checker")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # Layout
        self.main_frame = tk.Frame(root)
        self.main_frame.pack(fill="both", expand=True)
        self.plot_frame = tk.Frame(self.main_frame)
        self.plot_frame.pack(side=tk.LEFT, fill="both", expand=True)
        self.ctrl_frame = tk.Frame(self.main_frame, padx=15, pady=10)
        self.ctrl_frame.pack(side=tk.RIGHT, fill="y")

        # Matplotlib Figure
        colour_style()  # Older version without arguments
        self.fig, self.ax = plt.subplots(figsize=(7,6))

        # Canvas
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill="both", expand=True)

        # Toolbar
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.plot_frame)
        self.toolbar.update()
        self.canvas_widget.pack(fill="both", expand=True)

        # Draw initial CIE1976 diagram
        self._draw_initial_plot()

        # Control Panel
        labels = ["Target u′", "Target v′",
                  "Semi-major axis", "Semi-minor axis",
                  "Test Point u′", "Test Point v′"]
        defaults = [0.272, 0.559, 0.0258, 0.0061, 0.275, 0.552]
        self.entries = []

        for i, (text, val) in enumerate(zip(labels, defaults)):
            ttk.Label(self.ctrl_frame, text=text).grid(row=i, column=0, sticky="w", pady=4)
            ent = ttk.Entry(self.ctrl_frame, width=18)
            ent.insert(0, str(val))
            ent.grid(row=i, column=1, pady=4)
            self.entries.append(ent)

        ttk.Button(self.ctrl_frame, text="CHECK", command=self.check_point)\
            .grid(row=len(labels), column=0, columnspan=2, pady=12)

    # Initial plot
    def _draw_initial_plot(self):
        self.ax.clear()
        plot_chromaticity_diagram_CIE1976UCS(standalone=False, axes=self.ax)
        self.ax.set_xlim(0,0.7)
        self.ax.set_ylim(0,0.7)
        self.ax.set_xlabel("u′")
        self.ax.set_ylabel("v′")
        self.ax.set_title("CF0F DID Check")
        self.canvas_draw()

    # CHECK button action
    def check_point(self):
        try:
            u0, v0 = float(self.entries[0].get()), float(self.entries[1].get())
            major, minor = float(self.entries[2].get()), float(self.entries[3].get())
            u, v = float(self.entries[4].get()), float(self.entries[5].get())
        except:
            messagebox.showerror("Invalid Input", "Please enter valid numeric values.")
            return

        inside = is_point_in_ellipse(u, v, u0, v0, major*2, minor*2)

        self.ax.clear()
        plot_chromaticity_diagram_CIE1976UCS(standalone=False, axes=self.ax)

        # Ellipse
        e = Ellipse((u0,v0), major*2, minor*2, edgecolor="black", linewidth=1.5, facecolor="none")
        self.ax.add_patch(e)
        # Center point
        self.ax.scatter([u0],[v0], s=80, c="black", label="Target u',v'")
        # PASS/FAIL point
        color = "green" if inside else "red"
        label = "PASS" if inside else "FAIL"
        self.ax.scatter([u],[v], s=80, c=color, label=label)

        self.ax.set_xlim(0,0.7)
        self.ax.set_ylim(0,0.7)
        self.ax.set_xlabel("u′")
        self.ax.set_ylabel("v′")
        self.ax.set_title("CF0F DID Check")
        self.ax.legend()
        self.canvas_draw()

    def canvas_draw(self):
        self.canvas.draw()
        if hasattr(self, 'toolbar'):
            self.toolbar.update()

    # Safe exit
    def on_close(self):
        self.canvas.get_tk_widget().destroy()
        plt.close(self.fig)
        self.root.destroy()

# ---------- RUN ----------
if __name__ == "__main__":
    root = tk.Tk()
    app = EllipseCheckerGUI(root)
    root.mainloop()
