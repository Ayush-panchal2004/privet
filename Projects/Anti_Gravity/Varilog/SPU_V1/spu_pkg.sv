package spu_pkg;

    // Standard Q16.16 format
    parameter N = 32;

    // Define the "Cable" that holds both Red (Real) and Blue (Imag) wires
    typedef struct packed {
        logic signed [N-1:0] r; // Real Part
        logic signed [N-1:0] i; // Imaginary Part
    } complex_t;

endpackage