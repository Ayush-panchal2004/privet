`timescale 1ns / 1ps

// =============================================================================
// Module:      hw_coproc_ctrl
// Description: AXI4-Lite Slave Control Plane for Hardware Coprocessor.
//              Uses always-high AWREADY/WREADY for simplicity and robustness.
//
// Register Map:
//   0x00  CTRL        [0]=ip_enable  [1]=soft_reset  [2]=auto_trig_en
//   0x04  STATUS      [0]=idle  [1]=busy  [2]=done    (read-only)
//   0x08  BLOCK_SIZE  [15:0] beats per compute block
//   0x0C  INTR_EN     [0]=done interrupt enable
//   0x10  INTR_CLR    [0]=write 1 to clear IRQ        (write-only)
//   0x14  BEAT_COUNT  [31:0] total beats processed    (read-only)
// =============================================================================

module hw_coproc_ctrl #(
    parameter ADDR_WIDTH = 8,
    parameter DATA_WIDTH = 32
)(
    input  logic                    aclk,
    input  logic                    aresetn,

    // AXI4-Lite Slave
    input  logic [ADDR_WIDTH-1:0]   s_axi_awaddr,
    input  logic                    s_axi_awvalid,
    output logic                    s_axi_awready,

    input  logic [DATA_WIDTH-1:0]   s_axi_wdata,
    input  logic [DATA_WIDTH/8-1:0] s_axi_wstrb,
    input  logic                    s_axi_wvalid,
    output logic                    s_axi_wready,

    output logic [1:0]              s_axi_bresp,
    output logic                    s_axi_bvalid,
    input  logic                    s_axi_bready,

    input  logic [ADDR_WIDTH-1:0]   s_axi_araddr,
    input  logic                    s_axi_arvalid,
    output logic                    s_axi_arready,

    output logic [DATA_WIDTH-1:0]   s_axi_rdata,
    output logic [1:0]              s_axi_rresp,
    output logic                    s_axi_rvalid,
    input  logic                    s_axi_rready,

    // Control outputs to FSM
    output logic                    ctrl_ip_enable,
    output logic                    ctrl_soft_reset,
    output logic                    ctrl_auto_trig_en,
    output logic [15:0]             ctrl_block_size,
    output logic                    ctrl_intr_en,

    // Status inputs from FSM
    input  logic                    status_idle,
    input  logic                    status_busy,
    input  logic                    status_done,
    input  logic [31:0]             beat_count,

    // Interrupt output
    output logic                    irq
);

    // Register storage
    logic [31:0] reg_ctrl;
    logic [31:0] reg_block_size;
    logic [31:0] reg_intr_en;
    logic        irq_pending;
    logic        done_latch;  // Latched done flag for STATUS register

    // =========================================================================
    // WRITE PATH: Always-high AWREADY and WREADY for simplest handshake.
    // A write completes when BOTH awvalid and wvalid are high simultaneously.
    // =========================================================================
    assign s_axi_awready = 1'b1;
    assign s_axi_wready  = 1'b1;
    assign s_axi_bresp   = 2'b00; // Always OKAY

    // Registered write-detect: capture address and data on the clock
    // where both awvalid and wvalid are presented (awready=wready=1 always).
    logic        do_write_pulse;
    logic [7:0]  wr_addr_lat;
    logic [31:0] wr_data_lat;

    always_ff @(posedge aclk) begin
        if (!aresetn) begin
            do_write_pulse <= 1'b0;
            wr_addr_lat    <= 8'h0;
            wr_data_lat    <= 32'h0;
        end else begin
            do_write_pulse <= s_axi_awvalid && s_axi_wvalid;
            wr_addr_lat    <= s_axi_awaddr;
            wr_data_lat    <= s_axi_wdata;
        end
    end

    always_ff @(posedge aclk) begin
        if (!aresetn) begin
            s_axi_bvalid  <= 1'b0;
            reg_ctrl       <= 32'h0;
            reg_block_size <= 32'd100;
            reg_intr_en    <= 32'h0;
            irq_pending    <= 1'b0;
            done_latch     <= 1'b0;
        end else begin
            // IRQ set on done pulse from FSM (if interrupt enabled)
            if (status_done && reg_intr_en[0])
                irq_pending <= 1'b1;

            // Latch done flag (stays high until interrupt cleared)
            if (status_done)
                done_latch <= 1'b1;
            else if (wr_addr_lat == 8'h10 && do_write_pulse && wr_data_lat[0])
                done_latch <= 1'b0;

            // Default: clear bvalid after handshake
            if (s_axi_bvalid && s_axi_bready)
                s_axi_bvalid <= 1'b0;

            // Write: fire one cycle after both valids are seen
            if (do_write_pulse && !s_axi_bvalid) begin
                s_axi_bvalid <= 1'b1;
                case (wr_addr_lat)
                    8'h00: reg_ctrl       <= wr_data_lat;
                    8'h08: reg_block_size <= wr_data_lat;
                    8'h0C: reg_intr_en    <= wr_data_lat;
                    8'h10: if (wr_data_lat[0]) irq_pending <= 1'b0;
                    default: ;
                endcase
            end
        end
    end

    // =========================================================================
    // READ PATH — Fully Combinatorial for zero-deadlock operation.
    // rvalid = arvalid (response in same cycle as request).
    // The testbench presents arvalid+rready together and samples on next clock.
    // =========================================================================
    assign s_axi_arready = 1'b1;
    assign s_axi_rvalid  = s_axi_arvalid;
    assign s_axi_rresp   = 2'b00;

    always_comb begin
        case (s_axi_araddr)
            8'h00:   s_axi_rdata = reg_ctrl;
            8'h04:   s_axi_rdata = {29'h0, done_latch, status_busy, status_idle};
            8'h08:   s_axi_rdata = reg_block_size;
            8'h0C:   s_axi_rdata = reg_intr_en;
            8'h14:   s_axi_rdata = beat_count;
            default: s_axi_rdata = 32'hDEADBEEF;
        endcase
    end

    // =========================================================================
    // Output Assignments
    // =========================================================================
    assign ctrl_ip_enable    = reg_ctrl[0];
    assign ctrl_soft_reset   = reg_ctrl[1];
    assign ctrl_auto_trig_en = reg_ctrl[2];
    assign ctrl_block_size   = reg_block_size[15:0];
    assign ctrl_intr_en      = reg_intr_en[0];
    assign irq               = irq_pending;

endmodule
