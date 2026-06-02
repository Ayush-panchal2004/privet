`timescale 1ns / 1ps

// =============================================================================
// Module:      hw_pqc_top
// Description: Top-level AXI4-Stream wrapper for the SPU_PQC_Core.
//              Ingests ML-KEM polynomial chunks and twiddle factors via AXI.
// =============================================================================

module hw_pqc_top #(
    parameter int AXI_DATA_WIDTH = 128,
    parameter int PQC_DATA_WIDTH = 16,
    parameter int Q = 3329
) (
    input  logic                        aclk,
    input  logic                        aresetn,

    // =========================================================================
    // AXI4-Stream Slave Interface (High-bandwidth Data IN)
    // =========================================================================
    input  logic [AXI_DATA_WIDTH-1:0]   s_axis_tdata,
    input  logic                        s_axis_tvalid,
    output logic                        s_axis_tready,
    input  logic                        s_axis_tlast,

    // =========================================================================
    // AXI4-Stream Master Interface (High-bandwidth Results OUT)
    // =========================================================================
    output logic [AXI_DATA_WIDTH-1:0]   m_axis_tdata,
    output logic                        m_axis_tvalid,
    input  logic                        m_axis_tready,
    output logic                        m_axis_tlast
);

    // -------------------------------------------------------------------------
    // Internal Signals
    // -------------------------------------------------------------------------
    logic signed [3:0][PQC_DATA_WIDTH-1:0] core_data_in;
    logic signed [3:0][PQC_DATA_WIDTH-1:0] core_twiddle_in;
    logic signed [3:0][PQC_DATA_WIDTH-1:0] core_data_out;
    
    logic core_enable;
    
    // We are always ready to receive if the master is ready to accept,
    // establish a continuous streaming pipeline.
    assign s_axis_tready = m_axis_tready;
    assign core_enable   = m_axis_tready;

    // -------------------------------------------------------------------------
    // Unpacking AXI-Stream Data (128-bit -> 4x16 twiddle + 4x16 data)
    // -------------------------------------------------------------------------
    // Lower 64 bits = 4 Data Coefficients
    assign core_data_in[0] = s_axis_tdata[15:0];
    assign core_data_in[1] = s_axis_tdata[31:16];
    assign core_data_in[2] = s_axis_tdata[47:32];
    assign core_data_in[3] = s_axis_tdata[63:48];
    
    // Upper 64 bits = 4 Twiddle Factors
    assign core_twiddle_in[0] = s_axis_tdata[79:64];
    assign pipeline_twiddle_1 = s_axis_tdata[95:80];
    assign core_twiddle_in[1] = s_axis_tdata[95:80];
    assign core_twiddle_in[2] = s_axis_tdata[111:96];
    assign core_twiddle_in[3] = s_axis_tdata[127:112];

    // -------------------------------------------------------------------------
    // Instantiate PQC NTT Core
    // -------------------------------------------------------------------------
    hw_pqc_ntt_core #(
        .DATA_WIDTH(PQC_DATA_WIDTH),
        .Q(Q)
    ) ntt_core (
        .aclk       (aclk),
        .aresetn    (aresetn),
        .enable     (core_enable),
        .data_in    (core_data_in),
        .twiddle_in (core_twiddle_in),
        .data_out   (core_data_out)
    );

    // -------------------------------------------------------------------------
    // Packing AXI-Stream Master Data & Control Signals
    // -------------------------------------------------------------------------
    // We delay the tvalid and tlast signals by 3 clock cycles to match the 
    // 3-cycle pipeline delay inside the hw_pqc_ntt_butterfly module.
    logic [2:0] tvalid_shift;
    logic [2:0] tlast_shift;
    
    always_ff @(posedge aclk) begin
        if (!aresetn) begin
            tvalid_shift <= '0;
            tlast_shift  <= '0;
        end else if (m_axis_tready) begin
            tvalid_shift <= {tvalid_shift[1:0], s_axis_tvalid};
            tlast_shift  <= {tlast_shift[1:0],  s_axis_tlast};
        end
    end
    
    assign m_axis_tvalid = tvalid_shift[2];
    assign m_axis_tlast  = tlast_shift[2];
    
    // Pack the 4 output coefficients into the lower 64 bits of the 128-bit master stream.
    // Upper 64 bits are padded with zero.
    assign m_axis_tdata[15:0]   = core_data_out[0];
    assign m_axis_tdata[31:16]  = core_data_out[1];
    assign m_axis_tdata[47:32]  = core_data_out[2];
    assign m_axis_tdata[63:48]  = core_data_out[3];
    assign m_axis_tdata[127:64] = '0;

endmodule
