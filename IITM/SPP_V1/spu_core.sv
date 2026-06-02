`timescale 1ns / 1ps

// =========================================================================
// Module: spu_core
// Description: The Top-Level Physics Engine. Instantiates the Row Compute 
// array and manages the hardware feedback loop to simulate time natively.
// =========================================================================

module spu_core #(
    parameter DATA_WIDTH = 32,
    parameter FRAC_BITS  = 16
)(
    input  logic                                clk,
    input  logic                                rst_n,
    
    // Control Signals
    input  logic                                load_enable, // High to load initial physics
    input  logic                                run_sim,     // High to start the physics loop
    
    // Initial State Variables (The starting position/velocity)
    input  logic signed [DATA_WIDTH-1:0]        init_x0,
    input  logic signed [DATA_WIDTH-1:0]        init_x1,
    
    // The Programmed Matrix A (The Laws of Physics)
    input  logic signed [DATA_WIDTH-1:0]        coeff_A00,
    input  logic signed [DATA_WIDTH-1:0]        coeff_A01,
    input  logic signed [DATA_WIDTH-1:0]        coeff_A10,
    input  logic signed [DATA_WIDTH-1:0]        coeff_A11,
    
    // Output: The Live Physics State
    output logic signed [DATA_WIDTH-1:0]        current_x0,
    output logic signed [DATA_WIDTH-1:0]        current_x1
);

    // -------------------------------------------------------------------------
    // The Memory Registers
    // -------------------------------------------------------------------------
    logic signed [DATA_WIDTH-1:0] state_x0_reg;
    logic signed [DATA_WIDTH-1:0] state_x1_reg;
    
    // Wires coming OUT of the math pipeline
    logic signed [DATA_WIDTH-1:0] next_x0_wire;
    logic signed [DATA_WIDTH-1:0] next_x1_wire;

    // Pipeline Synchronization Counter
    logic [1:0] pipe_cnt;

    // Connect the live registers to the output pins so we can observe them
    assign current_x0 = state_x0_reg;
    assign current_x1 = state_x1_reg;

    // -------------------------------------------------------------------------
    // Spatial Math Datapath (Instantiating TWO Row Computes in parallel)
    // -------------------------------------------------------------------------
    
    // Row 0 computes: x0_new = (A00 * x0) + (A01 * x1)
    spu_row_compute #(
        .DATA_WIDTH(DATA_WIDTH),
        .FRAC_BITS(FRAC_BITS)
    ) row0_inst (
        .clk        (clk),
        .rst_n      (rst_n),
        .state_x0_in(state_x0_reg),
        .state_x1_in(state_x1_reg),
        .coeff_A0_in(coeff_A00),
        .coeff_A1_in(coeff_A01),
        .state_out  (next_x0_wire)
    );

    // Row 1 computes: x1_new = (A10 * x0) + (A11 * x1)
    spu_row_compute #(
        .DATA_WIDTH(DATA_WIDTH),
        .FRAC_BITS(FRAC_BITS)
    ) row1_inst (
        .clk        (clk),
        .rst_n      (rst_n),
        .state_x0_in(state_x0_reg),
        .state_x1_in(state_x1_reg),
        .coeff_A0_in(coeff_A10),
        .coeff_A1_in(coeff_A11),
        .state_out  (next_x1_wire)
    );

    // -------------------------------------------------------------------------
    // The Control Unit (The Feedback Loop)
    // -------------------------------------------------------------------------
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state_x0_reg <= '0;
            state_x1_reg <= '0;
            pipe_cnt     <= '0;
        end 
        else if (load_enable) begin
            // Inject the initial physics coordinates into the chip's memory
            state_x0_reg <= init_x0;
            state_x1_reg <= init_x1;
            pipe_cnt     <= '0;
        end 
        else if (run_sim) begin
            // The 3-Cycle Pipeline Catcher
            if (pipe_cnt == 2'd2) begin
                // The math has reached the end of the pipeline. 
                // Snap it back to the input registers and reset the clock.
                state_x0_reg <= next_x0_wire;
                state_x1_reg <= next_x1_wire;
                pipe_cnt     <= 2'd0;
            end else begin
                // Wait for the math to propagate through the logic gates
                pipe_cnt <= pipe_cnt + 1'b1;
            end
        end
    end

endmodule