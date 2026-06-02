module qmult #(
    parameter Q = 16,   // Number of Fractional Bits
    parameter N = 32    // Total Width (16 int + 16 frac)
)(
    input  logic signed [N-1:0] i_a,    // Input A
    input  logic signed [N-1:0] i_b,    // Input B
    output logic signed [N-1:0] o_res,  // Result (32-bit)
    output logic                o_ovr   // Overflow Flag
);

    // 1. Temporary Variable (64-bit) to hold the big multiplication
    logic signed [2*N-1:0] temp_result;

    always_comb begin
        // Step A: Basic Multiplication
        temp_result = i_a * i_b;

        // Step B: The "Quantization" (The magic slice)
        // We cut out the middle 32 bits.
        // If Q=16, the math result has 32 decimal bits. We discard the bottom 16.
        // We keep bits [47:16]
        o_res = temp_result[N+Q-1 : Q];

        // Step C: Overflow Check (Optional for now, set to 0)
        o_ovr = 0; 
    end

endmodule