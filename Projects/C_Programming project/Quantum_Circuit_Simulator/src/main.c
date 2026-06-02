#include <stdio.h>
#include <math.h>
#include "simulator.h"
#include "gates.h"
#include "gui.h"

int main() {
    QuantumState qs;
    init_state(&qs);  // Create 10-qubit |000...0⟩ state

    // Example 1: Hadamard on qubit 0
    apply_single_qubit_gate(&qs, H_GATE, 0);

    // Example 2: CNOT from qubit 0 to 1
    apply_controlled_gate(&qs, X_GATE, 0, 1);

    // Example 3: U3 gate on qubit 2
    double theta = M_PI / 2;
    double phi   = 0;
    double lambda = M_PI;
    double complex u3[2][2];
    create_u3_gate(u3, theta, phi, lambda);
    apply_single_qubit_gate(&qs, u3, 2);

    // Example 4: Toffoli gate (controls: 0,1 → target: 3)
    apply_toffoli_gate(&qs, 0, 1, 3);

    // Normalize amplitudes (optional safety)
    normalize_state(&qs);

    // Show Top 10 States (CLI debug)
    print_top_states(&qs, 10);

    // Render Histogram using SDL2
    draw_histogram(&qs, 10);  // show top 10 amplitudes visually

    return 0;
}
