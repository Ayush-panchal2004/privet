#include "simulator.h"
#include <stdlib.h>
#include <math.h>
#include <stdio.h>

// Initialize state to |000...0⟩
void init_state(QuantumState *qs) {
    for (int i = 0; i < STATE_VECTOR_SIZE; i++) {
        qs->state[i] = 0.0 + 0.0 * I;
    }
    qs->state[0] = 1.0 + 0.0 * I; // |000...0⟩
}

// Apply single-qubit gate
void apply_single_qubit_gate(QuantumState *qs, double complex gate[2][2], int target_qubit) {
    for (int i = 0; i < STATE_VECTOR_SIZE; i++) {
        if (((i >> target_qubit) & 1) == 0) {
            int i0 = i;
            int i1 = i | (1 << target_qubit);

            double complex a = qs->state[i0];
            double complex b = qs->state[i1];

            qs->state[i0] = gate[0][0] * a + gate[0][1] * b;
            qs->state[i1] = gate[1][0] * a + gate[1][1] * b;
        }
    }
}

// Controlled single-qubit gate (e.g., CX)
void apply_controlled_gate(QuantumState *qs, double complex gate[2][2], int control_qubit, int target_qubit) {
    for (int i = 0; i < STATE_VECTOR_SIZE; i++) {
        if (((i >> control_qubit) & 1) == 1 && ((i >> target_qubit) & 1) == 0) {
            int i0 = i;
            int i1 = i | (1 << target_qubit);

            double complex a = qs->state[i0];
            double complex b = qs->state[i1];

            qs->state[i0] = gate[0][0] * a + gate[0][1] * b;
            qs->state[i1] = gate[1][0] * a + gate[1][1] * b;
        }
    }
}

// Toffoli gate: control1 & control2 → target
void apply_toffoli_gate(QuantumState *qs, int control1, int control2, int target) {
    for (int i = 0; i < STATE_VECTOR_SIZE; i++) {
        if (((i >> control1) & 1) && ((i >> control2) & 1) && ((i >> target) & 1) == 0) {
            int i0 = i;
            int i1 = i | (1 << target);

            double complex a = qs->state[i0];
            double complex b = qs->state[i1];

            // X gate
            qs->state[i0] = b;
            qs->state[i1] = a;
        }
    }
}

// Normalize the quantum state
void normalize_state(QuantumState *qs) {
    double norm = 0.0;
    for (int i = 0; i < STATE_VECTOR_SIZE; i++) {
        norm += creal(qs->state[i]) * creal(qs->state[i]) +
                cimag(qs->state[i]) * cimag(qs->state[i]);
    }
    norm = sqrt(norm);
    for (int i = 0; i < STATE_VECTOR_SIZE; i++) {
        qs->state[i] /= norm;
    }
}

// Debug: print top-N most probable basis states
void print_top_states(const QuantumState *qs, int top_n) {
    typedef struct {
        int index;
        double prob;
    } StateProb;

    StateProb *arr = malloc(sizeof(StateProb) * STATE_VECTOR_SIZE);
    for (int i = 0; i < STATE_VECTOR_SIZE; i++) {
        double p = creal(qs->state[i]) * creal(qs->state[i]) +
                   cimag(qs->state[i]) * cimag(qs->state[i]);
        arr[i] = (StateProb){i, p};
    }

    // Sort by probability (descending)
    for (int i = 0; i < STATE_VECTOR_SIZE - 1; i++) {
        for (int j = i + 1; j < STATE_VECTOR_SIZE; j++) {
            if (arr[j].prob > arr[i].prob) {
                StateProb tmp = arr[i];
                arr[i] = arr[j];
                arr[j] = tmp;
            }
        }
    }

    printf("\nTop %d States:\n", top_n);
    for (int i = 0; i < top_n; i++) {
        printf("|");
        for (int b = NUM_QUBITS - 1; b >= 0; b--) {
            printf("%d", (arr[i].index >> b) & 1);
        }
        printf("⟩  →  %.6f\n", arr[i].prob);
    }

    free(arr);
}
