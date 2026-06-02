# SPU V2 — Full Code Audit & Phase 5 Alignment Report
**Role:** Senior Hardware Verification Architect  
**Status:** Code Freeze ✅ | Phase 4 Complete ✅ | Phase 5: WE ARE HERE  
**Date:** 2026-05-11

---

## SECTION 1: ROADMAP ACKNOWLEDGEMENT

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Foundation & Baseline (Systolic core, AXI-Stream) | ✅ COMPLETE |
| 2 | AXI Master Serialization (Shadow register, output FSM) | ✅ COMPLETE |
| 3 | AXI4-Lite Control Plane (6 registers, IRQ, self-checking TB) | ✅ COMPLETE |
| 4 | Generic Synthesis — 29,524 cells, 0 errors, 92.5% compute density | ✅ COMPLETE |
| **5** | **IP Packaging & Documentation** | **🔴 WE ARE HERE** |
| 6 | Tape-Out Quality RTL / Formal Verification | ⏳ PENDING |

---

## SECTION 2: ARCHITECTURE UNDERSTANDING PROOF

### 2.1 Datapath — How Data Flows

```
Python Script → axi_stream_input.hex
         |
         ↓
[ AXI4-Stream Slave ]   (128-bit beats @ s_axis_tdata)
         |
         ↓ (ctrl_ip_enable = 1)
[ spu_v2_fsm ] ─── unpacks each 128-bit beat as:
         |          • Lower 64-bits  → 4× 16-bit data_in  [3:0]
         |          • Upper 64-bits  → 4× 16-bit coeff_in [3:0]
         |
         ↓ (core_enable = s_axis_tvalid & ctrl_ip_enable)
[ spu_v2_systolic_core ] ─── 4×4 MAC array
         |     • Each MAC: accum[i][j] += data_in[i] × coeff_in[j]
         |     • Data propagates LEFT→RIGHT across rows (data_pipe)
         |     • Coefficients propagate TOP→DOWN across columns (coeff_pipe)
         |     • All 16 accumulators are 32-bit (16-bit × 16-bit product)
         |
         | accum_out (1D flat vector, 1024 bits = 16×32-bit words)
         ↓
[ spu_v2_fsm — SNAPSHOT state ]
         |     • On beat_counter == BLOCK_SIZE-1: capture_trigger fires
         |     • Atomically copies accum_out → shadow_accum[4][4]
         |     • Prevents data tearing during serialization
         |
         ↓ TRANSMIT state
[ AXI4-Stream Master ] (4 × 128-bit beats out, row by row)
         |     • Each output beat: one full row (4× 32-bit accumulators)
         |     • TLAST asserted on beat index 3 (final row)
         |     • Backpressure-capable (m_axis_tready)
```

### 2.2 Control Plane — CPU ↔ IP Register Interface

```
CPU (testbench simulates CPU)
    ↕ AXI4-Lite (32-bit, 8-bit address)
[ spu_v2_ctrl ] — 6-register bank:

  0x00  CTRL       [2]=auto_trig_en  [1]=soft_reset  [0]=ip_enable
  0x04  STATUS     [2]=done_latch    [1]=busy         [0]=idle    (R/O)
  0x08  BLOCK_SIZE [15:0] = beats per compute block (default=100)
  0x0C  INTR_EN    [0]=enable done interrupt
  0x10  INTR_CLR   [0]=write 1 to clear IRQ            (W/O)
  0x14  BEAT_COUNT [31:0] total beats processed         (R/O)
        |
        ↓ ctrl_* signals
[ spu_v2_fsm ] reads these control signals every cycle
        |
        ↑ status_idle / status_busy / status_done / beat_count
[ spu_v2_ctrl ] exposes these on STATUS / BEAT_COUNT registers
        |
        ↓ irq_pending → irq pin → CPU interrupt line
```

### 2.3 The Flattened 1D Array Workaround — Fully Understood

**The Problem:** Icarus Verilog has a longstanding bug where it cannot handle
multi-dimensional packed arrays as module ports (e.g., `[N-1:0][W-1:0] accum_out`
passed across module boundaries fails at elaboration).

**The Solution — Three-Layer Strategy:**

| Layer | Location | Type | Purpose |
|-------|----------|------|---------|
| Internal storage | `systolic_core` | `logic signed [31:0] accum_internal[4][4]` | Unpacked 2D — works fine inside a module |
| Output port | `systolic_core` | `logic [1023:0] accum_out` | Flat 1D — synthesis & sim compatible |
| Pack logic | `systolic_core` | `genvar` loop | `accum_out[(r*4+c)*32 +: 32] = accum_internal[r][c]` |
| Unpack logic | `spu_v2_fsm` | `always_ff SNAPSHOT` | `shadow_accum[r][c] <= accum_in[(r*4+c)*32 +: 32]` |

**Addressing formula (critical to remember):**  
Element `[row][col]` lives at bit offset `(row × ARRAY_SIZE + col) × ACCUM_W`  
For 4×4, 32-bit: element [2][3] → bits `[352 +: 32]` = `[383:352]`

### 2.4 FSM State Machine — Three States

```
      RESET
        |
        ↓
      IDLE ←──────────────────────────────┐
        |                                  |
        | capture_trigger fires            |
        | (beat_counter == BLOCK_SIZE-1    |
        |  AND auto_trig_en=1)             |
        ↓                                  |
    SNAPSHOT (1 cycle)                     |
        | • Copies accum_out → shadow      |
        | • Asserts m_axis_tvalid          |
        ↓                                  |
    TRANSMIT                               |
        | • Streams 4 beats (rows 0–3)     |
        | • serialize_idx counts 0→3       |
        | • TLAST on last beat             |
        | • Backpressure via m_axis_tready |
        | • status_done=1 on last beat     |
        └───────────────────────────────── ┘
```

### 2.5 Synchronization & AXI Compliance Audit

#### AXI4-Stream Slave (Input)
| Requirement | Implementation | Status |
|-------------|----------------|--------|
| TREADY driven by slave | `s_axis_tready = ctrl_ip_enable` | ✅ |
| Data consumed only when TVALID & TREADY | `core_enable = s_axis_tvalid & ctrl_ip_enable` | ✅ |
| Beat counter increments on valid handshake | `beat_counter_reg += 1` when both asserted | ✅ |
| TLAST handled (manual trigger path) | `manual_trigger = !auto_trig_en & tvalid & tready & tlast` | ✅ |

> [!WARNING]
> **TREADY always = ip_enable** means backpressure on the input side is coarse-grained — if the CPU clears `ip_enable` mid-stream, `TREADY` will deassert mid-packet. This is acceptable for the current use case (CPU controls timing) but worth documenting in the datasheet as a design constraint.

#### AXI4-Stream Master (Output)
| Requirement | Implementation | Status |
|-------------|----------------|--------|
| TVALID driven by FSM, not combinatorial | Registered in `always_ff` | ✅ |
| TVALID not deasserted without TREADY handshake | FSM holds `tvalid=1` until `tready & tvalid` in TRANSMIT | ✅ |
| TLAST on final beat | `tlast = 1` when `serialize_idx == ARRAY_SIZE-1` | ✅ |
| Data stable while TVALID=1 | `m_axis_tdata` is combinatorial from `shadow_accum` (stable) | ✅ |

#### AXI4-Lite (Control Plane)
| Requirement | Implementation | Status |
|-------------|----------------|--------|
| AWREADY always high (single-register bank) | `assign s_axi_awready = 1'b1` | ✅ |
| WREADY always high | `assign s_axi_wready = 1'b1` | ✅ |
| Write response (BVALID/BREADY handshake) | Properly registered, cleared on `bvalid & bready` | ✅ |
| ARREADY always high, RVALID = ARVALID | Combinatorial read path — zero latency | ✅ |
| RRESP = OKAY (2'b00) | `assign s_axi_rresp = 2'b00` | ✅ |
| BRESP = OKAY (2'b00) | `assign s_axi_bresp = 2'b00` | ✅ |
| Write address and data channels simultaneously accepted | `do_write_pulse = awvalid & wvalid` | ✅ |

> [!NOTE]
> The AXI4-Lite implementation uses a "simultaneous AW+W" shortcut (both channels accepted at the same time). This is a valid simplification for register-mapped peripheral IPs but deviates from full AXI4-Lite spec which allows AW and W to arrive in any order. Document this in the datasheet.

---

## SECTION 3: MISSING ELEMENTS FOR TOP-TIER IITM SUBMISSION

### 3.1 Critical Gaps (Must Fix / Add)

| # | Gap | Why It Matters |
|---|-----|----------------|
| 1 | **No formal register map document** | Any hardware IP without a register map is incomplete by industry standard |
| 2 | **No IP-XACT / block diagram** | IIT Madras reviewers expect visual proof of architecture |
| 3 | **No datasheet** | Without a datasheet, the IP has no professional deliverable |
| 4 | **`spu_v2_data_gen.py` undocumented** | The software side of the pipeline is uncommented |
| 5 | **Testbench passes but has hardcoded expected values** | No explanation of how expected[0..15] were derived |
| 6 | **No README / project summary** | The first thing any evaluator sees is missing |
| 7 | **No waveform screenshots in documentation** | VCD exists but not referenced in any report |
| 8 | **Synthesis report is excellent but not linked to block diagram** | Visual + quantitative proof together would be more powerful |

### 3.2 Minor Code Quality Gaps (Non-blocking, but should be noted)

| # | Observation | Risk Level |
|---|-------------|------------|
| A | `ctrl_intr_en` is passed to `ctrl` but never wired to `fsm` in `top` | ⚠️ Low — IRQ path works correctly but the signal is redundant in the port list |
| B | `status_done` clears after 1 cycle (edge pulse) — `done_latch` in ctrl is correct | ✅ Handled correctly |
| C | `INTR_CLR` (0x10) is not readable — reads return 0xDEADBEEF | ℹ️ By design, but document it |
| D | `serialize_idx` is `logic [2:0]` but only counts to 3 — 3 bits needed, correct | ✅ |
| E | No overflow protection on `beat_counter_reg` — wraps at 2^32 | ℹ️ Acceptable for academic design, document limit |

---

## SECTION 4: PHASE 5 DELIVERABLES PLAN

### What You Need to Create

---

### 📄 Deliverable 1: IP Datasheet (Priority: CRITICAL)
**File:** `SPU_V2_Datasheet.pdf` (or `.md` → convert)  
**Contents:**
- Product overview (what problem it solves, key features)
- Block diagram (top-level + internal hierarchy)
- Interface summary table (all AXI signals with direction/width)
- Register map table (address, name, field descriptions, R/W/R/O)
- Timing diagrams (write transaction, read transaction, streaming flow)
- Programming model (step-by-step: how to configure and trigger)
- Performance specifications (latency, throughput, max frequency estimate)
- Synthesis results table (cells, FFs, area breakdown by module)
- Limitations and known design constraints

---

### 📊 Deliverable 2: Register Map (Priority: CRITICAL)
**File:** `SPU_V2_Register_Map.md` or table in datasheet  
**Must document all 6 registers with:**
- Offset, Name, Access type (R/W/R-O/W-O)
- Bit field breakdown with reset values
- Functional description per field
- Side effects (e.g., writing INTR_CLR clears irq_pending)

---

### 🖼️ Deliverable 3: Block Diagrams (Priority: HIGH)
**Files:** PNG/SVG diagrams  
**Required:**
1. **Top-level block diagram** — all 4 AXI interfaces + IRQ, with sub-modules labeled
2. **Internal datapath diagram** — shows the 4×4 systolic array MAC flow
3. **FSM state diagram** — IDLE → SNAPSHOT → TRANSMIT with transition conditions
4. **Timing diagram** — AXI4-Stream input beats → trigger → output beats

---

### 📋 Deliverable 4: Project README (Priority: HIGH)
**File:** `README.md`  
**Contents:**
- Project title + one-paragraph abstract
- Directory structure and file descriptions
- How to run simulation (exact iverilog commands)
- How to run synthesis (yosys command)
- Expected outputs (what PASS messages look like)
- Phase completion table with key metrics
- Author / institution / date

---

### 🔬 Deliverable 5: Verification Report (Priority: MEDIUM)
**File:** `SPU_V2_Verification_Report.md`  
**Contents:**
- Test plan (what was tested and why)
- Testbench architecture explanation
- Table of all 8 test steps with pass/fail
- Waveform screenshot (from spu_v2_sim.vcd)
- Hardware vs Python baseline comparison table
- How expected[0..15] values were calculated

---

### 🧮 Deliverable 6: Performance Analysis (Priority: MEDIUM)
**File:** `SPU_V2_Performance_Analysis.md`  
**Contents:**
- Throughput calculation (beats/sec at target clock)
- Latency: time from first beat to IRQ
- Efficiency metric: useful compute per control overhead cycle
- Scalability projection table (4×4 vs 8×8 vs 16×16)
- Comparison vs software baseline (Python timing from `spu_v2_data_gen.py`)

---

### 📦 Deliverable 7: IP Package Manifest (Priority: LOW)
**File:** `IP_Package_Manifest.md`  
**Contents:**
- File list with checksums (MD5/SHA1)
- Tool versions (Icarus Verilog, Yosys versions)
- Dependency list
- License declaration

---

## SECTION 5: RECOMMENDED EXECUTION ORDER FOR PHASE 5

```
Week 1:  README.md + Register Map (2-3 hours)
Week 1:  Block Diagrams — draw.io or similar (3-4 hours)
Week 2:  IP Datasheet — compile everything above (4-5 hours)
Week 2:  Verification Report — include waveform screenshots (2-3 hours)
Week 3:  Performance Analysis (2 hours)
Week 3:  Final review + IP Package Manifest (1 hour)
```

**Total estimated effort: ~15-18 hours of documentation work**

---

## SUMMARY

The SPU V2 RTL is **architecturally sound, protocol-compliant, and synthesizable**. The code is in a valid Code Freeze state. The only gap between current state and a **top-tier IIT Madras BS Electronic Systems submission** is documentation. The hardware has already proven itself — now it needs to speak for itself on paper.

The most impactful single action is creating the **IP Datasheet**, as it consolidates all other deliverables and is what an industry reviewer would look at first.
