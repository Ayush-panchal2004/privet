`timescale 1ns / 1ps

// =========================================================================
// Module: spu_row_compute (2nd-Order Physics System)
// Description: Computes one row of the State-Space Matrix multiplication.
// Math: x_new_row = (A_coeff_0 * x_0) + (A_coeff_1 * x_1)
// Architecture: Fully parallel spatial dataflow (No memory fetching)
// =========================================================================

module spu_row_compute #(
    parameter DATA_WIDTH = 32,
    parameter FRAC_BITS  = 16
)(
    input  logic                                clk,
    input  logic                                rst_n,
    
    // The Current Physics State Vector: [x_0, x_1]
    input  logic signed [DATA_WIDTH-1:0]        state_x0_in,
    input  logic signed [DATA_WIDTH-1:0]        state_x1_in,
    
    // The Programmed Matrix Row Coefficients: [A_0, A_1]
    input  logic signed [DATA_WIDTH-1:0]        coeff_A0_in,
    input  logic signed [DATA_WIDTH-1:0]        coeff_A1_in,
    
    // The New Computed State for this row
    output logic signed [DATA_WIDTH-1:0]        state_out
);

    // Internal wires connecting the MAC outputs to the final Adder
    logic signed [DATA_WIDTH-1:0] mac0_out;
    logic signed [DATA_WIDTH-1:0] mac1_out;

    // -------------------------------------------------------------------------
    // Instantiate MAC 0: Computes (A_0 * x_0)
    // -------------------------------------------------------------------------
    spu_mac_cell #(
        .DATA_WIDTH(DATA_WIDTH),
        .FRAC_BITS(FRAC_BITS)
    ) mac_inst_0 (
        .clk        (clk),
        .rst_n      (rst_n),
        .state_in   (state_x0_in),
        .coeff_in   (coeff_A0_in),
        .accum_in   ('0),           // 0 because this is the start of the chain
        .accum_out  (mac0_out)
    );

    // -------------------------------------------------------------------------
    // Instantiate MAC 1: Computes (A_1 * x_1)
    // -------------------------------------------------------------------------
    spu_mac_cell #(
        .DATA_WIDTH(DATA_WIDTH),
        .FRAC_BITS(FRAC_BITS)
    ) mac_inst_1 (
        .clk        (clk),
        .rst_n      (rst_n),
        .state_in   (state_x1_in),
        .coeff_in   (coeff_A1_in),
        .accum_in   ('0),           // 0 because we will add them together below
        .accum_out  (mac1_out)
    );

    // -------------------------------------------------------------------------
    // Final Stage: Combinational Adder
    // Adds the parallel multiplications together to finalize the row instantly.
    // Critical path is short enough to safely hit 100MHz+ without an extra flop.
    // -------------------------------------------------------------------------
    assign state_out = mac0_out + mac1_out;

endmodule