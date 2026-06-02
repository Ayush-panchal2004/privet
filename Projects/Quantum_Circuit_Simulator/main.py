import tkinter as tk
from tkinter import messagebox
import numpy as np

class QuantumCircuitSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("Quantum Circuit Simulator")
        self.root.attributes('-fullscreen', True)
        self.root.configure(bg="#1e1e1e")

        # Canvas for layout
        self.circuit_canvas = tk.Canvas(root, bg="#1e1e1e", width=1300, height=400, highlightthickness=0)
        self.circuit_canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.palette_canvas = tk.Canvas(root, bg="#2b2b2b", height=150, highlightthickness=0)
        self.palette_canvas.pack(side=tk.LEFT, fill=tk.X)

        self.state_canvas = tk.Canvas(root, bg="#1e1e1e", height=150, highlightthickness=0)
        self.state_canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Quantum wires
        self.qubit_lines = []
        for i in range(2):
            y = 100 + i * 100
            line = self.circuit_canvas.create_line(50, y, 1200, y, width=2, fill="white")
            label = self.circuit_canvas.create_text(20, y, text=f"q{i}", fill="white", font=("Courier", 16))
            self.qubit_lines.append((line, y))

        # Vertical time steps
        self.column_lines = []
        for i in range(20):
            x = 100 + i * 60
            line = self.circuit_canvas.create_line(x, 50, x, 300, fill="#444444", dash=(2, 4))
            self.column_lines.append((x, i))

        # Gate palette
        self.gates = ["H", "X", "Z", "CNOT"]
        self.gate_colors = {"H": "#61dafb", "X": "#ff5555", "Z": "#50fa7b", "CNOT": "#bd93f9"}
        self.gate_items = {}

        for i, gate in enumerate(self.gates):
            x, y = 60 + i * 80, 75
            rect = self.palette_canvas.create_rectangle(x-25, y-25, x+25, y+25, fill=self.gate_colors[gate])
            text = self.palette_canvas.create_text(x, y, text=gate, font=("Arial", 14), fill="black")
            self.gate_items[rect] = gate
            self.gate_items[text] = gate

        # Add Run Simulation button
        self.run_button = tk.Button(self.palette_canvas, text="Run Simulation", command=self.simulate_circuit, bg="green", fg="white", font=("Arial", 12))
        self.run_button.place(x=500, y=50)

        # Drag-and-drop vars
        self.dragging_gate = None
        self.dragging_gate_widget = None

        self.palette_canvas.bind("<Button-1>", self.start_drag)
        self.palette_canvas.bind("<B1-Motion>", self.do_drag)
        self.palette_canvas.bind("<ButtonRelease-1>", self.end_drag)

        self.gate_positions = []
        self.waiting_for_cnot = False
        self.cnot_info = {}

        self.circuit_canvas.bind("<Button-1>", self.handle_click)

    def start_drag(self, event):
        gate = self.gate_items.get(self.palette_canvas.find_closest(event.x, event.y)[0])
        if gate:
            self.dragging_gate = gate
            x, y = event.x, event.y
            self.dragging_gate_widget = self.circuit_canvas.create_rectangle(
                x-25, y-25, x+25, y+25, fill=self.gate_colors[gate]
            )
            self.dragging_gate_text = self.circuit_canvas.create_text(x, y, text=gate, font=("Arial", 14), fill="black")

    def do_drag(self, event):
        if self.dragging_gate_widget:
            self.circuit_canvas.coords(
                self.dragging_gate_widget,
                event.x-25, event.y-25, event.x+25, event.y+25
            )
            self.circuit_canvas.coords(self.dragging_gate_text, event.x, event.y)

    def end_drag(self, event):
        if not self.dragging_gate_widget:
            return

        y = event.y
        closest_q = min(enumerate(self.qubit_lines), key=lambda q: abs(q[1][1] - y))
        qubit_index, (_, qubit_y) = closest_q

        x = event.x
        closest_col = min(self.column_lines, key=lambda c: abs(c[0] - x))
        column_x, column_index = closest_col

        self.circuit_canvas.coords(
            self.dragging_gate_widget,
            column_x - 25, qubit_y - 25, column_x + 25, qubit_y + 25
        )
        self.circuit_canvas.coords(self.dragging_gate_text, column_x, qubit_y)

        if self.dragging_gate == "CNOT":
            self.waiting_for_cnot = True
            self.cnot_info = {
                "column": column_index,
                "item": self.dragging_gate_widget,
                "text": self.dragging_gate_text,
                "control": None,
                "target": None
            }
            self.circuit_canvas.itemconfig(self.dragging_gate_text, text="C")
            messagebox.showinfo("CNOT Gate", "Click control qubit, then target qubit.")
        else:
            self.gate_positions.append((self.dragging_gate, qubit_index, column_index))
            self.waiting_for_cnot = False
            self.cnot_info = {}

        self.dragging_gate = None
        self.dragging_gate_widget = None

    def handle_click(self, event):
        if not self.waiting_for_cnot:
            return

        y = event.y
        clicked_q = min(enumerate(self.qubit_lines), key=lambda q: abs(q[1][1] - y))
        qubit_index, (_, qubit_y) = clicked_q

        if self.cnot_info["control"] is None:
            self.cnot_info["control"] = qubit_index
            self.circuit_canvas.itemconfig(self.cnot_info["text"], text="•")
        elif self.cnot_info["target"] is None:
            if qubit_index == self.cnot_info["control"]:
                messagebox.showerror("Error", "Control and target must be different!")
                return
            self.cnot_info["target"] = qubit_index
            column_index = self.cnot_info["column"]
            column_x = self.column_lines[column_index][0]
            target_y = self.qubit_lines[qubit_index][1]
            self.circuit_canvas.itemconfig(self.cnot_info["text"], text="⊕")
            self.circuit_canvas.create_line(
                column_x, self.qubit_lines[self.cnot_info["control"]][1],
                column_x, target_y,
                width=2, fill="#bd93f9"
            )
            self.gate_positions.append(("CNOT", self.cnot_info["control"], self.cnot_info["target"], column_index))
            self.waiting_for_cnot = False
            self.cnot_info = {}

    def simulate_circuit(self):
        self.state_canvas.delete("all")

        # Define gates
        I = np.eye(2)
        X = np.array([[0,1],[1,0]])
        Z = np.array([[1,0],[0,-1]])
        H = 1/np.sqrt(2) * np.array([[1,1],[1,-1]])
        CNOT = np.array([
            [1,0,0,0],
            [0,1,0,0],
            [0,0,0,1],
            [0,0,1,0]
        ])

        gate_map = {"H": H, "X": X, "Z": Z}

        # Build circuit as list of 4x4 matrices for each column
        ops = [np.eye(4, dtype=complex) for _ in range(20)]
        for item in self.gate_positions:
            if item[0] == "CNOT":
                _, control, target, col = item
                ops[col] = CNOT @ ops[col]
            else:
                gate, qubit, col = item
                mat = gate_map[gate]
                full = np.kron(mat, I) if qubit == 0 else np.kron(I, mat)
                ops[col] = full @ ops[col]

        # Apply circuit to |00>
        state = np.array([1,0,0,0], dtype=complex)
        for op in ops:
            state = op @ state

        # Plot result
        labels = ["|00⟩", "|01⟩", "|10⟩", "|11⟩"]
        probs = np.abs(state) ** 2
        for i, p in enumerate(probs):
            bar_len = int(p * 300)
            y = 20 + i * 30
            self.state_canvas.create_text(10, y+10, text=labels[i], fill="white", anchor="w", font=("Courier", 14))
            self.state_canvas.create_rectangle(70, y, 70 + bar_len, y + 20, fill="#61dafb")
            self.state_canvas.create_text(380, y+10, text=f"{p:.2f}", fill="white", anchor="e", font=("Courier", 12))

if __name__ == "__main__":
    root = tk.Tk()
    app = QuantumCircuitSimulator(root)
    root.mainloop()
