#include "gates.h"
#include <math.h>
#include <complex.h>

#define PI M_PI
#define I (_Complex_I)

// Single-qubit gates
void gate_identity(double complex m[2][2]) {
    m[0][0] = 1; m[0][1] = 0;
    m[1][0] = 0; m[1][1] = 1;
}

void gate_x(double complex m[2][2]) {
    m[0][0] = 0; m[0][1] = 1;
    m[1][0] = 1; m[1][1] = 0;
}

void gate_y(double complex m[2][2]) {
    m[0][0] = 0; m[0][1] = -I;
    m[1][0] = I; m[1][1] = 0;
}

void gate_z(double complex m[2][2]) {
    m[0][0] = 1; m[0][1] = 0;
    m[1][0] = 0; m[1][1] = -1;
}

void gate_h(double complex m[2][2]) {
    double s = 1.0 / sqrt(2.0);
    m[0][0] = s; m[0][1] = s;
    m[1][0] = s; m[1][1] = -s;
}

void gate_s(double complex m[2][2]) {
    m[0][0] = 1; m[0][1] = 0;
    m[1][0] = 0; m[1][1] = I;
}

void gate_sd(double complex m[2][2]) {
    m[0][0] = 1; m[0][1] = 0;
    m[1][0] = 0; m[1][1] = -I;
}

void gate_t(double complex m[2][2]) {
    m[0][0] = 1; m[0][1] = 0;
    m[1][0] = 0; m[1][1] = cexp(I * PI / 4.0);
}

void gate_td(double complex m[2][2]) {
    m[0][0] = 1; m[0][1] = 0;
    m[1][0] = 0; m[1][1] = cexp(-I * PI / 4.0);
}

void gate_rx(double complex m[2][2], double theta) {
    m[0][0] = cos(theta/2); m[0][1] = -I * sin(theta/2);
    m[1][0] = -I * sin(theta/2); m[1][1] = cos(theta/2);
}

void gate_ry(double complex m[2][2], double theta) {
    m[0][0] = cos(theta/2); m[0][1] = -sin(theta/2);
    m[1][0] = sin(theta/2); m[1][1] = cos(theta/2);
}

void gate_rz(double complex m[2][2], double theta) {
    m[0][0] = cexp(-I * theta/2); m[0][1] = 0;
    m[1][0] = 0; m[1][1] = cexp(I * theta/2);
}

void gate_u1(double complex m[2][2], double lambda) {
    m[0][0] = 1; m[0][1] = 0;
    m[1][0] = 0; m[1][1] = cexp(I * lambda);
}

void gate_u2(double complex m[2][2], double phi, double lambda) {
    double s = 1.0 / sqrt(2.0);
    m[0][0] = s;
    m[0][1] = -cexp(I * lambda) * s;
    m[1][0] = cexp(I * phi) * s;
    m[1][1] = cexp(I * (phi + lambda)) * s;
}

void gate_u3(double complex m[2][2], double theta, double phi, double lambda) {
    m[0][0] = cos(theta/2);
    m[0][1] = -cexp(I * lambda) * sin(theta/2);
    m[1][0] = cexp(I * phi) * sin(theta/2);
    m[1][1] = cexp(I * (phi + lambda)) * cos(theta/2);
}

// Two-qubit gates (4x4)
void gate_cx(double complex m[4][4]) {
    for (int i = 0; i < 4; ++i)
        for (int j = 0; j < 4; ++j) m[i][j] = 0;
    m[0][0] = 1; m[1][1] = 1;
    m[2][3] = 1; m[3][2] = 1;
}

void gate_cy(double complex m[4][4]) {
    for (int i = 0; i < 4; ++i)
        for (int j = 0; j < 4; ++j) m[i][j] = 0;
    m[0][0] = 1; m[1][1] = 1;
    m[2][3] = -I; m[3][2] = I;
}

void gate_cz(double complex m[4][4]) {
    for (int i = 0; i < 4; ++i)
        for (int j = 0; j < 4; ++j) m[i][j] = 0;
    m[0][0] = 1; m[1][1] = 1;
    m[2][2] = 1; m[3][3] = -1;
}

void gate_ch(double complex m[4][4]) {
    double s = 1.0 / sqrt(2.0);
    for (int i = 0; i < 4; ++i)
        for (int j = 0; j < 4; ++j) m[i][j] = 0;
    m[0][0] = 1; m[1][1] = 1;
    m[2][2] = s; m[2][3] = s;
    m[3][2] = s; m[3][3] = -s;
}

void gate_crx(double complex m[4][4], double theta) {
    gate_identity(m); // fallback: not implemented
}

void gate_cry(double complex m[4][4], double theta) {
    gate_identity(m); // fallback: not implemented
}

void gate_crz(double complex m[4][4], double theta) {
    gate_identity(m); // fallback: not implemented
}

void gate_cu1(double complex m[4][4], double lambda) {
    gate_identity(m); // fallback
}

void gate_cu3(double complex m[4][4], double theta, double phi, double lambda) {
    gate_identity(m); // fallback
}

void gate_swap(double complex m[4][4]) {
    for (int i = 0; i < 4; ++i)
        for (int j = 0; j < 4; ++j) m[i][j] = 0;
    m[0][0] = 1;
    m[1][2] = 1;
    m[2][1] = 1;
    m[3][3] = 1;
}

// Three-qubit gates (8x8)
void gate_ccx(double complex m[8][8]) {
    for (int i = 0; i < 8; ++i)
        for (int j = 0; j < 8; ++j) m[i][j] = 0;
    for (int i = 0; i < 7; ++i) m[i][i] = 1;
    m[6][6] = 0;
    m[6][7] = 1;
    m[7][7] = 0;
    m[7][6] = 1;
}

void gate_ccz(double complex m[8][8]) {
    for (int i = 0; i < 8; ++i)
        for (int j = 0; j < 8; ++j) m[i][j] = 0;
    for (int i = 0; i < 8; ++i) m[i][i] = 1;
    m[7][7] = -1;
}

void gate_cswap(double complex m[8][8]) {
    for (int i = 0; i < 8; ++i)
        for (int j = 0; j < 8; ++j) m[i][j] = 0;
    m[0][0] = 1;
    m[1][1] = 1;
    m[2][2] = 1;
    m[3][3] = 1;
    m[4][4] = 1;
    m[5][6] = 1;
    m[6][5] = 1;
    m[7][7] = 1;
}
