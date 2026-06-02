`timescale 1ns / 1ps

// =========================================================================
// Module: spu_top
// Description: The Top-Level Hardware Wrapper. This is the final, complete 
// IP core. It wires the Brain (FSM), the Engine (Core), and the Tank (SRAM).
// =========================================================================

module spu_top #(
    parameter DATA_WIDTH = 32,
    parameter FRAC_BITS  = 16,
    parameter MAX_NODES  = 1024
)(
    input  logic        clk,
    input  logic        rst_n,
    input  logic        start_engine,
    
    // The Programmed Physics Rules (A Matrix)
    input  logic signed [DATA_WIDTH-1:0] coeff_A00,
    input  logic signed [DATA_WIDTH-1:0] coeff_A01,
    input  logic signed [DATA_WIDTH-1:0] coeff_A10,
    input  logic signed [DATA_WIDTH-1:0] coeff_A11,
    
    output logic        engine_done
);

    // -------------------------------------------------------------------------
    // Internal Wiring (The Traces on the Motherboard)
    // -------------------------------------------------------------------------
    // Wires between FSM and Core
    logic core_load_enable;
    logic core_run_sim;
    
    // Wires between FSM and Memory
    logic [15:0] mem_addr;
    logic        mem_write_en;
    logic        mem_read_en; // Not strictly needed for our simple SRAM, but good for future expansion
    
    // Wires between Memory and Core
    logic signed [DATA_WIDTH-1:0] sram_to_core_x0;
    logic signed [DATA_WIDTH-1:0] sram_to_core_x1;
    logic signed [DATA_WIDTH-1:0] core_to_sram_x0;
    logic signed [DATA_WIDTH-1:0] core_to_sram_x1;

    // -------------------------------------------------------------------------
    // 1. Instantiate the Brain (FSM)
    // -------------------------------------------------------------------------
    spu_streaming_fsm #(
        .MAX_NODES(MAX_NODES)
    ) brain_inst (
        .clk             (clk),
        .rst_n           (rst_n),
        .start_engine    (start_engine),
        .core_load_enable(core_load_enable),
        .core_run_sim    (core_run_sim),
        .mem_addr        (mem_addr),
        .mem_read_en     (mem_read_en),
        .mem_write_en    (mem_write_en),
        .engine_done     (engine_done)
    );

    // -------------------------------------------------------------------------
    // 2. Instantiate the Engine (Math Core)
    // -------------------------------------------------------------------------
    spu_core #(
        .DATA_WIDTH(DATA_WIDTH),
        .FRAC_BITS(FRAC_BITS)
    ) engine_inst (
        .clk        (clk),
        .rst_n      (rst_n),
        .load_enable(core_load_enable),
        .run_sim    (core_run_sim),
        .init_x0    (sram_to_core_x0),  // Fuel going IN
        .init_x1    (sram_to_core_x1),  // Fuel going IN
        .coeff_A00  (coeff_A00),
        .coeff_A01  (coeff_A01),
        .coeff_A10  (coeff_A10),
        .coeff_A11  (coeff_A11),
        .current_x0 (core_to_sram_x0),  // Exhaust going OUT
        .current_x1 (core_to_sram_x1)   // Exhaust going OUT
    );

    // -------------------------------------------------------------------------
    // 3. Instantiate the Tank (SRAM)
    // -------------------------------------------------------------------------
    spu_memory #(
        .DATA_WIDTH(DATA_WIDTH),
        .MAX_NODES(MAX_NODES),
        .ADDR_WIDTH(10)
    ) tank_inst (
        .clk    (clk),
        .we     (mem_write_en),
        .addr   (mem_addr[9:0]),
        .din_x0 (core_to_sram_x0),
        .din_x1 (core_to_sram_x1),
        .dout_x0(sram_to_core_x0),
        .dout_x1(sram_to_core_x1)
    );

endmodule