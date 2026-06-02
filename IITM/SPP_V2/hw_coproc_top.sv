`timescale 1ns / 1ps

// =============================================================================
// Module:      hw_coproc_top
// Project:     Simulation Processing Unit V2 — SPU-V2
// Description: Top-level AXI4-Stream + AXI4-Lite wrapper.
//
//   Interface Summary:
//     - AXI4-Stream Slave  : High-bandwidth data input (sensor/math data)
//     - AXI4-Stream Master : High-bandwidth result output (accumulation matrix)
//     - AXI4-Lite Slave    : Low-bandwidth CPU control plane (registers)
//     - IRQ                : Interrupt to CPU when result packet is ready
//
//   Internal Hierarchy:
//     hw_coproc_ctrl         → AXI4-Lite register bank & interrupt controller
//     hw_coproc_fsm          → Streaming engine, beat counter, serialization FSM
//     hw_coproc_systolic_core→ N×N MAC array (the mathematical compute engine)
// =============================================================================

module hw_coproc_top #(
    parameter int DATA_WIDTH  = 128,  // AXI4-Stream data width (bits)
    parameter int ARRAY_SIZE  = 4,    // Systolic array dimension (NxN)
    parameter int AXIL_AWIDTH = 8     // AXI4-Lite address width
) (
    input  logic                        aclk,
    input  logic                        aresetn,

    // =========================================================================
    // AXI4-Stream Slave Interface (High-bandwidth Data IN)
    // =========================================================================
    input  logic [DATA_WIDTH-1:0]       s_axis_tdata,
    input  logic                        s_axis_tvalid,
    output logic                        s_axis_tready,
    input  logic                        s_axis_tlast,

    // =========================================================================
    // AXI4-Stream Master Interface (High-bandwidth Results OUT)
    // =========================================================================
    output logic [DATA_WIDTH-1:0]       m_axis_tdata,
    output logic                        m_axis_tvalid,
    input  logic                        m_axis_tready,
    output logic                        m_axis_tlast,

    // =========================================================================
    // AXI4-Lite Slave Interface (Low-bandwidth CPU Control Plane)
    // =========================================================================
    input  logic [AXIL_AWIDTH-1:0]     s_axi_awaddr,
    input  logic                        s_axi_awvalid,
    output logic                        s_axi_awready,

    input  logic [31:0]                 s_axi_wdata,
    input  logic [3:0]                  s_axi_wstrb,
    input  logic                        s_axi_wvalid,
    output logic                        s_axi_wready,

    output logic [1:0]                  s_axi_bresp,
    output logic                        s_axi_bvalid,
    input  logic                        s_axi_bready,

    input  logic [AXIL_AWIDTH-1:0]     s_axi_araddr,
    input  logic                        s_axi_arvalid,
    output logic                        s_axi_arready,

    output logic [31:0]                 s_axi_rdata,
    output logic [1:0]                  s_axi_rresp,
    output logic                        s_axi_rvalid,
    input  logic                        s_axi_rready,

    // =========================================================================
    // Interrupt Output (Level-high, cleared by writing INTR_CLR register)
    // =========================================================================
    output logic                        irq
);

    // =========================================================================
    // Internal Parameters & Wires
    // =========================================================================
    localparam CORE_ELEM_WIDTH = (DATA_WIDTH / 2) / ARRAY_SIZE;

    // Control plane signals (ctrl → fsm)
    logic        ctrl_ip_enable;
    logic        ctrl_soft_reset;
    logic        ctrl_auto_trig_en;
    logic [15:0] ctrl_block_size;
    logic        ctrl_intr_en;

    // Status signals (fsm → ctrl)
    logic        status_idle;
    logic        status_busy;
    logic        status_done;
    logic [31:0] beat_count;

    // Data path wires (fsm ↔ core) — packed for Yosys compatibility
    logic                                                        core_enable;
    wire signed [ARRAY_SIZE-1:0][CORE_ELEM_WIDTH-1:0]           core_data_in;
    wire signed [ARRAY_SIZE-1:0][CORE_ELEM_WIDTH-1:0]           core_coeff_in;
    wire [ARRAY_SIZE*ARRAY_SIZE*(2*CORE_ELEM_WIDTH)-1:0] accum_out;
    // =========================================================================
    // AXI4-Lite Control Plane
    // =========================================================================
    hw_coproc_ctrl #(
        .ADDR_WIDTH (AXIL_AWIDTH),
        .DATA_WIDTH (32)
    ) ctrl_plane (
        .aclk           (aclk),
        .aresetn        (aresetn),

        // AXI4-Lite Slave
        .s_axi_awaddr   (s_axi_awaddr),
        .s_axi_awvalid  (s_axi_awvalid),
        .s_axi_awready  (s_axi_awready),
        .s_axi_wdata    (s_axi_wdata),
        .s_axi_wstrb    (s_axi_wstrb),
        .s_axi_wvalid   (s_axi_wvalid),
        .s_axi_wready   (s_axi_wready),
        .s_axi_bresp    (s_axi_bresp),
        .s_axi_bvalid   (s_axi_bvalid),
        .s_axi_bready   (s_axi_bready),
        .s_axi_araddr   (s_axi_araddr),
        .s_axi_arvalid  (s_axi_arvalid),
        .s_axi_arready  (s_axi_arready),
        .s_axi_rdata    (s_axi_rdata),
        .s_axi_rresp    (s_axi_rresp),
        .s_axi_rvalid   (s_axi_rvalid),
        .s_axi_rready   (s_axi_rready),

        // Control outputs
        .ctrl_ip_enable    (ctrl_ip_enable),
        .ctrl_soft_reset   (ctrl_soft_reset),
        .ctrl_auto_trig_en (ctrl_auto_trig_en),
        .ctrl_block_size   (ctrl_block_size),
        .ctrl_intr_en      (ctrl_intr_en),

        // Status inputs
        .status_idle    (status_idle),
        .status_busy    (status_busy),
        .status_done    (status_done),
        .beat_count     (beat_count),

        // Interrupt
        .irq            (irq)
    );

    // =========================================================================
    // Streaming Engine & Serialization FSM
    // =========================================================================
    hw_coproc_fsm #(
        .DATA_WIDTH (DATA_WIDTH),
        .ARRAY_SIZE (ARRAY_SIZE)
    ) streaming_engine (
        .aclk               (aclk),
        .aresetn            (aresetn),

        // AXI4-Stream Slave
        .s_axis_tdata       (s_axis_tdata),
        .s_axis_tvalid      (s_axis_tvalid),
        .s_axis_tready      (s_axis_tready),
        .s_axis_tlast       (s_axis_tlast),

        // AXI4-Stream Master
        .m_axis_tdata       (m_axis_tdata),
        .m_axis_tvalid      (m_axis_tvalid),
        .m_axis_tready      (m_axis_tready),
        .m_axis_tlast       (m_axis_tlast),

        // Systolic core
        .core_enable        (core_enable),
        .core_data_in       (core_data_in),
        .core_coeff_in      (core_coeff_in),
        .accum_in           (accum_out),

        // Control plane
        .ctrl_ip_enable     (ctrl_ip_enable),
        .ctrl_soft_reset    (ctrl_soft_reset),
        .ctrl_auto_trig_en  (ctrl_auto_trig_en),
        .ctrl_block_size    (ctrl_block_size),

        // Status plane
        .status_idle        (status_idle),
        .status_busy        (status_busy),
        .status_done        (status_done),
        .beat_count         (beat_count)
    );

    // =========================================================================
    // Systolic MAC Array (Mathematical Compute Engine)
    // =========================================================================
    hw_coproc_systolic_core #(
        .DATA_WIDTH (CORE_ELEM_WIDTH),
        .ARRAY_SIZE (ARRAY_SIZE)
    ) math_core (
        .aclk       (aclk),
        .aresetn    (aresetn),
        .enable     (core_enable),
        .data_in    (core_data_in),
        .coeff_in   (core_coeff_in),
        .accum_out  (accum_out)
    );

endmodule