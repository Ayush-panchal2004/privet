#ifndef GATES_H
#define GATES_H

#include <complex.h>

// Single-qubit gates
void gate_identity(double complex m[2][2]);
void gate_x(double complex m[2][2]);
void gate_y(double complex m[2][2]);
void gate_z(double complex m[2][2]);
void gate_h(double complex m[2][2]);
void gate_s(double complex m[2][2]);
void gate_sd(double complex m[2][2]);   // S†
void gate_t(double complex m[2][2]);
void gate_td(double complex m[2][2]);   // T†
void gate_rx(double complex m[2][2], double theta);
void gate_ry(double complex m[2][2], double theta);
void gate_rz(double complex m[2][2], double theta);
void gate_u1(double complex m[2][2], double lambda);
void gate_u2(double complex m[2][2], double phi, double lambda);
void gate_u3(double complex m[2][2], double theta, double phi, double lambda);

// Two-qubit gates
void gate_cx(double complex m[4][4]);
void gate_cy(double complex m[4][4]);
void gate_cz(double complex m[4][4]);
void gate_ch(double complex m[4][4]);
void gate_crx(double complex m[4][4], double theta);
void gate_cry(double complex m[4][4], double theta);
void gate_crz(double complex m[4][4], double theta);
void gate_cu1(double complex m[4][4], double lambda);
void gate_cu3(double complex m[4][4], double theta, double phi, double lambda);
void gate_swap(double complex m[4][4]);
void gate_cswap(double complex m[8][8]);  // Fredkin

// Three-qubit gates
void gate_ccx(double complex m[8][8]);
void gate_ccz(double complex m[8][8]);

#endif
