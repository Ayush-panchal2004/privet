#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <complex.h>
#include <string.h>

#define MAX_STEPS 10
#define N 2

// Gates
const double complex H[N][N] = {
    {1.0 / sqrt(2),  1.0 / sqrt(2)},
    {1.0 / sqrt(2), -1.0 / sqrt(2)}
};

const double complex X[N][N] = {
    {0, 1},
    {1, 0}
};

// Apply gate
void apply_gate(double complex state[N], const double complex gate[N][N]) {
    double complex result[N] = {0};
    for (int i = 0; i < N; ++i)
        for (int j = 0; j < N; ++j)
            result[i] += gate[i][j] * state[j];
    memcpy(state, result, sizeof(result));
}

// Print ASCII circuit
void print_ascii_circuit(char circuit[MAX_STEPS][4], int steps) {
    printf("\nQuantum Circuit:\nq0: ");
    for (int i = 0; i < steps; ++i) {
        printf("--[%s]", circuit[i]);
    }
    printf("\n\n");
}

// Print state vector
void print_state(double complex state[N]) {
    printf("State Vector:\n");
    for (int i = 0; i < N; ++i) {
        printf("|%d⟩: %.3f + %.3fi\n", i, creal(state[i]), cimag(state[i]));
    }
    printf("\n");
}

// Print measurement probabilities
void print_probabilities(double complex state[N]) {
    printf("Measurement Probabilities:\n");
    for (int i = 0; i < N; ++i) {
        double p = pow(cabs(state[i]), 2);
        printf("|%d⟩: %6.2f%% ", i, p * 100);
        int bars = (int)(p * 20);
        for (int j = 0; j < bars; ++j) printf("|");
        printf("\n");
    }
    printf("\n");
}

int main() {
    double complex qubit[N] = {1.0 + 0.0*I, 0.0 + 0.0*I};  // |0⟩
    char circuit[MAX_STEPS][4] = {""};
    int step = 0;
    char choice;

    printf("Quantum Circuit Simulator (ASCII)\n");
    printf("Supported gates: [H]ad, [X] Pauli-X, [M]easure, [Q]uit\n");

    while (step < MAX_STEPS) {
        printf("Step %d - Choose gate (H/X/M/Q): ", step + 1);
        scanf(" %c", &choice);

        if (choice == 'H' || choice == 'h') {
            apply_gate(qubit, H);
            strcpy(circuit[step], "H");
        } else if (choice == 'X' || choice == 'x') {
            apply_gate(qubit, X);
            strcpy(circuit[step], "X");
        } else if (choice == 'M' || choice == 'm') {
            strcpy(circuit[step], "M");
            break;  // simulate measurement stop
        } else if (choice == 'Q' || choice == 'q') {
            break;
        } else {
            printf("Invalid gate.\n");
            continue;
        }

        step++;
    }

    print_ascii_circuit(circuit, step + 1);
    print_state(qubit);
    print_probabilities(qubit);

    return 0;
}
