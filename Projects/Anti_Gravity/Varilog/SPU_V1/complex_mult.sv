// Import the dictionary so we understand "complex_t"
import spu_pkg::*;

module complex_mult #(
    parameter Q = 16
)(
    // INPUTS: Now just two clean cables
    input  complex_t i_a,
    input  complex_t i_b,

    // OUTPUT: One clean cable
    output complex_t o_res
);

    // Internal wires for the 4 multiplications
    logic signed [N-1:0] m1, m2, m3, m4;

    // --- INSTANTIATE THE 4 MULTIPLIERS ---
    // Note: We use ".r" and ".i" to grab the specific parts inside the cable

    // 1. AC (Real * Real)
    qmult #(.N(N), .Q(Q)) mult_ac (
        .i_a(i_a.r), .i_b(i_b.r), .o_res(m1), .o_ovr()
    );

    // 2. BD (Imag * Imag)
    qmult #(.N(N), .Q(Q)) mult_bd (
        .i_a(i_a.i), .i_b(i_b.i), .o_res(m2), .o_ovr()
    );

    // 3. AD (Real * Imag)
    qmult #(.N(N), .Q(Q)) mult_ad (
        .i_a(i_a.r), .i_b(i_b.i), .o_res(m3), .o_ovr()
    );

    // 4. BC (Imag * Real)
    qmult #(.N(N), .Q(Q)) mult_bc (
        .i_a(i_a.i), .i_b(i_b.r), .o_res(m4), .o_ovr()
    );

    // --- FINAL SUMMATION ---
    always_comb begin
        // Real Part = AC - BD
        o_res.r = m1 - m2;
        
        // Imag Part = AD + BC
        o_res.i = m3 + m4; 
    end

endmodule