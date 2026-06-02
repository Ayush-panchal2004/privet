// Import our "Dictionary" so we know what complex_t is
import spu_pkg::*;

module universal_pe #(
    parameter Q = 16
)(
    input logic clk,
    input logic rst_n, // Active Low Reset

    // --- NEIGHBOR INPUTS (Clean & Packed) ---
    input complex_t i_north,
    input complex_t i_south,
    input complex_t i_east,
    input complex_t i_west,
    
    // --- CENTER INPUT (Feedback from previous step) ---
    input complex_t i_center,

    // --- COEFFICIENTS ---
    // Alpha: Controls Self-Interaction (Mass/Potential)
    input complex_t i_alpha, 
    // Beta: Controls Diffusion (Flow rate to neighbors)
    input complex_t i_beta,

    // --- OUTPUT ---
    output complex_t o_next
);

    // 1. Sum the Neighbors first
    // We add the Real parts together, and Imag parts together
    complex_t sum_neighbors;

    always_comb begin
        sum_neighbors.r = i_north.r + i_south.r + i_east.r + i_west.r;
        sum_neighbors.i = i_north.i + i_south.i + i_east.i + i_west.i;
    end

    // 2. Calculate the Terms
    complex_t term_self; // Alpha * Center
    complex_t term_diff; // Beta * Sum_Neighbors

    // INSTANCE 1: Self Interaction
    complex_mult #(.Q(Q)) mult_self (
        .i_a(i_alpha), 
        .i_b(i_center), 
        .o_res(term_self)
    );

    // INSTANCE 2: Diffusion
    complex_mult #(.Q(Q)) mult_diff (
        .i_a(i_beta), 
        .i_b(sum_neighbors), 
        .o_res(term_diff)
    );

    // 3. Final Update Logic (Sequential - happens on Clock Tick)
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // On Reset, clear everything to 0
            o_next.r <= 0;
            o_next.i <= 0;
        end else begin
            // The Next State = Self_Term + Diffusion_Term
            o_next.r <= term_self.r + term_diff.r;
            o_next.i <= term_self.i + term_diff.i;
        end
    end

endmodule