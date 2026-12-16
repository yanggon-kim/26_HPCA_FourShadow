# FourShadow (ISPASS 2027): outline
Synced with: the commit that merges the Motivation's load and register-read paragraphs into "Register budget" and states thread-level
compute and the 32-register limit in the Introduction (ISPASS, 2026-12-14); captured: every section
(abstract, I–VIII; Section V captured in the V-G removal commit, before its structural change).
Check: `main.tex` inputs files relative to the repo root, so run the check on a copy of `main.tex` placed at the repo root
(e.g. in a scratch copy of the repo): `python3 <skill-dir>/scripts/check_outline.py outline.md main_check.tex`.

## Abstract  (hpca2027-latex-template/0_abstract.tex)
Rules (user via main, 2026-11-29): no Q1, no NVIDIA comparison, no TMEM, no "white-box counterpart"; keep the problem move; findings
stated without numbers beyond 16 threads and issue width four; simple and direct. 2026-11-29 (second pass): follow the six-paragraph
Introduction's arc and names; ≤ 80 % of the previous length (233 → 184 texcount words); no V100 → B200 history; two result numbers.
Terms (co-worker proofreading, user-approved 2026-12-12): the abstract defines "warp-level and warp-group matrix multiply-accumulate (WMMA and
WGMMA)", the Introduction defines both again in intro-gemm; every later use says WMMA / WGMMA (headings and table heads may keep the spelled-out form).
No edit may raise a paragraph's word count (offset in the same paragraph).

- **[abstract]** (one paragraph)
  - Message: GEMM is the core of deep learning and GPUs run it on tensor cores; the open Vortex GPGPU can be changed and measured at every layer, but its SIMT core does one MAC per lane per instruction (21 % of the tuned GEMM kernel's instructions perform no MAC); prior Vortex tensor cores neither start from this bottleneck nor are complete; FourShadow implements WMMA, WGMMA and 2:4 sparsity on both in RTL and SimX with threads per warp, issue width and accumulators as build parameters; its sweeps find 16 threads best, issue width four the practical optimum, 2:4 sparsity speeding up only the asymmetric configurations, more accumulators cutting long-reduction cycles; WGMMA speeds up Llama-3.2-1B prefill on an FPGA.
  - Floats: —
  - Numbers: 21 % ← sec:motivation (mot-work-per-instr), Introduction intro-vortex; 10.18× ← eval-fpga-e2e, Fig. fig:e2e_fpga, Introduction intro-findings
  - Cites: —
  - Links: → intro-vortex, intro-prior, intro-fourshadow, intro-findings, mot-work-per-instr, eval-nt-speedup, eval-iw-area, eval-sparse-sym, eval-nrc, eval-fpga-e2e

## I. Introduction  (hpca2027-latex-template/1_intro.tex)
Rules (user, 2026-11-29, rewrite to the current paper): six paragraphs in this order: GEMM in deep learning · Vortex's value and the
SIMT core's limit on GEMM · prior Vortex tensor cores' limits · FourShadow ("To this end, this paper presents FourShadow, an open,
synthesizable and reconfigurable tensor-core microarchitecture built on the open-source RISC-V Vortex GPGPU", verbatim) · findings ·
three short contributions. Each paragraph opens with its core message; ≤ 80 % of the previous length (978 texcount words). Removed:
NVIDIA throughput/transistor/power history, the microbenchmark and simulator paragraph, the 45-variant / 17 % / 45 % numbers, the
RISC-V-limits paragraph, Q1/Q2 and white-box wording. Key numbers: 21 % (¶ 2) and 10.18× (¶ 5) only. Vortex's value is stated on its
own terms (open, configurable), never as a comparison with NVIDIA (the "independent of NVIDIA's design" clause was dropped, 2026-12-12).

- **[intro-gemm]** (opener)
  - Message: GEMM is the core of deep-learning training and inference, so accelerators are built around matrix-multiply units and GPUs add tensor cores beside the SIMT pipeline, which execute a whole tile's MMA as one warp-level MMA (WMMA) instruction (WMMA defined here); GPU tensor cores have since gained warp-group MMA (WGMMA, defined here) and 2:4 structured sparsity.
  - Floats: —
  - Numbers: —
  - Cites: nvidia2017volta (p. 19 "GEMM operations are at the core of neural network training and inferencing"), jouppi2017… (abstract: matrix multiply unit is the heart of the TPU), amd2020cdna1, luo2025… (warpgroup of four warps), nvidia2020ampere, mishra2021…
  - Links: → intro-vortex
- **[intro-vortex]**
  - Message: Vortex is an open platform for studying GPU microarchitecture (full open stack, RTL + SimX, standard RISC-V, threads per warp / warps / issue width as build parameters, Section II) and is widely used in research, in the three ways of bg-platform (base for new hardware units, RTL to synthesize, design-space exploration; one short sentence, references only), but its SIMT core runs GEMM inefficiently because it computes at the level of a thread: one MAC per lane per instruction, so 21 % of a tuned GEMM kernel's instructions perform no MAC, and the 32 floating-point registers of a RISC-V thread, beyond a 4×4 block of the output, force spills and fills (Section III); a warp-level or warpgroup-level tensor core removes both limits (bridge to intro-prior). No symbols (r, c) in the Introduction.
  - Floats: —
  - Numbers: 21 % ← mot-work-per-instr; 32 FP registers ← bg-nv-registers; 4×4 ← mot-register-budget
  - Cites: vortex; gouk2025cxlgpu, sarda2025decoupled, wang2025vorion, crouzet2024coordinating (base); gouk2024breaking, bonet2025metasat, machetti2025egpu, goldblatt2026hightide (RTL); sarda2023optimising, zerva2026scrooge, pu2026vortexsynth (design-space exploration). User 2026-11-30: works outside the Vortex group's H. Kim (pu2026vortexsynth kept by the user); vortex, pu2025warplevel and han2021cuda only in bg-platform; II-B is not lengthened, so the intro list is longer than bg-platform's; no Vortex tensor-core works (intro-prior)
  - Links: → sec:background, bg-platform, sec:motivation (mot-work-per-instr, mot-register-budget), contribution 1
- **[intro-prior]**
  - Message: Prior tensor cores on Vortex neither start from the SIMT core's bottleneck nor are complete: none characterizes the SIMT-only core (Virgo motivates from NVIDIA GPUs, Ten-Four from arithmetic); Virgo and CoopWarp lack warp-group MMA and 2:4 sparsity; Virgo sits outside the core pipeline without a cycle-simulator model; CoopWarp is in the pipeline only in SimX (Section IV, Table I).
  - Floats: Table tab:related_work_comparison (pointer to Section IV)
  - Numbers: —
  - Cites: kim2025virgo, rout2026tenfour…, nada2025cooperative
  - Links: → rel-limit-motivation, rel-limit-implementation
- **[intro-fourshadow]**
  - Message: FourShadow (verbatim opener) implements WMMA, WGMMA (operands from registers and shared memory or shared memory alone; tiles copied from global into shared memory asynchronously by DXA, Vortex's tile-copy engine, which defines DXA by its role, no expansion of the acronym) and 2:4 sparsity on both, in RTL and SimX; threads per warp, issue width, accumulator registers, operand staging, dot-product length and data format are build parameters changed one at a time; measured in SimX cycles, end to end on an FPGA, area in ASAP7.
  - Floats: Fig. fig:figure_integration (pointer)
  - Numbers: —
  - Cites: vortex
  - Links: → sec:design, sec:methodology
- **[intro-findings]**
  - Message: The widest tensor core is not the best one: 16 threads per warp give the highest speedup while 32 double the area for less; issue width four is the practical optimum (front end limits wider issue); 2:4 sparsity speeds up only the asymmetric configurations; more accumulator registers cut long-K cycles; on an FPGA WGMMA speeds up Llama-3.2-1B prefill 10.18×.
  - Floats: —
  - Numbers: 10.18× ← eval-fpga-e2e
  - Cites: —
  - Links: → eval-nt-speedup, eval-nt-area, eval-iw-area, eval-sparse-sym, eval-nrc, eval-fpga-e2e
- **[intro-contrib]** (contribution list)
  - Message: Three contributions: (1) a workload analysis of SIMT GEMM on Vortex that traces its inefficiency to thread-level compute, one MAC per lane per instruction within the 32 registers of a RISC-V thread; (2) WMMA, WGMMA and 2:4 sparsity implemented in synthesizable RTL and SimX, run end to end on an FPGA and synthesized in ASAP7; (3) one-parameter sweeps and their three findings: 16 threads per warp give the highest tensor-core speedup (eval-nt-speedup, eval-nt-area), issue width 4 is the practical optimum in speedup and area (eval-iw-area), 2:4 sparsity speeds up asymmetric configurations while symmetric ones run slower than dense (eval-sparse-sym); no numbers (¶ intro-findings carries them).
  - Floats: —
  - Numbers: —
  - Cites: —
  - Links: → sec:motivation, sec:design, sec:eval_fpga, sec:eval_asic, sec:eval (eval-nt-speedup, eval-nt-area, eval-iw-area, eval-sparse-sym)

## II. Background  (hpca2027-latex-template/2_background.tex)
Sources (read-only): main's `00_doc/ispass_direction/riscv_vs_nvidia/PRELIM_REPORT.md` [PR] (§3.1 ISA, §3.2 scheduling, §3.3 T1,
§3.3a occupancy, §3.5 configurability, §5 do-not-claim list) and `web_facts.md` [WF]; part4 `00_doc/vortex-wgdxa2k/results/RISCV_VS_NVIDIA_VORTEX_SIDE.md`
[P4] (§1 static ISA, §3 architecture facts, pinned `d6426cca1`); part1 `02_nvidia/runs/riscv-vs-nvidia-20261118/tables.md` [T1];
`00_doc/ispass_direction/reference_repos.md` [RR]; Vortex sources (pinned `01_github/vortex-wgdxa2k`, master README `7300bc849`).
Rules (user, 2026-11-23): about one page; one message and its own data per paragraph; Vortex vs NVIDIA speed is never stated; Background defines and
stops (no FourShadow design preview); FourShadow named once, last. Do-not-claim [PR §5]: Vortex slower/worse; NVIDIA has no scoreboard;
Turing/Ampere reverse engineering extended to Blackwell.

- **[bg-roadmap]** (section opener, no head)
  - Message: Vortex is the GPU this paper builds on, and the section describes its organization, the research that builds on it, and how it differs from NVIDIA GPUs.
  - Floats: —
  - Numbers: —
  - Cites: —
  - Links: → bg-vortex-stack, bg-platform, bg-nv-frame
- **[bg-vortex-stack]** (II-A "The Vortex GPU", `sec:bg_hierarchy`)
  - Message: Vortex is an open-source RISC-V GPU released as a full stack of synthesizable RTL, a cycle-level simulator and an LLVM-based compiler, so a design can be prototyped in SimX and then implemented in the RTL.
  - Floats: —
  - Numbers: —
  - Sources: master `README.md:5-7` (full stack, SimX, RTL simulator, FPGAs; prototype in SimX then RTL), `:44-48` (OpenCL 1.2, Vulkan, HIP), `:134` (VOLT); pinned `hw/syn/{altera,xilinx,synopsys,yosys}` [S]
  - Cites: vortex, 10.1145/3771775.3786275 (VOLT)
  - Links: ← bg-roadmap
- **[bg-vortex-hierarchy]**
  - Message: A Vortex processor nests cores in sockets and clusters, each core runs NW warps of NT threads and issues from IW warps per cycle, NT sets the width of every per-thread structure, and all of these are build-time parameters.
  - Floats: —
  - Numbers: — (symbols NT, NW, IW defined here)
  - Sources: pinned `hw/rtl/VX_socket.sv:142-148,194-196` (I- and D-cache clusters per socket), `VX_cluster.sv:211-237` (L2 per cluster), `VX_config.toml:4-6,47-55,92` [S]
  - Cites: —
  - Links: → sec:bg_issue (issue slots), bg-nv-config
- **[bg-platform]** (II-B "Vortex as a Research Platform", `sec:bg_platform`; opener, no head; split into three run-in paragraphs 2026-12-12, co-worker comment #4, same content, the frame's list now carried by the heads)
  - Message: Because every layer of Vortex is open, prior work uses it in three ways.
  - Floats: —
  - Numbers: —
  - Cites: —
  - Links: ← bg-vortex-stack; → bg-platform-base, bg-platform-rtl, bg-platform-dse
- **[bg-platform-base]** "Base for new hardware."
  - Message: Prior work embeds new hardware units in Vortex: Gouk et al.'s CXL controller reaches DRAM and SSD endpoints over CXL, and Sarda et al.'s loop controller and streaming lanes remove the branch and address instructions of regular loops.
  - Floats: —
  - Numbers: 10× fewer dynamic instructions on average ← Sarda et al. arXiv 2512.00032 abstract + §VI-2
  - Cites: gouk2024breaking, gouk2025cxlgpu, sarda2025decoupled
  - Links: —
- **[bg-platform-rtl]** "RTL to synthesize."
  - Message: Vortex's RTL is synthesized on its own (32 cores on a Stratix 10), beside a NOEL-V multicore in METASAT on a VCU118, and in e-GPU's 16 nm compute units.
  - Floats: —
  - Numbers: 32 cores on Stratix 10 ← vortex (MICRO'21 abstract); 16 nm ← e-GPU arXiv 2505.08421 abstract
  - Cites: vortex, bonet2025metasat, machetti2025egpu
  - Links: —
- **[bg-platform-dse]** "Design-space exploration."
  - Message: Vortex serves design-space exploration (Pu et al. hardware vs software warp-level features, Han et al. CUDA through SPIR-V and OpenCL, VortexSynth benchmarks on SimX); tensor-core work on Vortex is left to Section IV (closing pointer, last sentence).
  - Floats: —
  - Numbers: —
  - Sources (all three run-in paragraphs): Gouk et al.: HotStorage'24 abstract (CXL root ports, controller at RTL level) + CXL-GPU (arXiv 2506.15601v1 = IEEE Micro 45(6)) "our controller's RTL design was embedded" in Vortex; Sarda et al. arXiv 2512.00032 abstract, §VI-1 (extensions in the cycle-accurate model and the RTL), §VI-4 (Vortex RTL ported to ASIC); METASAT arXiv 2502.21027 abstract + §II (VCU118, one compute unit, 4 warps, 4 threads), OSSMPIC 2025 workshop; e-GPU arXiv 2505.08421 abstract + §III-A ("The compute unit is based on the Vortex core"); Pu et al. arXiv 2505.03102 abstract; Han et al. arXiv 2109.00673 §1 (CUDA → NVVM → SPIR-V → POCL → RISC-V GPU), Table 2 (Vortex v0.2.2); VortexSynth arXiv 2610.12661 abstract + §3 (Vortex candidates run on SimX). Skybox (ASPLOS'23) still omitted: no readable primary source states its Vortex basis (par.nsf.gov 10518427 is the Vortex MICRO'21 paper; web.archive.org unreachable)
  - Cites: pu2025warplevel, han2021cuda, pu2026vortexsynth
  - Links: → sec:related (tensor-core work on Vortex: Virgo, CoopWarp, Ten-Four, RoadBlock moved there)
- **[bg-nv-frame]** (II-C "Vortex and NVIDIA GPUs", `sec:bg_nvidia`; opener, no head)
  - Message: Vortex adopts the SIMT programming model of NVIDIA GPUs but not the machine beneath it, which differs in ISA, registers per thread and configurability.
  - Floats: —
  - Numbers: —
  - Sources: [WF] §C items 1, 3 (abstractions borrowed on purpose); [PR] §2
  - Cites: —
  - Links: → bg-nv-isa, bg-nv-registers, bg-nv-config
- **[bg-nv-isa]** "ISA."
  - Message: Vortex runs standard RISC-V with its GPU instructions in the custom opcode space and resolves hazards with a hardware scoreboard, whereas NVIDIA's documented ISA is the virtual PTX and its machine instructions carry compiler-set scheduling fields, so NVIDIA's timing is partly in the binary and Vortex's in open RTL and SimX.
  - Floats: —
  - Numbers: 16 B per SASS instruction [M, sm_120 and sm_90, PR §3.1]; 4 B per Vortex instruction [M, P4 §1, RVC off]; control fields [R Huerta, Turing/Ampere; validated on sm_120/sm_90, PR §3.2]
  - Cites: nvidia2026ptxisa (Section 1.1), nvidia2026binutils (Section 4), 10.1145/3725843.3756041 (Huerta)
  - Links: —
- **[bg-nv-registers]** "Registers per thread."
  - Message: A RISC-V thread has a fixed 32 + 32 registers that Vortex builds for every warp, against up to 255 allocated from a shared per-SM file on NVIDIA, and on the same GEMM source this budget alone sets where register tiling stops.
  - Floats: —
  - Numbers: 32 int + 32 FP [S, `VX_gpu_pkg.sv:52-65`, `VX_opc_unit.sv:49`]; 255 per thread, 64K per SM ← nvidia2026cudaguide Table 34; 16×8 tile = 128 accumulators, 255 regs, no spill [M, T1 sm_120]; Vortex 4×4: 29/29 int + 32/32 FP, 48/41 spill ld/st (FP 10/10) [M, T1/P4 §1]; 8×4: FP 157/160 spill ld/st [M, T1] — text says the FP file fills at 4×4 and the compiler spills beyond it (2×2: 15 FP regs, integer spills 11/12 already; not printed; "spills at 4×4" dropped 2026-12-14 because the 4×4 kernel of Fig. 1(b) does not spill: 0.01 %, TILESWEEP_NS_TABLES.md T3) [M, T1]; NVIDIA maxrregcount 32 at 4×4: 160 B spill stores, 8×4: 1004 B [M, T1]
  - Cites: nvidia2026cudaguide
  - Links: → mot-setting (thread tile defined there; Background uses it with a forward pointer); mot-register-budget owns the spills, the loaded words and the register reads of the measured kernels (no datum repeated)
- **[bg-nv-config]** "Configurability."
  - Message: The warp shape and issue width of Vortex are build-time parameters, whereas every NVIDIA warp has 32 threads and each chip fixes its SM organization.
  - Floats: Table tab:config (pointer; NT 4–32, IW 1–8)
  - Numbers: warp size 32 ← nvidia2026cudaguide Table 33
  - Cites: nvidia2026cudaguide
  - Links: ← bg-vortex-hierarchy
- **[bg-nv-bridge]** (closing, no head)
  - Message: Because an NVIDIA GPU is a different machine, the paper evaluates FourShadow's tensor cores against the SIMT-only Vortex they extend, not against an NVIDIA GPU.
  - Floats: —
  - Numbers: —
  - Cites: —
  - Links: → sec:motivation; TODO(ispass): Intro Q1, tab:config and the evaluation still compare with RTX 5080/H100

## III. Motivation  (hpca2027-latex-template/2_3_motivation.tex)
Sources (Part 4, read-only, SimX on a699cfa5e = perf/wgmma 3d3684253 + the upstream register-tiled SIMT GEMM): `00_doc/vortex-wgdxa2k/results/`
`NOSMEM_SGX.md` [NS] (§1 kernel, §2 chain), `MOTIV_NOSMEM_TABLES.md` (T2 chain, T4 issue-slot accounting, T5 roles), `motiv_nosmem.json`
(keys acct, roles); `TILESWEEP_NS.md` [TS] (§1 kernel per tile), `TILESWEEP_NS_TABLES.md` (T2 words and register reads, T3 roles, T5 compiler
form), `tilesweep_ns.json` (cases["nt8-w16-iw1-wide|nst-t<tile>"]); `GEMV_TUNED4.md` [G4] (§4), `GEMV_TUNED4_TABLES.md` (T2, T3), `gemv_tuned4.json`
(key paragraph); CUTLASS v4.2.1 source (`02_nvidia/deps/cutlass`, read-only) for the attributed kernel ideas. Reference core `nt8-w4-iw1-wide`; tuned
core `nt8-w16-iw1-wide` (16 warps, 4 GPR banks); kernels `nsa` (A row-major), `nsb` (A K-major, host transpose untimed) = the 4×4 kernel of
Fig. 1(b); peak 16 FLOP/cycle.
Rule (user via main, 2026-12-12): the paper never mentions load width or wide loads, the fetch L0, FPU-queue or flags changes, or
any version history; numbers are those of the default setting (the `-wide` builds). Rule (user, 2026-12-16): never print 61.2 %, never
"fastest" kernel, no scalar-vs-wide, no kernel development history ("variants", "re-run", "new kernel"); the kernel is "tuned following
CUTLASS" and only the ideas CUTLASS has are attributed to it; no citation of the upstream sgemmx kernel (PR #633).
Rule (user, 2026-11-23): one point = one paragraph = one message and its own data; no datum appears in two point paragraphs.
Selection rule: only inefficiencies a SIMT design cannot tune away are points; the tunable limits form the baseline.

- **[mot-setting]** (opener, no head)
  - Message: A 128×128×512 GEMM reaches a small share (44 %) of SIMT-only Vortex's lane peak, so the section first tunes away what can be tuned and then measures three inefficiencies that remain (work per instruction, register budget, narrow weights in decode GEMV); it defines GEMV at first use (the general matrix-vector multiplication of LLM decode, which generates one token at a time) and the thread tile (each thread computes a block of r rows and c columns of the output, so a larger tile reuses each loaded element in more MACs); r and c are defined here, and the Motivation never uses c for the accumulator. The kernel itself is described in mot-tuned-baseline.
  - Floats: —
  - Numbers: 8 threads, 4 warps, IW 1, peak 16 FLOP/cycle [S]; 44 % (43.53) ← acct["nt8-w4-iw1-wide|nsa"] (NT4)
  - Cites: —
  - Links: → mot-tuned-baseline, mot-work-per-instr, mot-register-budget, mot-gemv-bytes
- **[mot-tuned-baseline]** "Tuned baseline."
  - Message: The GEMM kernel is tuned following CUTLASS (thread block → warp → thread tiles, per-thread outer products in registers, double-buffered register operands loading the next K step during the current one); the kernel also fixes its registers over the register banks and loads directly from global memory (not CUTLASS ideas). Sixteen warps remove the FPU dispatch-credit limit (44 → 57 %), and A stored K-major (column-major, untimed host transpose), as CUTLASS keeps A in shared memory, cuts a thread's load instructions per MAC (about 60 %); an ideal SIMT core issuing every cycle would stop at 79 %, the kernel's FMA share (FMA defined here), the hatched "Ideal SIMT" bar of Fig. 1(a); the tuned core issues in only 76 % of the cycles (79 × 0.76 ≈ 60), losing the rest to register-bank conflicts and per-thread loads; 16 banks only shift the loss to load-unit credits (13 / 10 / 26 % kept in the source comment only). This tuned core (16 warps, 4 banks) is the baseline for the rest of the section, GEMV included, and the evaluation uses the same SIMT kernel (`% TODO(main)`: the evaluation's SIMT baseline must be re-measured with `sgemmx_nosmem`, BASELINES_BRANCH).
  - Floats: Fig. fig:motiv_simt(a) (first cite, at the 44 → 57 % step; again at the 79 % Ideal SIMT bar, labelled 79)
  - Numbers: credits 4 per unit at 4 warps, FPU 8 at 16 warps [S] `VX_config.toml:168-170` at a699cfa5e (max(DQ, min(8, (NW // IW) & −8)), DQ 4), 4 GPR banks [S] :179; FPU-credit waits 30 % (29.58) at the reference; 44 → 57 % (43.53 → 57.21, `…|nsa`) → about 60 % (59.81, `…|nsb`); load instructions per MAC per thread 0.31 → 0.13 (0.3134 → 0.1260); issued 76 % (76.03), opc_full 13 % (13.47), credit_lsu 10 % (10.49) (`nt8-w16-iw1-wide|nsb`); 16 banks credit_lsu 26 % (25.66, 58.40 %, `nt8-w16-iw1-gpr16-wide|nsb`) ← NT4 / JSON acct; 79 % (78.67) = FMA share of `nsb` [D, NT5] = ideal_cap_pct
  - Cites: cutlass (CITATION.cff metadata); attributed ideas [S]: `include/cutlass/gemm/threadblock/default_mma_core_simt.h:127-131,198-199` (hierarchy), `include/cutlass/gemm/thread/mma_sm50.h:148,225-244` (outer product), `include/cutlass/gemm/threadblock/mma_pipelined.h:293-295,349-350,373-376` (double-buffered fragments, next k first), `default_mma_core_simt.h:152-153,308,322-323` (A column-major in shared memory)
  - Links: ← mot-setting; → mot-work-per-instr (why the FMA share is 79 %); → mot-common-cause (per-thread loads → DXA); → sec:eval_threads (same SIMT kernel; TODO(main))
- **[mot-work-per-instr]** "Work per instruction."
  - Message: Only FMAs perform MACs (at most 8 per warp instruction), and 21 % of the tuned kernel's instructions perform no MAC, so it averages 6.3 of 8 MACs per warp instruction (the 79 % cap itself is stated in mot-tuned-baseline, not repeated here); no thread tile raises the FMA share (smaller tiles spend instructions on loads and address arithmetic, larger tiles spill: a hand-off to mot-register-budget, which owns the spill numbers).
  - Floats: Fig. fig:motiv_simt(b) (first cite): share of warp instructions by role per thread tile
  - Numbers: 8 MACs per FMA warp instruction [S] (NT 8); non-MAC share 21 % [D] = 100 − FMA share 78.67 (4×4 = `nsb`, the highest of the five tiles: 19.13 / 48.46 / 78.67 / 57.54 / 39.72 %) ← TS-T3 core (i), NT5; 6.3 MACs per warp instruction (6.294) ← NT4; 79 % = 2·6.294/16 ← mot-tuned-baseline
  - Cites: —
  - Links: ← mot-tuned-baseline; → mot-register-budget; → mot-common-cause (sec:eval_threads, sec:eval_iw)
- **[mot-register-budget]** "Register budget."
  - Message: The 32 floating-point registers of a RISC-V thread (pointed back to bg-nv-registers, not re-explained) cap the thread tile at 4×4, which the tuned kernel fills with 16 accumulators and 16 operands; a larger tile loads fewer words per MAC, but beyond 4×4 its accumulators fill the registers and the kernel spills even with explicitly placed spill code, so loaded words and register reads per MAC rise again and the reads never reach the FMA floor of three.
  - Floats: Fig. fig:motiv_simt(b) (spill/fill bars, cited at the spill share)
  - Numbers: words per K step r of A + c of B for rc MACs [S]: 2 words per MAC at 1×1 → 0.5 at 4×4 (ideal (r+c)/(rc); measured global 2.016 / 0.501) ← TS-T2; 16 accumulators + 2 × (4 + 4) operands = 32 FP registers [S] NS §1; 8×4 = 32 accumulators [D]; 8×4 spill code with a fixed register map (23 resident + 9 spilled accumulators) [S] TS §1/T1; spill/fill 33 % (32.55) of warp instructions, load words per MAC (all loads) 0.66 (0.6593 = global 0.3755 + fills 0.2838) against the ideal 0.375 ← TS-T2/T3; compiler-allocated 8×4 48.9 % spill/fill, 19.7 % vs 44.5 % of peak (TS-T5, comment only); 3 register reads per FMA [S]; GPR lane-reads per MAC 9.4 / 3.4 / 4.1 / 5.3 at 1×1 / 4×4 / 8×4 / 8×8 (9.36 / 3.41 / 4.09 / 5.26; 2×2 4.60 not printed) ← TS-T2 core (i)
  - Cites: —
  - Links: ← bg-nv-registers (sec:bg_nvidia), mot-work-per-instr; → mot-common-cause (sec:eval_nrc)
- **[mot-gemv-bytes]** "Narrow weights in decode GEMV."
  - Message: In decode GEMV, where DRAM bytes should set the speed, SIMT is bound by instructions (issue and register-bank conflicts, not DRAM), and a narrow weight needs the same load plus a conversion (FP16 converted to FP32 before the FMA; INT8 adds a byte load and integer arithmetic), so narrow weights take fewer bytes without running faster. Measured on the tuned core of mot-tuned-baseline.
  - Floats: —
  - Numbers: FP32 GEMV 12.1 B/cycle (12.06, `gemv-cw-r8-f32`) from DRAM = 30 % (30.0) of the 40.2 B/cycle (40.16) of a load-only streaming kernel (`streaml-u1`) on the same tuned core ← G4 T2, JSON paragraph; INT8 (`gemv-cm-r4-i8`) a quarter of the FP32 bytes (0.25× compulsory; measured DRAM traffic 0.516×, not printed) and 0.68× speed (0.676 of that FP32 GEMV) ← G4 T2; binding issued 58.1 %, register-bank conflicts 36.4 % ← G4 T3 (comment only); FP16 `flh` + `fcvt.s.h`, INT8 byte load + integer arithmetic [S]; software 2:4 clause [S]
  - Cites: —
  - Links: ← mot-tuned-baseline (same core); → mot-common-cause (sec:eval_sparse)
- **[mot-common-cause]** (closing, no head)
  - Message: The three inefficiencies share one cause: SIMT computes at the level of a thread, one scalar MAC per lane per instruction within one thread's 32 registers; a tensor core replaces this with a tile operation that WMMA spreads across the registers of all threads of a warp and WGMMA reads (B, optionally A) from shared memory, which DXA can fill one tile per instruction (the answer to the per-thread load issue of mot-tuned-baseline), so the tile is no longer bounded by one thread's registers (design facts of sec:bg_tcu, sec:design_wgmma, sec:bg_smem), and a 2:4 sparse tensor core also consumes compressed weights; FourShadow builds them and the evaluation varies the parameter behind each (work per instruction, register budget → accumulator registers, bytes).
  - Floats: —
  - Numbers: —
  - Cites: —
  - Links: ← mot-tuned-baseline (per-thread loads), mot-work-per-instr, mot-register-budget, mot-gemv-bytes; → sec:design, sec:eval_threads, sec:eval_iw, sec:eval_nrc, sec:eval_sparse (gaps: plan §4, `% TODO(main): motivation→eval links (loads, bytes) to revisit`; no WGMMA ± DXA load counts in the evaluation)

## IV. Related Work  (hpca2027-latex-template/2_5_related_work.tex)
Sources (primary, read 2026-11-24): Virgo arXiv 2408.12073v2 (= ASPLOS'25) [V]; CoopWarp HPCA'25 abstract (imec repository; full text
behind "request a copy", not read) [CW] and its authors' artifact repository `01_github/coopwarp-vortex` @ `4f9134cb` [CWR] (read-only clone,
`00_doc/ispass_direction/reference_repos.md` §2); Ten-Four arXiv 2512.00053v4 [TF]; RoadBlock arXiv 2611.08526v1 (PACT'26, 2 pages) [RB].
Rules (user via main, 2026-11-24): only tensor-core work built on Vortex, distinguished from FourShadow; all are open source; only
FourShadow has warp-group MMA, 2:4 sparsity, and both RTL and SimX; FourShadow named only after the prior work. Non-Vortex tensor cores (RM-STC,
VEGETA, SIMD², Sparse TC) and the simulators stay in the Introduction only.

Rules (user, 2026-11-24, third pass; supersedes the second pass): Related Work never describes FourShadow's design (no mechanisms,
no RS/SS, no parameter lists, no evaluation results). It describes each prior work briefly (what it built), then lists the limitations of the
prior work, organized by limitation, each naming the works it applies to, and closes with one or two sentences saying this paper addresses
them (FourShadow named once, last). The second pass's rel-fs-organization and rel-fs-platform are removed; every result they printed
(16-thread peak, 32 threads double the TCU area and lose 21–38 % BF16 speedup, IW 4 practical optimum, the halvable share falling as the tile
widens, Llama-3.2-1B prefill 10.18× / 12.39×) remains printed in Sections I and VII (promise check). Ten-Four v4 overlap stays open (user):
`% TODO(user)` at the Ten-Four citation. Not claimed: that Ten-Four lacks warp-group MMA or 2:4 sparsity (its v4 mentions WGMMA micro-ops
and 2:4 rows of the tensor core it belongs to), and anything about CoopWarp beyond its abstract and its artifact repository.

- **[rel-prior]** (section opener, no head)
  - Message: Three lines of work have built matrix units on Vortex: Virgo a cluster-level Gemmini array, CoopWarp a tensor core in the SIMT core (SimX) whose warps share an accumulator buffer, and Ten-Four (extended by RoadBlock) a fused dot-product unit for the Vortex tensor core.
  - Floats: Table tab:related_work_comparison (first cite in this section; the Introduction points here)
  - Numbers: —
  - Sources: [V] §3 (Gemmini at the cluster, outside the SIMT cores), §4 (threadblock-level atom); [CW] abstract (tensor core integrated in Vortex, cooperative warp execution); [CWR] `cooperative_kernel.cpp:80-91`, `sim/simx/tensor_core.cpp` [source-derived]; [TF] abstract, §3.2; [RB] abstract, §1–2
  - Cites: kim2025virgo, nada2025cooperative, rout2026tenfouropensourcefuseddot, rout2026roadblock
  - Links: ← intro (platform sentence); → table rows Virgo, CoopWarp, Ten-Four; → rel-limit-motivation
- **[rel-limit-motivation]** (no head; first limitation)
  - Message: None of the works derives its unit from a characterization of why the SIMT-only Vortex core runs GEMM inefficiently: Virgo motivates its unit from NVIDIA GPUs (tensor-core scaling from Volta to Hopper, register usage of CUTLASS GEMM kernels), Ten-Four and RoadBlock from arithmetic (discrete floating-point units; custom microscaling formats evaluated as standalone MAC units), and CoopWarp analyzes the utilization of the tensor core it adds.
  - Floats: —
  - Numbers: —
  - Sources: [V] §1, §2.2–2.3, Table 1 (V100/A100/H100 scaling and CUTLASS register usage and occupancy); [TF] §1, §2.2 (discrete arithmetic libraries: latency, rounding, utilization; Llama 3.1 8B on B200 >80 % GEMM); [RB] §1 (MX formats evaluated as standalone MAC units); [CW] abstract ("the tensor core is severely under-utilized in many cases", analysis relating GPU parameters to tensor-core configuration) — CoopWarp from the abstract only (full text unread)
  - Cites: kim2025virgo, rout2026tenfouropensourcefuseddot, rout2026roadblock, nada2025cooperative (at each name)
  - Links: ← rel-prior; → rel-close (sec:motivation)
- **[rel-limit-implementation]** (no head; second limitation)
  - Message: The tensor-core implementations are incomplete: neither Virgo nor CoopWarp has a warp-group MMA or 2:4 sparsity; Virgo's matrix unit sits outside the SIMT core pipeline, its core-coupled tensor cores support only 8-thread warps, and its cycles come from RTL simulation only (the SimX in its code has no matrix-unit model); its Hopper-style baseline copies Hopper's operand decoupling but not warp-group MMA (each warp issues its own instruction for its own 16×16 tile, so no warpgroup shares an MMA or B; A only from shared memory); CoopWarp's tensor core is in the pipeline only in SimX, and its RTL is a standalone unit outside the Vortex RTL.
  - Floats: Table tab:related_work_comparison (Level, Threads per warp, RTL, Cycle sim., Warp-group MMA, 2:4 sparsity columns)
  - Numbers: 8 threads per warp ← [V] Table 2 + vortex-fork VX_tensor_hopper_core.sv:112-113 (STATIC_ASSERT NUM_THREADS == 8), RadianceTile.scala:865-866 TensorCoreDecoupled(8, 8, ...); 16×16 tile ← virgo-kernels ae-hopper sgemm_impl.hpp:47-48 (WM = WN = 16), TensorCoreDecoupled.scala:29-37
  - Sources: [V] §2.5 (operand-decoupled unit stays part of the SIMT core; Virgo's unit at the cluster), §5.1.3 (ISA extension modelling wgmma; a warp initiates, then waits), Table 2, artifact appendix A.1 (cycle numbers from RTL simulation); Virgo repos [source-derived, file:line list in the .tex Sources comment]: hansungk/vortex @ f1d0fac5 sim/simx has no tensor model; VX_decode.sv:545-557 (rs1/rs2 = shared-memory A/B addresses), VX_tensor_hopper_core.sv:100-103 (issuing warp's wid); virgo-kernels ae-hopper sgemm_impl.hpp:257-261, 530-541, 1012-1026 (each warp its own wgmma, own addresses); [CWR] each warp issues its own MMA into a shared accumulator buffer (`cooperative_kernel.cpp:80-91`), no sparsity (grep), `tensor_rtl/` not referenced from `hw/rtl` (reference_repos.md §2) [source-derived]
  - Cites: kim2025virgo, ucbbar2025virgo, ucbbar2025virgokernels, nada2025cooperative
  - Links: ← rel-limit-motivation; → rel-close
- **[rel-close]** (closing, no head)
  - Message: This paper addresses both limitations: FourShadow derives its tensor core from the characterization of the SIMT-only core in Section III and extends the platform with warp-group MMA and 2:4 sparsity in the core pipeline, in both RTL and SimX.
  - Floats: Table tab:related_work_comparison (FourShadow row)
  - Numbers: —
  - Sources: sec:motivation; Table I FourShadow row (Level Core, RTL ✓, Cycle sim. ✓, Warp-group MMA ✓, 2:4 ✓)
  - Cites: —
  - Links: ← rel-limit-motivation, rel-limit-implementation; → sec:motivation, sec:design

## V. FourShadow Design  (hpca2027-latex-template/3_methodology.tex)
Captured 2026-11-29 from the source, then changed (user via main): V-G "Programming Model" and its figure (fig:sw_integrationv4,
Fig. 6; PDF stays in fig/) removed with its paragraphs (exposed primitives, metadata packing, operand and metadata delivery, tile
stride) and the commented-out ISA table and encoding text; the tile-stride fact moved into design-wg-buffers as one sentence; the
roadmap now ends at sec:design_sparse; the overview no longer points to a programming model; the sparse-B reason stays inline
("the four registers a micro-op names", spelled out as A, B, C, D in design-sp-sym).

- **[design-roadmap]** (section opener, no head)
  - Message: The section first describes the base tensor core, the issue width with its warpgroups and shared memory, and then FourShadow.
  - Floats: —
  - Numbers: —
  - Cites: —
  - Links: → sec:bg_tcu … sec:bg_smem, sec:design_overview … sec:design_sparse
- **[design-tcu-unit]** (V-A "Base Tensor Core", `sec:bg_tcu`)
  - Message: The base tensor core is the TCU, a functional unit in each core's execute stage that shares the core's front end, register file, shared memory and caches and executes WMMA.
  - Floats: fig:figure_integration (cited)
  - Numbers: —
  - Cites: —
  - Links: → design-overview
- **[design-tcu-wmma]**
  - Message: WMMA computes D = AB + C on a grid of FEDP units, each computing one output element (Eq. eq:fedp).
  - Floats: —
  - Numbers: —
  - Cites: —
  - Links: —
- **[design-tcu-tile]**
  - Message: A WMMA instruction operates on a tile divided into blocks, one per micro-op; the tiling equations derive tile, block and micro-op count from NT.
  - Floats: Fig. fig:tiling_equations (first cite)
  - Numbers: NT = 8 running example
  - Cites: —
  - Links: → eval-nt-block (Block equations)
- **[design-tcu-regmap]** "Matrix-Register Mapping:"
  - Message: The base tensor core uses 24 of the 32 floating-point registers, eight each for A, B and C/D, and a tile is what one WMMA covers within that budget.
  - Floats: Fig. fig:figure_register_mapping (first cite)
  - Numbers: 32 registers, NR = 8, 8×8×8 (NT 8) and 8×4×4 (NT 4) tiles
  - Cites: —
  - Links: → design-sp-asym
- **[design-tcu-mapping]** "Thread-FEDP Mapping:"
  - Message: A block is a tcM×tcN grid of FEDP units with tcK-word dot products; asymmetric configurations pack two B blocks per register, symmetric ones fill a register; the steps count the micro-ops.
  - Floats: fig:tiling_equations, fig:figure_register_mapping
  - Numbers: blocks 4×2×2 (NT 8), 2×2×2 (NT 4), 8×4×{4,8,16} (NT 32); (2,4,4) steps, 32 and 16 micro-ops
  - Cites: —
  - Links: → design-sp-asym, eval-sparse-sym
- **[design-tcu-fedp]** "FEDP Microarchitecture & Datatypes:"
  - Message: The FEDP is Ten-Four, a four-stage unit that supports seven input formats with FP32 or INT32 accumulation, each enabled at compile time.
  - Floats: —
  - Numbers: four stages, four cycles
  - Cites: rout2026tenfouropensourcefuseddot
  - Links: —
- **[design-iw-def]** (V-B "Issue Width and Warpgroups", `sec:bg_issue`)
  - Message: The issue width is the number of warps a core issues from per cycle, one per issue slot.
  - Floats: —
  - Numbers: —
  - Cites: —
  - Links: —
- **[design-iw-blocks]**
  - Message: Each issue slot has one tensor block, the warps that issue together form a warpgroup, and NVIDIA's point corresponds to NT 32 and an issue width of four.
  - Floats: —
  - Numbers: 32 threads, four warps
  - Cites: luo2025dissectingnvidiahopperarchitecture
  - Links: → design-wg-warpgroup
- **[design-smem-banks]** (V-C "Shared Memory and DXA", `sec:bg_smem`)
  - Message: Shared memory is a per-core scratchpad of NT banks, one per thread of a warp.
  - Floats: —
  - Numbers: 2 KB per bank, 8 KB floor; 8/16/32/64 KB
  - Cites: —
  - Links: —
- **[design-smem-dxa]**
  - Message: A kernel fills shared memory with ordinary loads and stores or through DXA, Vortex's counterpart of NVIDIA's TMA.
  - Floats: —
  - Numbers: —
  - Cites: nvidia2022hopper
  - Links: → design-wg-operands
- **[design-overview]** (V-D "Overview of FourShadow", `sec:design_overview`)
  - Message: FourShadow adds the warp-group tensor core and the sparse tensor core to the base tensor core; the datapath figure shows both.
  - Floats: Fig. fig:figure_integration (figure*, source before V-D)
  - Numbers: —
  - Cites: —
  - Links: → design-wg-*, design-sp-*
- **[design-wg-warpgroup]** (V-E "Warp-group Tensor Core", `sec:design_wgmma`) "Warpgroup and tensor blocks."
  - Message: WGMMA lets the warps of a warpgroup compute one matrix product, each warp on its own tensor block; all warps read the same B, so the warpgroup extends the tile in M only, to 2·IW·tcM rows.
  - Floats: Fig. fig:wgmma_operation (first cite; float restored 2026-12-12 with a minimal caption, source right after the V-E heading)
  - Numbers: NT 32, IW 4: four 8×4 blocks, 64-row tile
  - Cites: —
  - Links: ← design-iw-blocks
- **[design-wg-tile]** "Tile and micro-ops."
  - Message: Each warp's sequencer expands WGMMA into micro-ops over a per-warp tile two blocks deep in M and K whose N extent NRC sets (Eq. eq:wg_tile).
  - Floats: fig:wgmma_operation(c)
  - Numbers: NRC ∈ {8,16,32}; 64×16×16 (16 micro-ops) and 64×64×16 (64)
  - Cites: —
  - Links: → eval-nt-block, eval-nrc
- **[design-wg-operands]** "Operands and descriptors."
  - Message: B always comes from shared memory, A from shared memory (SS) or registers (RS), named by 32-bit descriptors in x10/x11; NRC 32 fills the register file and is SS only.
  - Floats: fig:wgmma_operation(a)
  - Numbers: 16-bit offset, 16-bit stride; f24–f27; NRC ≤ 16 in RS
  - Cites: —
  - Links: ← design-smem-dxa
- **[design-wg-buffers]** "Tile buffers and the shared-memory port."
  - Message: Private A buffers and one shared B buffer read shared memory through one bank-row port, so one B fetch serves every tensor block; each warp's A section is padded to a whole bank row.
  - Floats: fig:wgmma_operation(b)(c), fig:figure_integration
  - Numbers: eight tensor operations per B refill at IW 4; one B tile per warpgroup, 1.00 at IW 4; IW+1 buffers
  - Cites: —
  - Links: → sec:eval_wgmma (tile-stride sentence moved here from the removed V-G)
- **[design-wg-consistency]** "Consistency without a barrier."
  - Message: Three checks (issue-slot lock, single-CTA gate, B-key match) keep the shared state consistent without cycle-level synchronization.
  - Floats: fig:wgmma_operation(b), fig:figure_integration
  - Numbers: —
  - Cites: —
  - Links: —
- **[design-wg-fedp2k]** "2K-wide FEDP."
  - Message: The 2K-wide FEDP doubles the dot-product length, so one micro-op consumes both K blocks and the dense K steps go from two to one.
  - Floats: —
  - Numbers: —
  - Cites: —
  - Links: → eval-fedp2k
- **[design-wg-fedp2k-modes]** (no head)
  - Message: SS mode takes both halves from the tile buffers, dense RS adds one setup micro-op, WMMA and sparse WGMMA run unchanged, and the design stops at 2K.
  - Floats: —
  - Numbers: f(24+2m), f(25+2m)
  - Cites: —
  - Links: —
- **[design-wg-alternatives]** "Explored alternatives."
  - Message: The evaluation also covers an eight-cycle FEDP pipeline and descriptors held in the TCU SRAM (TODO(ispass) on both).
  - Floats: —
  - Numbers: four → eight cycles
  - Cites: —
  - Links: → sec:eval_wgmma
- **[design-sp-def]** (V-F "Sparse Tensor Core", `sec:design_sparse`) "2:4 Structured Sparsity."
  - Message: The sparse tensor core executes WMMA and WGMMA on a 2:4-pruned A stored compressed with metadata; B stays dense.
  - Floats: —
  - Numbers: —
  - Cites: —
  - Links: —
- **[design-sp-uarch]** "Microarchitecture."
  - Message: A sparse MUX array selects, per row of A, the B candidates its metadata marks, so compressed A reaches the FEDP arrays as stored and the K steps halve.
  - Floats: fig:figure_integration
  - Numbers: metadata 1001 → b0, b3
  - Cites: —
  - Links: —
- **[design-sp-metadata]** "Sparse Metadata Flow."
  - Message: One warp-level TCU_LD loads the metadata into every tensor block's SRAM, and a reserved scoreboard bit orders it before every sparse MMA.
  - Floats: —
  - Numbers: one 32-bit word per lane
  - Cites: —
  - Links: —
- **[design-sp-asym]** "Asymmetric vs. Symmetric Configurations."
  - Message: The halved K steps halve the micro-ops only in the asymmetric configurations, because there the doubled B block still fits the one B register a micro-op names.
  - Floats: fig:figure_register_mapping(a)
  - Numbers: NT ∈ {2,8,32}; xtileK 8 → 4, k steps 4 → 2, micro-ops 32 → 16
  - Cites: —
  - Links: → eval-sparse-sym
- **[design-sp-sym]** (no head)
  - Message: In the symmetric configurations a micro-op cannot name a second B register (its four fields hold A, B, C, D), so tcN halves and the micro-op count stays.
  - Floats: fig:figure_register_mapping(b)
  - Numbers: 2×2 words; tcN 2 → 1, n steps 2 → 4, k steps 2 → 1, 16 micro-ops
  - Cites: —
  - Links: → eval-sparse-sym

## VI. Methodology  (hpca2027-latex-template/3_5_experimental_methodology.tex)
Rules (user via main, 2026-11-29, ISPASS redirect): no NVIDIA comparison; the H100 appears only as the reference trend of the NRC figure
(sec:eval_nrc); the RTX 5080 column and the warp-level comparison are gone; the ASIC setup moved here from the Evaluation.

- **[meth-platform]** (section opener, no head)
  - Message: FourShadow is measured on Vortex, in simulated cycles on SimX and end to end on an FPGA, and an H100 appears only as a reference trend.
  - Floats: —
  - Numbers: —
  - Cites: vortex
  - Links: → eval-nrc
- **[meth-config]** (VI-A "Hardware Configuration", `sec:method_hw`)
  - Message: Table II lists FourShadow's build options; configurations are named (IW-x, NW-y), NRC is a kernel parameter, and each NRC pairs with the wgmma.m64nNk16 of equal warp-group tile for the H100 curves.
  - Floats: Table tab:config (first cite; FourShadow only, two parameter/value pairs per row, one column wide)
  - Numbers: N = 2 NRC (Eq. eq:wg_tile); 128 threads, N/2 = NRC accumulators ← PTX ISA
  - Cites: nvidia2026ptxisa, 10.1145/3771775.3786275 (VOLT, in the table)
  - Links: → eval-nrc (H100 pairing)
- **[meth-sweeps]** (VI-B "Software Configuration", `sec:method_sw`)
  - Message: The design-space sweeps run 128×128×K SGEMM, change one parameter at a time and report speedups from total kernel cycles, repeated at 256/512 and on skinny GEMMs.
  - Floats: —
  - Numbers: K ∈ {128…1024}; 256/512 with K up to 1536; skinny n 16–64 ← SKINNY.md §1, §5
  - Cites: —
  - Links: → every eval sweep
- **[meth-h100]** (no head)
  - Message: On the H100 SXM (CUDA 12.4), clock64 times an in-kernel region of WMMA and WGMMA microbenchmarks.
  - Floats: —
  - Numbers: CUDA 12.4 ← 02_nvidia/reports/MMA_H100.md:11
  - Cites: —
  - Links: → eval-nrc
- **[meth-asic]** (VI-C "ASIC Synthesis", `sec:eval_asic`, moved from the Evaluation)
  - Message: The whole core is synthesized in ASAP7 at 1 GHz (flip-flop register file), as a threads-per-warp sweep and a feature ladder, and every core meets timing.
  - Floats: —
  - Numbers: Design Compiler X-2025.06-SP1, ASAP7 7.5-track LVT TT, 1 GHz; sweep 16 warps IW 1; ladder NT = NW = IW = 4; eight cores meet 1 GHz ← fig/src/asic_runs.csv, asic_e3d_breakdown.csv (master 39e76eefa)
  - Cites: —
  - Links: → eval-nt-area, eval-ext-area; ← intro contribution (sec:eval_asic)

## VII. Evaluation  (hpca2027-latex-template/4_eval.tex)
Rules (user via main, 2026-11-29): characterization of a SIMT tensor core on Vortex on its own terms; Q1 dropped; no answer boxes (each point
stated in its paragraph); findings: 16 threads/warp best, IW 4 practical optimum, asymmetric 2:4 layouts gain more, NRC scaling; no TMEM; no new
experiments; no number changes (a sentence citing a removed result is cut). Removed: the hierarchy opener (Q2 around NVIDIA's point),
instruction-level IW scaling (fig:q2_nt_iw(b), sec:skinny_iw), sec:eval_delay_a (fig:delay_a), sec:eval_sparse_halves (fig:sparse_nvidia,
sec:large_halves), sec:eval_sparse_wg (fig:sparse_wg_halvable, sec:large_wg, sec:skinny_sparse), the ASIC Design Flow subsection (setup → meth-asic,
threads → eval-nt-area, issue width → eval-iw-area, extensions → eval-ext-area), the 63 % Hopper-efficiency sentence, the answer boxes.

### A. Scaling Across the SIMT Hierarchy (`sec:eval_hierarchy`; A.1 Threads/Warp `sec:eval_threads`)
- **[eval-nt-speedup]**
  - Message: Sixteen threads per warp give the highest TCU SGEMM speedup over scalar FP32, and 32 threads, the common warp size, do not improve it further.
  - Floats: Fig. fig:threads_sweep(a) (first cite)
  - Numbers: 3.55–6.44× TF32, 9.53–27.46× FP8 ← fig/eval_nt_iw_heatmaps.pdf
  - Cites: —
  - Links: ← intro (16-thread peak)
- **[eval-nt-block]**
  - Message: Warp-group MMA keeps the 16-thread advantage because a lane's dot product doubles from 8 to 16 threads but not from 16 to 32 (Block equations).
  - Floats: Fig. fig:tiling_equations, fig:wgmma_operation(c), fig:wg_nt_sparse(a) (first cite; merged figure, (b) = the sparse heatmap)
  - Numbers: blocks 4×2×2 / 4×4×4 / 8×4×4, 4/8/8 MACs per lane; A lines 16 → 32 per SS step; 16 threads 11–19 % ahead of 32 in SS, 3.48 vs 3.14 at NRC 32, level in RS ← part4 results/paper_numbers.json h100_bfix.q2.per_lane (fig/src/wg_nt_sparse.py asserts)
  - Cites: —
  - Links: ← eval-nt-speedup
- **[eval-nt-area]**
  - Message: Thirty-two threads spend twice the TCU area of 16 for less speedup: the TCU grows at every step, the speedup follows only the per-unit dot-product growth.
  - Floats: Fig. fig:asic_area(a) (first cite; merged figure, (b) = issue width)
  - Numbers: TCU ×1.95 / ×3.43 / ×2.00, 91.7 kµm² ← fig/src/asic_runs.csv; BF16 speedup −3–6 %, ×1.55–1.86, −21–38 % ← fig:threads_sweep(a). TCU share sentence (4.2–9.6 %, 0.165–0.960 mm², 8.0 %, 40.6 %) dropped
  - Cites: —
  - Links: ← meth-asic
### A.2 Warps/Warpgroup (Issue Width) (`sec:eval_iw`)
- **[eval-iw-speedup]**
  - Message: A wider issue speeds up the kernel with diminishing returns beyond an issue width of four.
  - Floats: Fig. fig:iw_sweep(b)
  - Numbers: 1.21–1.48× at 2, up to 1.84× at 4, 2.02× at 8 ← heatmap (b) (`% TODO(ispass)` IW-8 row)
  - Cites: —
  - Links: → eval-iw-issue
- **[eval-iw-issue]**
  - Message: Instruction issue bounds the kernel, because the core's front end fetches one warp instruction per cycle, while each warp-group MMA escapes the bound through its 2 NRC micro-ops.
  - Floats: —
  - Numbers: 2.1–2.5 %, IPC 0.42–0.44, banks 1.5–1.7 %, 2.4–2.5× / 3.2–3.5× / 3.6–3.9×, 93–99 % ← SMEM_BW_IW.md, IW_NW_SWEEP.md, iw_nw_sweep.json; SimX core.cpp:330-358
  - Cites: —
  - Links: ← intro (front end limits a wider warpgroup)
- **[eval-iw-area]**
  - Message: The TCU doubles with each doubling of the issue width while the speedup saturates beyond four, so an issue width of four is the practical optimum.
  - Floats: Fig. fig:asic_area(b)
  - Numbers: 58.6 / 115.6 / 230.6 kµm², estimated 455–462 at IW 8 ← fig/src/asic_area_speedup.py (b) (= asic_iw.py; standalone TCU, NT 16); speedups 1.37–1.41 / 1.67–1.71 / 1.70–1.81 not printed (IW-8 conflict with fig:iw_sweep(b))
  - Cites: —
  - Links: ← eval-iw-speedup, eval-iw-issue

### B. Tensor-Core Extensions (`sec:eval_sparse`)
- **[eval-sparse-sym]** (B.1 "Sparse Tensor Cores", `sec:eval_sparse_sym`)
  - Message: Sparsity speeds up the asymmetric 2:4 layouts in every cell while the symmetric layouts run slower than dense, because a symmetric micro-op cannot name a second B register (sec:design_sparse: half the FEDP units, the dense micro-op count) and the second of its two half-lane micro-ops on one accumulator waits for the first.
  - Floats: Fig. fig:wg_nt_sparse(b) (merged figure; heatmap from part4 results/sparse_b3.json sizes["128"] .new, fig/src/wg_nt_sparse.py, colour range [0.6, 2.0])
  - Numbers: 128²: asym 1.25–1.88× (unique max TF32 K=256, 8 threads; next 1.79), 4 threads 0.61–0.68×, 16 threads 0.63–0.78×, 0/24 symmetric > 1, 12/12 rows; 256/512: asym 1.18–1.96×, sym 0.59–0.82×, 0/72 symmetric > 1, 36/36 rows (part4 SPARSE_B3.md §1, SPARSE_B3_TABLES.md T2/T4–T7; SimX upstream b3e6053a3). Cause: SPARSE_OPD.md Answer rank 1 (scoreboard wait of the back-to-back half-lane pair, 40–66 % of the gap at NT 4, 55–96 % at NT 16); bank conflicts and TCU credits (ranks 2–3) left out for length
  - Cites: —
  - Links: ← abstract, intro-findings, intro-contrib (2:4 speeds up only the asymmetric configurations; symmetric ones run slower than dense); ← sec:design_sparse (design-sp-sym)
- **[eval-roofline]** (B.2 "Roofline Model Performance Analysis", `sec:eval_roofline`, moved from A)
  - Message: WGMMA with DXA, 2:4 sparsity and the 2K-wide FEDP raise the throughput of a 512³ SGEMM, and WGMMA raises its arithmetic intensity through larger tiles and shared-memory reuse.
  - Floats: Fig. fig:roofline (first cite)
  - Numbers: 4.54 → 16.04 FLOP/byte, 71.22 → 179.17 FLOP/cyc, 2.52×; 157.72, 239.66, 180.48, 268.85 FLOP/cyc; 1.50×, 3.77× (unchanged); configuration in words (32 threads, 64 warps, IW 4, four DXA workers, 64 KB, 1024 B/cycle) instead of "closely modeling an H100 SM"
  - Cites: —
  - Links: — (`% TODO(ispass)`: every point lies right of the ridge; the "memory-bound" claim needs a source)
- **[eval-ext-area]** (B.3 "Area Cost of the Tensor-Core Extensions", from the ASIC subsection)
  - Message: Each extension costs little area: 2:4 sparsity 10 % of the TCU, warp-group MMA with DXA 3.9 % of the core (mostly DXA), the 2K-wide FEDP 34 % of the TCU.
  - Floats: Fig. fig:asic_breakdown (first cite)
  - Numbers: 1,745 µm² (10 %), 0.4 %; 11,419 µm² (3.9 %), 3.2 % power, 9,285, 1,571 µm²; 34 % (6,254 µm²), 2.1 %, 0.8 % power ← asic_e3d_breakdown.csv
  - Cites: —
  - Links: ← meth-asic

### C. Tensor Core Design Space Exploration (`sec:eval_wgmma`)
- **[eval-nrc]** (C.1 `sec:eval_nrc`)
  - Message: More accumulator registers cut the cycles of a long-K GEMM: at K 2048, cycles normalized to NRC 8 at K 64 are 5.52 (NRC 8), 5.09 (NRC 16) and 3.00 (NRC 32); the H100's curves show the same trend as a reference.
  - Floats: Fig. fig:nrc_h100 (first cite, unchanged, H100 curves kept)
  - Numbers: 5.52× (NRC 8), 5.09× (NRC 16), 3.00× (NRC 32) at K 2048, H100 WGMMA 3.05× ← fig/src/nrc_h100_scaling.csv
  - Cites: — (luo2025… dropped with the 63 % sentence)
  - Links: ← meth-platform, meth-config, meth-h100, intro-findings, abstract
- **[eval-fedp2k]** (C.2 `sec:eval_fedp2k`, unchanged)
  - Message: The 2K-wide FEDP cuts instructions and cycles by about a third, which outweighs its deeper pipeline and setup micro-op.
  - Floats: Fig. fig:fedp2k_sweep (first cite)
  - Numbers: 31–33 %, 28–30 %, ≤ 3.1 %, < 1 % (TODOs kept)
  - Cites: —
  - Links: — (no longer an Introduction contribution; Ten-Four overlap open)

### D. FPGA Design Flow (`sec:eval_fpga`, unchanged)
- **[eval-fpga-setup]**
  - Message: FourShadow runs on an Alveo U55C at 200 MHz with one 16×8 core and four Ten-Four blocks, and the TCU takes 40.6 % of the core's LUTs.
  - Floats: Tables tab:fpga-config, tab:tcu-parts (first cite)
  - Numbers: 40.6 / 23.1 / 22.7 / 5.4 / 3.2 / 2.5 / 1.4 / 0.9 %
  - Cites: rout2026tenfouropensourcefuseddot
  - Links: —
- **[eval-fpga-e2e]**
  - Message: WGMMA speeds up GEMM-dominated workloads end to end by up to about ten times over the dense WMMA baseline, sparsity adds 1.03–1.30×, and the gains exceed the single-tile ones because WGMMA hides the FPGA's memory latency.
  - Floats: Fig. fig:e2e_fpga (first cite)
  - Numbers: 10.28 / 10.18 / 7.76 / 4.24 / 3.13 / 1.71 / 1.05×; ≤ 1.12×, 1.51×; 1.03–1.30×, 12.74 / 12.39 / 4.72×; 1.75× vs 1.01×; ≤ 9 %
  - Cites: —
  - Links: ← intro contribution (10.18×, 7.76×)

## Float map (Section III)
| float | label | source | first-citing id | lands |
|---|---|---|---|---|
| Fig. 1, one-column `figure` `[t]`, (a)(b) side by side, legend of (b) on top, `fig/motiv_simt3.pdf` (script `fig/src/motiv_simt3.py`; 252 × 99 pt; panel (c) and the binding-limit labels of (a) removed, user via main 2026-12-14) | fig:motiv_simt | 2_3_motivation.tex, after mot-setting | mot-tuned-baseline ((b) mot-work-per-instr) | PDF p. 3 top of the left column; source met in p. 3 left. (Was a full-width figure* on p. 3 top, 2026-11-30 to 2026-12-14.) |

## Float map (Section IV)
| float | label | source | first-citing id | lands |
|---|---|---|---|---|
| Table I, one-column `table`, placement `[t]` | tab:related_work_comparison | 2_5_related_work.tex (moved from 1_intro.tex) | rel-prior (the Introduction cites it first) | PDF p. 4 top of the left column (user, 2026-11-30); since 2026-12-14 Section III ends and the IV heading sits at the foot of p. 3 right, so Table I is above the continuation of Section IV; source at the end of the section, after rel-close, met in p. 4 left |
| Fig. 2, one-column `figure`, placement `[t]` | fig:tiling_equations | 3_methodology.tex, after design-tcu-tile | design-tcu-tile | PDF p. 4 top of the right column (user, 2026-11-30); source met in p. 4 right |

## Float map (Sections V–VII), build of the Table II re-layout (12 PDF pages, no cover; PDF page = paper page)
| float | label | source | first-citing id | lands |
|---|---|---|---|---|
| Fig. 5, one-column `figure` `[t]`, `fig/wgmma_operation.pdf`, minimal caption (restored 2026-12-12; was commented out in `83ff060`) | fig:wgmma_operation | 3_methodology.tex, right after the V-E heading | design-wg-warpgroup | p. 6 L, under the Fig. 4 figure* (V-E starts at the foot of p. 5 R and continues in p. 6 R), 2026-12-12 build, 11 PDF pages |
| Table II | tab:config | 3_5_experimental_methodology.tex | meth-config | p. 8 L, mid-column under VI-A (`[h]`) |
| Fig. 6, heatmaps (a)(b) | fig:threads_sweep, fig:iw_sweep | 4_eval.tex, source right after the VII-A1 heading (moved 2026-12-12 so it is met in the column where VII starts) | eval-nt-speedup | p. 8 L top (2026-12-12 build); Fig. 7 p. 8 R top, Table II p. 7 R (`[h]`) |
| Fig. 7, (a) wg_nt + (b) sparse heatmap, `fig/wg_nt_sparse.pdf` (script `fig/src/wg_nt_sparse.py`) | fig:wg_nt_sparse | 4_eval.tex, source after eval-nt-area (before the A.2 heading) | eval-nt-block ((b): eval-sparse-sym) | p. 9 L top |
| Fig. 8, (a) threads + (b) issue width vs TCU area, `fig/asic_area_speedup.pdf` (script `fig/src/asic_area_speedup.py`) | fig:asic_area | 4_eval.tex, source after eval-sparse-sym (placed late, `[t]`) | eval-nt-area ((b): eval-iw-area) | p. 9 R top |
| Fig. 9 | fig:roofline | 4_eval.tex | eval-roofline | p. 9 R, under Fig. 8 (shared column) |
| Fig. 10 | fig:asic_breakdown | 4_eval.tex | eval-ext-area | p. 10 L top |
| Fig. 11 | fig:nrc_h100 | 4_eval.tex | eval-nrc | p. 10 R top |
| Fig. 12 | fig:fedp2k_sweep | 4_eval.tex | eval-fedp2k | p. 10 R, under Fig. 11 |
| Tables III, IV | tab:fpga-config, tab:tcu-parts | 4_eval.tex | eval-fpga-setup | p. 11 L top, p. 11 L under Table III |
| Fig. 13 | fig:e2e_fpga | 4_eval.tex | eval-fpga-e2e | p. 11 R top |

## VIII. Conclusion  (hpca2027-latex-template/5_conclusion.tex)
- **[concl]** (one paragraph)
  - Message: FourShadow gives Vortex a complete, reconfigurable tensor core; its key is that threads per warp, issue width and accumulators are build parameters changed alone in RTL and simulation; the paper traces Vortex's GEMM inefficiency to one MAC per lane per instruction, adds WMMA and WGMMA with 2:4 sparsity, and finds the widest tensor core is not the best; WGMMA speeds up Llama-3.2-1B prefill 10.18× on an FPGA; because FourShadow is open, other tensor-core features can be measured the same way.
  - Floats: —
  - Numbers: 10.18× ← eval-fpga-e2e
  - Cites: —
  - Links: ← intro-contrib
