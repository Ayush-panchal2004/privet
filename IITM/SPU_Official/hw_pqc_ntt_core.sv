`timescale 1ns / 1ps

// =============================================================================
// Module:      hw_pqc_ntt_core
// Description: Multi-path NTT Pipelined Core.
//              Replaces the old MAC Systolic Array.
// =============================================================================

module hw_pqc_ntt_core #(
    parameter DATA_WIDTH = 16,
    parameter Q = 3329,
    parameter N = 256
)(
    input  logic                                  aclk,
    input  logic                                  aresetn,
    input  logic                                  enable,
    
    // 4 parallel elements per cycle to match AXI stream chunks (4x16 = 64 bits)
    input  logic signed [3:0][DATA_WIDTH-1:0]     data_in,
    input  logic signed [3:0][DATA_WIDTH-1:0]     twiddle_in,
    
    // We output 4 processed elements per cycle
    output logic signed [3:0][DATA_WIDTH-1:0]     data_out
);

    // Instantiate 2 parallel Butterfly units to process 4 elements per clock
    // BFU0 takes data_in[0] and data_in[1]
    // BFU1 takes data_in[2] and data_in[3]
    
    hw_pqc_ntt_butterfly #(.Q(Q)) bfu_0 (
        .aclk       (aclk),
        .aresetn    (aresetn),
        .enable     (enable),
        .a_in       (data_in[0]),
        .b_in       (data_in[1]),
        .twiddle_in (twiddle_in[0]),
        .a_out      (data_out[0]),
        .b_out      (data_out[1])
    );

    hw_pqc_ntt_butterfly #(.Q(Q)) bfu_1 (
        .aclk       (aclk),
        .aresetn    (aresetn),
        .enable     (enable),
        .a_in       (data_in[2]),
        .b_in       (data_in[3]),
        .twiddle_in (twiddle_in[2]),
        .a_out      (data_out[2]),
        .b_out      (data_out[3])
    );

endmodule
