`timescale 1ns / 1ps

// =========================================================================
// Module: spu_mac_cell
// Description: The atomic Multiply-Accumulate block for the State-Space grid.
// Uses a 2-stage pipeline to maximize clock frequency. 
// =========================================================================

module spu_mac_cell #(
    // We use parameters so we can easily upgrade to 64-bit later
    parameter DATA_WIDTH = 32,
    parameter FRAC_BITS  = 16  // For fixed-point decimal scaling
)(
    input  logic                                clk,
    input  logic                                rst_n,      // Active-low synchronous reset
    
    // Data Inputs
    input  logic signed [DATA_WIDTH-1:0]        state_in,   // The current physics state (x[n])
    input  logic signed [DATA_WIDTH-1:0]        coeff_in,   // The programmed physics rule (A matrix)
    input  logic signed [DATA_WIDTH-1:0]        accum_in,   // Data flowing from the previous MAC
    
    // Data Output
    output logic signed [DATA_WIDTH-1:0]        accum_out   // Data flowing to the next MAC
);

    // Internal Pipeline Registers
    // A 64-bit wire to hold the massive un-truncated multiplication result
    logic signed [(2*DATA_WIDTH)-1:0] full_mult_result; 
    
    // A 32-bit register to hold the truncated result between Stage 1 and Stage 2
    logic signed [DATA_WIDTH-1:0]     pipeline_mult_reg; 

    // -------------------------------------------------------------------------
    // The Hardware Logic (Synchronous Pipeline)
    // -------------------------------------------------------------------------
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // If reset is pulled low, wipe the physical memory clean
            pipeline_mult_reg <= '0;
            accum_out         <= '0;
        end 
        else begin
            // STAGE 1: MULTIPLICATION
            // Multiply the state by the coefficient
            full_mult_result = state_in * coeff_in;
            
            // Shift and truncate back to 32-bit to preserve the decimal point placement
            pipeline_mult_reg <= full_mult_result[DATA_WIDTH + FRAC_BITS - 1 : FRAC_BITS];
            
            // STAGE 2: ACCUMULATION
            // Add the multiplied result to the data flowing down the pipeline
            accum_out <= accum_in + pipeline_mult_reg;
        end
    end

endmodule