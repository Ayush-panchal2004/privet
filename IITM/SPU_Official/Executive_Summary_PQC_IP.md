# EXECUTIVE SUMMARY: SPU_PQC_CORE IP
**Date:** May 2026
**Confidentiality:** Internal Co-Founder Document
**Objective:** Maximum Market Capture & Profitability in the Post-Quantum Cryptography (PQC) Hardware Sector.

---

## 1. THE PRODUCT (What the thing is)
We are building the **SPU_PQC_Core**: a standalone, AXI-Stream compatible **Number Theoretic Transform (NTT) Hardware Accelerator IP**. 
*   **The Math:** It accelerates Lattice-based polynomial multiplication over finite fields.
*   **The Application:** It acts as the hardware engine for the newly finalized (August 2024) NIST ML-KEM/Kyber encryption standard.
*   **The Value Proposition:** Software implementations of PQC on standard CPUs cause massive latency (30% slower web handshakes). Our IP offloads this to silicon, making quantum-safe encryption instant.

## 2. COMPETITIVE LANDSCAPE (What others are doing)
*   **ARM / AMD / Intel:** They are slowly adding PQC-specific instructions to their next-generation CPU architectures. However, CPU instructions are still too slow for high-throughput telecom (5G/6G) or data center firewalls.
*   **Google / Cloudflare:** They are rolling out PQC in software (Chrome/Cloudflare Edge) and publicly complaining about the latency and CPU tax.
*   **Startups (e.g., QNu Labs, PQShield):** Scrambling to build hardware IPs, but the market is highly fragmented. 
*   **The Opportunity:** There is a severe lack of robust, easily integrable, off-the-shelf AXI4 PQC IPs for FPGAs and custom ASICs. The window to establish dominance is open *now*.

## 3. STRATEGIC ANALYSIS (Pros & Cons)

### PROS (The Upside)
1.  **First-Mover Advantage:** The NIST standards are brand new. The market is a land grab. If we hit the market fast, we become the defacto IP.
2.  **High Profit Margins:** Hardware security IP licenses command premium pricing (royalties + upfront licensing fees). 
3.  **Government Backing:** IIT Madras is the National Hub for Quantum Communication (backed by ₹6,000 Cr NQM budget). We have a direct pipeline to zero-equity funding, free EDA tools, and military/defense contracts (DRDO).
4.  **No AI Competition:** We aren't fighting NVIDIA's trillion-dollar AI budget. We are fighting in a niche, high-math digital logic sector.

### CONS (The Risks)
1.  **Mathematical Complexity:** NTT and modular arithmetic are difficult to verify. A single mathematical bug renders the IP useless for security.
2.  **Time-to-Market (TTM):** Hardware development is inherently slower than software. If we delay, larger players (like Synopsys or ARM) will release standard IPs and eat our market share.
3.  **Verification Bottleneck:** Proving the hardware exactly matches the NIST ML-KEM standard requires rigorous testbenches.

## 4. EXECUTION ROADMAP (What we are supposed to do)
To win, we must move faster than the competition. We will operate in aggressive two-week sprints.

*   **Phase 1: The Golden Reference (Days 1-3)**
    *   *Action:* Write a Python baseline that performs the exact NTT mathematical operations required by ML-KEM. We need this to generate our test vectors.
*   **Phase 2: The RTL Core (Days 4-10)**
    *   *Action:* Discard the old MAC array. Write the SystemVerilog for the Modular Multipliers and the Butterfly Network (the heart of the NTT).
*   **Phase 3: Integration & Simulation (Days 11-14)**
    *   *Action:* Wrap the NTT core in the AXI4-Stream interface. Run the Python test vectors through the RTL simulation to prove 100% mathematical accuracy.
*   **Phase 4: Pitch & Profit (Day 15+)**
    *   *Action:* Take the simulated waveforms to the IITM Incubation Cell and C-DOT Samgnya Hub. Secure funding, EDA tool access, and a physical FPGA (Virtex UltraScale+) to prototype the IP. Lock down the patent.

---
*Signed,*
*The Executive Team*
