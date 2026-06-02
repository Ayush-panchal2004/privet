#include <stdio.h>
#include <string.h>
#include <math.h>
#include <complex.h>
#include <stdlib.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <unistd.h>
#endif

#define NUM_QUBITS 10
#define MAX_GATES 100
typedef double complex Complex;

typedef struct {
    char gate[10];
    int qubits[2];
    double param1, param2, param3;
} GateApplication;

Complex qubits[NUM_QUBITS][2];
int gate_count = 0;
GateApplication circuit[MAX_GATES];

Complex H[2][2] = {
    {1 / sqrt(2) + 0.0*I, 1 / sqrt(2) + 0.0*I},
    {1 / sqrt(2) + 0.0*I, -1 / sqrt(2) + 0.0*I}
};

Complex X[2][2] = {
    {0 + 0.0*I, 1 + 0.0*I},
    {1 + 0.0*I, 0 + 0.0*I}
};

Complex Y[2][2] = {
    {0 + 0.0*I, -I},
    {I, 0 + 0.0*I}
};

Complex Z[2][2] = {
    {1 + 0.0*I, 0 + 0.0*I},
    {0 + 0.0*I, -1 + 0.0*I}
};

Complex S[2][2] = {
    {1 + 0.0*I, 0 + 0.0*I},
    {0 + 0.0*I, I}
};

Complex T[2][2] = {
    {1 + 0.0*I, 0 + 0.0*I},
    {0 + 0.0*I, cexp(I * M_PI / 4)}
};

void clear_screen() {
#ifdef _WIN32
    system("cls");
#else
    system("clear");
#endif
}

void initialize_qubits() {
    for (int i = 0; i < NUM_QUBITS; i++) {
        qubits[i][0] = 1 + 0.0 * I;
        qubits[i][1] = 0 + 0.0 * I;
    }
}

void print_gate_guide() {
    printf("\n================ Quantum Gate Guide ================\n");
    printf("Each qubit starts in the state ψ = a|0⟩ + b|1⟩\n\n");
    printf("Gate  |  Matrix Form\n");
    printf("------|-----------------------------\n");
    printf("H     |  1/√2 [1  1]\n       |       [1 -1]\n");
    printf("X     |      [0 1]\n       |      [1 0]\n");
    printf("Y     |      [0 -i]\n       |      [i  0]\n");
    printf("Z     |      [1  0]\n       |      [0 -1]\n");
    printf("S     |      [1  0]\n       |      [0  i]\n");
    printf("T     |      [1     0]\n       |      [0 exp(iπ/4)]\n");
    printf("RX    | cos(θ/2) -i·sin(θ/2)\n       | -i·sin(θ/2) cos(θ/2)\n");
    printf("RY    | cos(θ/2) -sin(θ/2)\n       | sin(θ/2)  cos(θ/2)\n");
    printf("RZ    | exp(-iθ/2)   0\n       | 0        exp(iθ/2)\n");
    printf("U3    | cos(θ/2)       -e^{iλ}·sin(θ/2)\n       | e^{iφ}·sin(θ/2)  e^{i(φ+λ)}·cos(θ/2)\n");
    printf("====================================================\n\n");
    printf("Type 'start' to begin simulation: ");
    char input[10];
    while (1) {
        scanf("%s", input);
        if (strcmp(input, "start") == 0) break;
    }
    clear_screen();
}

void apply_gate(const char *gate, int target) {
    Complex a = qubits[target][0];
    Complex b = qubits[target][1];
    Complex result[2];

    if (strcmp(gate, "H") == 0) {
        result[0] = H[0][0] * a + H[0][1] * b;
        result[1] = H[1][0] * a + H[1][1] * b;
    } else if (strcmp(gate, "X") == 0) {
        result[0] = X[0][0] * a + X[0][1] * b;
        result[1] = X[1][0] * a + X[1][1] * b;
    } else if (strcmp(gate, "Y") == 0) {
        result[0] = Y[0][0] * a + Y[0][1] * b;
        result[1] = Y[1][0] * a + Y[1][1] * b;
    } else if (strcmp(gate, "Z") == 0) {
        result[0] = Z[0][0] * a + Z[0][1] * b;
        result[1] = Z[1][0] * a + Z[1][1] * b;
    } else if (strcmp(gate, "S") == 0) {
        result[0] = S[0][0] * a + S[0][1] * b;
        result[1] = S[1][0] * a + S[1][1] * b;
    } else if (strcmp(gate, "T") == 0) {
        result[0] = T[0][0] * a + T[0][1] * b;
        result[1] = T[1][0] * a + T[1][1] * b;
    } else if (strcmp(gate, "RX") == 0 || strcmp(gate, "RY") == 0 || strcmp(gate, "RZ") == 0 || strcmp(gate, "U3") == 0) {
        double theta, phi, lambda;
        printf("Enter parameters (theta [and phi, lambda if U3]): ");
        scanf("%lf", &theta);
        phi = lambda = 0;
        if (strcmp(gate, "U3") == 0) {
            scanf("%lf %lf", &phi, &lambda);
        }
        if (strcmp(gate, "RX") == 0) {
            Complex m[2][2] = {
                {cos(theta/2), -I*sin(theta/2)},
                {-I*sin(theta/2), cos(theta/2)}
            };
            result[0] = m[0][0]*a + m[0][1]*b;
            result[1] = m[1][0]*a + m[1][1]*b;
        } else if (strcmp(gate, "RY") == 0) {
            Complex m[2][2] = {
                {cos(theta/2), -sin(theta/2)},
                {sin(theta/2), cos(theta/2)}
            };
            result[0] = m[0][0]*a + m[0][1]*b;
            result[1] = m[1][0]*a + m[1][1]*b;
        } else if (strcmp(gate, "RZ") == 0) {
            Complex m[2][2] = {
                {cexp(-I*theta/2), 0},
                {0, cexp(I*theta/2)}
            };
            result[0] = m[0][0]*a;
            result[1] = m[1][1]*b;
        } else if (strcmp(gate, "U3") == 0) {
            Complex m[2][2] = {
                {cos(theta/2), -cexp(I*lambda)*sin(theta/2)},
                {cexp(I*phi)*sin(theta/2), cexp(I*(phi+lambda))*cos(theta/2)}
            };
            result[0] = m[0][0]*a + m[0][1]*b;
            result[1] = m[1][0]*a + m[1][1]*b;
        }
        circuit[gate_count].param1 = theta;
        circuit[gate_count].param2 = phi;
        circuit[gate_count].param3 = lambda;
    } else {
        printf("\n[!] Unsupported gate: %s\n\n", gate);
        return;
    }

    qubits[target][0] = result[0];
    qubits[target][1] = result[1];

    strcpy(circuit[gate_count].gate, gate);
    circuit[gate_count].qubits[0] = target;
    gate_count++;
}

void display_circuit() {
    for (int i = 0; i < NUM_QUBITS; i++) {
        printf("q%d", i);
        for (int j = 0; j < gate_count; j++) {
            if (circuit[j].qubits[0] == i)
                printf("---[%s]---", circuit[j].gate);
            else
                printf("-----------");
        }
        printf("\n");
    }
    printf("\n");
    for (int i = 0; i < NUM_QUBITS; i++) {
        Complex a = qubits[i][0];
        Complex b = qubits[i][1];
        printf("q%d = (%.4f + %.4fi)|0⟩ + (%.4f + %.4fi)|1⟩\n",
               i, creal(a), cimag(a), creal(b), cimag(b));
    }
    printf("\n");
}

int main() {
    initialize_qubits();
    print_gate_guide();

    while (1) {
        char gate[10];
        int qubit;
        printf("Enter gate (H, X, Y, Z, S, T, RX, RY, RZ, U3) or 'exit': ");
        scanf("%s", gate);
        if (strcmp(gate, "exit") == 0) break;
        printf("Enter target qubit (0-%d): ", NUM_QUBITS - 1);
        scanf("%d", &qubit);
        if (qubit < 0 || qubit >= NUM_QUBITS) {
            printf("Invalid qubit index.\n");
            continue;
        }
        apply_gate(gate, qubit);
        clear_screen();
        display_circuit();
    }
    return 0;
}