# FourShadow (ISPASS 2027): outline
Synced with: the local `default-hw` branch (26_HPCA_FourShadow_default, 2026-12-17): Section V reordered (Overview first), VII restructured
(A: threads, issue width, sparse; B: roofline, NRC, area; C: FPGA), every VII-A/VII-B number on Vortex default hardware (Part 4
results/EVAL_DEFAULT_DATA.md, eval_default.json, perf/wgmma ba616b739); captured: every section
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

- **[abstract]** (one paragraph; 2026-12-17 default-hw: 16-thread finding scoped to WMMA, 182 → 158 texcount words)
  - Message: GEMM is the core of deep learning and GPUs run it on tensor cores; the open Vortex GPGPU can be changed and measured at every layer, but its SIMT core does one MAC per lane per instruction (21 % of the tuned GEMM kernel's instructions perform no MAC); prior Vortex tensor cores neither start from this bottleneck nor are complete; FourShadow implements WMMA, WGMMA and 2:4 sparsity on both in RTL and SimX with threads per warp, issue width and accumulators as build parameters; its sweeps find that WMMA's speedup over SIMT peaks at 16 threads per warp and that, at 32 threads, issue widths beyond four add no meaningful speed (2026-12-19: at K 1024 IW 8 is 2.16× vs IW 4 2.15×, so not "no speed"; reviewer W1: speedups are over SIMT at the same thread count, not absolute speed; "stops buying speed" and "practical optimum" retired), 2:4 sparsity speeding up the asymmetric configurations, more accumulators cutting long-reduction cycles; on SimX WGMMA speeds up six inference workloads 2.04× over dense WMMA in geometric mean, sparse WGMMA 2.71× (2026-12-19: "end-to-end" dropped, the workloads are single layers).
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
  - Message: FourShadow (verbatim opener) implements WMMA, WGMMA (operands from registers and shared memory or shared memory alone; tiles copied from global into shared memory asynchronously by DXA, Vortex's tile-copy engine, which defines DXA by its role, no expansion of the acronym) and 2:4 sparsity on both, in RTL and SimX; threads per warp, issue width, accumulator registers, operand staging and data format are build parameters (no dot-product length: FEDP2K is not designed in the paper; platforms in contribution 2).
  - Floats: Fig. fig:figure_integration (pointer)
  - Numbers: —
  - Cites: vortex
  - Links: → sec:design, sec:methodology
- **[intro-findings]**
  - Message: Widening the tensor core yields diminishing returns: 16 threads per warp give the highest WMMA speedup over SIMT while 32 double the area for a lower one (2026-12-19, reviewer W1; never "widest is not the best", "no wider warp beats 16": 32 threads are 1.69× faster than 16 in absolute cycles); at 32 threads an issue width of eight doubles the tensor-core area of four for no meaningful speedup, while narrower warps still gain from eight (2026-12-19; "practical optimum" retired; "no more speed" → "no meaningful speedup"); 2:4 sparsity speeds up the asymmetric configurations; more accumulator registers cut long-K cycles; on SimX WGMMA speeds up six inference workloads 2.04× over dense WMMA in geometric mean, sparse WGMMA 2.71× (2026-12-19: "end-to-end" dropped, the workloads are single layers).
  - Floats: —
  - Numbers: 10.18× ← eval-fpga-e2e
  - Cites: —
  - Links: → eval-nt-speedup, eval-nt-area, eval-iw-area, eval-sparse-sym, eval-nrc, eval-fpga-e2e
- **[intro-contrib]** (contribution list; 2026-12-19: replaced by the advisor's three items, text verbatim, bold run-in head = text before the first period; Section pointers appended where they cost no line, as the old items had pointers)
  - Message: Three contributions: (1) Characterization of SIMT and tensor-core scaling: the SIMT-only RISC-V GPU's GEMM limits, and tensor-core scaling with warp size, issue width and accumulator capacity; 16 threads per warp give the highest WMMA speedup over SIMT while 32 threads double the tensor-core area, and wider issue gains less as the warp widens (Sections III and VII-A); (2) Architectural analysis of structured sparsity: a register-packing constraint decides whether 2:4 sparsity reduces tensor-core micro-ops; asymmetric configurations halve them for 1.26×–1.86×, symmetric ones keep the dense micro-op count for limited or negative gains (Section VII-A3); (3) A configurable tensor-core research platform: FourShadow, synthesizable and in Vortex, with WMMA, WGMMA and structured sparsity; its configurable RTL and cycle-level simulator explore parameters, hardware cost and application performance together; SimX matches the RTL across 36 cases with a 2.6 % mean absolute cycle error (Section VII-D).
  - Floats: unnumbered footnote (2026-12-19, user text: equal contribution of the first three authors + artifact release promise), \footnotetext issued in main.tex right after \maketitle (before the abstract) so it sits at the foot of page 1, left column (not a float; no longer anchored in this paragraph); Table tab:related_work_comparison no longer pointed to from here (intro-prior keeps its pointer)
  - Numbers: 16 / 32 threads, "doubles the tensor-core area" ← eval-nt-speedup, eval-nt-area (50,566 → 100,770 µm², 1.99×); wider issue diminishing with warp size ← eval-iw-speedup (IW 8 / IW 4: NT 4 1.75–1.80, NT 8 1.26–1.70, NT 16 1.01–1.26, NT 32 0.73–1.00); 1.26×–1.86× asymmetric, symmetric 0.83–1.01× ← eval-sparse-sym (SPARSE_PARITY.md §7.5); micro-op halving / equal count ← design-sp-asym, design-sp-sym; 36 cases, 2.6 % ← eval-rtl-validation (RTLVAL.md §1)
  - Cites: — (rout2026tenfouropensourcefuseddot no longer cited here; the FEDP paragraph of Section V and intro-prior cite it)
  - Links: → sec:motivation (mot-work-per-instr, mot-register-budget, mot-common-cause); → eval-nt-speedup, eval-nt-area, eval-iw-speedup, eval-nrc (item 1); → design-sp-asym, design-sp-sym, eval-sparse-sym (item 2); → sec:design, eval-nt-area, eval-iw-area, eval-ext-area, eval-e2e, eval-rtl-validation (item 3)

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
  - Message: Vortex is an open-source RISC-V GPU released as a full stack of synthesizable RTL, a cycle-level simulator and an LLVM-based compiler, with OpenCL, HIP and Vulkan front ends (the 'prototyped in SimX, then RTL' sentence cut for the 9-page limit, 2026-12-19).
  - Floats: —
  - Numbers: —
  - Sources: master `README.md:5-7` (full stack, SimX, RTL simulator, FPGAs; prototype in SimX then RTL), `:44-48` (OpenCL 1.2, Vulkan, HIP), `:134` (VOLT); pinned `hw/syn/{altera,xilinx,synopsys,yosys}` [S]
  - Cites: vortex, 10.1145/3771775.3786275 (VOLT)
  - Links: ← bg-roadmap
- **[bg-vortex-hierarchy]**
  - Message: A Vortex processor nests cores in sockets and clusters, each core runs NW warps of NT threads and issues from IW warps per cycle, NT sets the width of every per-thread structure (the register-file / LSU examples cut for the 9-page limit, 2026-12-19), and all of these are build-time parameters.
  - Floats: —
  - Numbers: — (symbols NT, NW, IW defined here)
  - Sources: pinned `hw/rtl/VX_socket.sv:142-148,194-196` (I- and D-cache clusters per socket), `VX_cluster.sv:211-237` (L2 per cluster), `VX_config.toml:4-6,47-55,92` [S]
  - Cites: —
  - Links: → sec:bg_issue (issue slots), bg-nv-config
- **[bg-platform]** (II-B "Vortex as a Research Platform", `sec:bg_platform`; opener, no head; split into three run-in paragraphs 2026-12-12, co-worker comment #4, same content, the frame's list now carried by the heads)
  - Message: Prior work uses Vortex in three ways (the 'Because every layer of Vortex is open' clause cut for the 9-page limit, 2026-12-19).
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
  - Message: Vortex's RTL is synthesized on its own (32 cores on a Stratix 10), beside a NOEL-V multicore in METASAT, and in e-GPU's 16 nm compute units (VCU118 board and 'ultra-low-power devices' cut for the 9-page limit, 2026-12-19).
  - Floats: —
  - Numbers: 32 cores on Stratix 10 ← vortex (MICRO'21 abstract); 16 nm ← e-GPU arXiv 2505.08421 abstract
  - Cites: vortex, bonet2025metasat, machetti2025egpu
  - Links: —
- **[bg-platform-dse]** "Design-space exploration."
  - Message: Vortex serves design-space exploration (Pu et al. hardware vs software warp-level features, Han et al. CUDA through SPIR-V and OpenCL, VortexSynth benchmarks on SimX) (the closing pointer to Section IV cut for the 9-page limit, 2026-12-19; Related Work follows).
  - Floats: —
  - Numbers: —
  - Sources (all three run-in paragraphs): Gouk et al.: HotStorage'24 abstract (CXL root ports, controller at RTL level) + CXL-GPU (arXiv 2506.15601v1 = IEEE Micro 45(6)) "our controller's RTL design was embedded" in Vortex; Sarda et al. arXiv 2512.00032 abstract, §VI-1 (extensions in the cycle-accurate model and the RTL), §VI-4 (Vortex RTL ported to ASIC); METASAT arXiv 2502.21027 abstract + §II (VCU118, one compute unit, 4 warps, 4 threads), OSSMPIC 2025 workshop; e-GPU arXiv 2505.08421 abstract + §III-A ("The compute unit is based on the Vortex core"); Pu et al. arXiv 2505.03102 abstract; Han et al. arXiv 2109.00673 §1 (CUDA → NVVM → SPIR-V → POCL → RISC-V GPU), Table 2 (Vortex v0.2.2); VortexSynth arXiv 2610.12661 abstract + §3 (Vortex candidates run on SimX). Skybox (ASPLOS'23) still omitted: no readable primary source states its Vortex basis (par.nsf.gov 10518427 is the Vortex MICRO'21 paper; web.archive.org unreachable)
  - Cites: pu2025warplevel, han2021cuda, pu2026vortexsynth
  - Links: — (tensor-core work on Vortex: Virgo, CoopWarp, Ten-Four, RoadBlock live in sec:related)
- **[bg-nv-frame]** (II-C "Vortex and NVIDIA GPUs", `sec:bg_nvidia`; opener, no head)
  - Message: Vortex adopts the SIMT programming model of NVIDIA GPUs but not the machine beneath it, which differs in ISA, registers per thread and configurability.
  - Floats: —
  - Numbers: —
  - Sources: [WF] §C items 1, 3 (abstractions borrowed on purpose); [PR] §2
  - Cites: —
  - Links: → bg-nv-isa, bg-nv-registers, bg-nv-config
- **[bg-nv-isa]** "ISA."
  - Message: Vortex runs standard RISC-V with its GPU instructions in the custom opcode space and resolves hazards with a hardware scoreboard, whereas NVIDIA's documented ISA is the virtual PTX and its machine instructions carry compiler-set scheduling fields (the SASS-documentation clause and the closing timing sentence cut for the 9-page limit, 2026-12-19).
  - Floats: —
  - Numbers: 16 B per SASS instruction [M, sm_120 and sm_90, PR §3.1]; 4 B per Vortex instruction [M, P4 §1, RVC off]; control fields [R Huerta, Turing/Ampere; validated on sm_120/sm_90, PR §3.2]
  - Cites: nvidia2026ptxisa (Section 1.1), 10.1145/3725843.3756041 (Huerta) (nvidia2026binutils no longer cited since 2026-12-19)
  - Links: —
- **[bg-nv-registers]** "Registers per thread."
  - Message: A RISC-V thread has a fixed 32 + 32 registers that Vortex builds for every warp, against up to 255 allocated from a shared per-SM file on NVIDIA, and on the same GEMM source this budget alone sets where register tiling stops.
  - Floats: —
  - Numbers: 32 int + 32 FP [S, `VX_gpu_pkg.sv:52-65`, `VX_opc_unit.sv:49`]; 255 per thread, 64K per SM ← nvidia2026cudaguide Table 34; 16×8 tile = 128 accumulators, 255 regs, no spill [M, T1 sm_120]; Vortex 4×4: 29/29 int + 32/32 FP, 48/41 spill ld/st (FP 10/10) [M, T1/P4 §1]; 8×4: FP 157/160 spill ld/st [M, T1] — text says the FP file fills at 4×4 and the compiler spills beyond it (2×2: 15 FP regs, integer spills 11/12 already; not printed; "spills at 4×4" dropped 2026-12-14 because the 4×4 kernel of Fig. 1(b) does not spill: 0.01 %, TILESWEEP_NS_TABLES.md T3) [M, T1]; NVIDIA maxrregcount 32 at 4×4: 160 B spill stores, 8×4: 1004 B [M, T1]
  - Cites: nvidia2026cudaguide
  - Links: → mot-setting (thread tile defined there; Background uses it with a forward pointer); mot-register-budget owns the spills, the loaded words and the register reads of the measured kernels (no datum repeated)
- **[bg-nv-config]** "Configurability."
  - Message: The warp shape and issue width of Vortex are build-time parameters, whereas every NVIDIA warp has 32 threads and each chip fixes its SM organization (the 'one design point / warp shape as a parameter' clause cut for the 9-page limit, 2026-12-19).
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
Fig. 2(b); peak 16 FLOP/cycle. mot-simt-gap (2026-12-18) uses the evaluation core's SIMT roofline point instead: Part 4 `results/EVAL_DEFAULT_DATA.md`
(item 9.13, roofline-points table), `eval_default.json` key roof, `00_doc/issue_gap_study/FINDINGS2.md` §5; figure `figures/evaldef/paper/fig1_roofline_motiv.pdf`
(`compact_figs.py fig1_motiv`, workspace cc9feff7), copied as `fig/roofline_512.pdf`.
Rule (user via main, 2026-12-12): the paper never mentions load width or wide loads, the fetch L0, FPU-queue or flags changes, or
any version history; numbers are those of the default setting (the `-wide` builds). Rule (user, 2026-12-16): never print 61.2 %, never
"fastest" kernel, no scalar-vs-wide, no kernel development history ("variants", "re-run", "new kernel"); the kernel is "tuned following
CUTLASS" and only the ideas CUTLASS has are attributed to it; no citation of the upstream sgemmx kernel (PR #633).
Rule (user, 2026-11-23): one point = one paragraph = one message and its own data; no datum appears in two point paragraphs.
Selection rule: only inefficiencies a SIMT design cannot tune away are points; the tunable limits form the baseline.

- **[mot-setting]** (opener, no head)
  - Message: A 128×128×512 GEMM reaches a small share (44 %) of SIMT-only Vortex's lane peak, so the section first tunes away what can be tuned and then measures three inefficiencies that remain (work per instruction, register budget, narrow weights in decode GEMV); it defines GEMV at first use (the general matrix-vector multiplication of LLM decode, which generates one token at a time) and the thread tile (each thread computes a block of r rows and c columns of the output, so a larger tile reuses each loaded element in more MACs); r and c are defined here, and the Motivation never uses c for the accumulator. The kernel itself is described in mot-tuned-baseline.
  - Floats: Fig. fig:roofline (first cite, Fig. 1: "44 % of the peak, far below a tensor core"; 2026-12-18, so that Fig. 1 is cited before Fig. 2); Table tab:config (pointer: the reference core is simulated in SimX with the default memory of Table II; first cite stays bg-nv-config)
  - Numbers: 8 threads, 4 warps, IW 1, peak 16 FLOP/cycle [S]; memory = Table II default (runs override only NT/NW/IW/LDST_WIDE/GPR banks; a699cfa5e and ba616b739 share the VX_config.toml memory keys and the SimX cache/DRAM sources) [S]; 44 % (43.53) ← acct["nt8-w4-iw1-wide|nsa"] (NT4)
  - Cites: —
  - Links: → mot-tuned-baseline, mot-work-per-instr, mot-register-budget, mot-gemv-bytes; → mot-simt-gap (Fig. 1)
- **[mot-tuned-baseline]** "Tuned baseline."
  - Message: The GEMM kernel is tuned following CUTLASS (thread block → warp → thread tiles, per-thread outer products in registers, double-buffered register operands loading the next K step during the current one); the kernel also fixes its registers over the register banks and loads directly from global memory (not CUTLASS ideas). Sixteen warps remove the FPU dispatch-credit limit (44 → 57 %), and A stored K-major (column-major, untimed host transpose), as CUTLASS keeps A in shared memory, cuts a thread's load instructions per MAC (about 60 %); an ideal SIMT core issuing every cycle would stop at 79 %, the kernel's FMA share (FMA defined here), the hatched "Ideal SIMT" bar of Fig. 2(a); the tuned core issues in only 76 % of the cycles (79 × 0.76 ≈ 60), losing the rest to register-bank conflicts and per-thread loads; 16 banks only shift the loss to load-unit credits (13 / 10 / 26 % kept in the source comment only). This tuned core (16 warps, 4 banks) is the baseline for the rest of the section, GEMV included, and the evaluation uses the same SIMT kernel (`% TODO(main)`: the evaluation's SIMT baseline must be re-measured with `sgemmx_nosmem`, BASELINES_BRANCH).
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
  - Links: ← mot-tuned-baseline (per-thread loads), mot-work-per-instr, mot-register-budget, mot-gemv-bytes; → mot-simt-gap (next ¶, the section's last); → sec:design, sec:eval_threads, sec:eval_iw, sec:eval_nrc, sec:eval_sparse (gaps: plan §4, `% TODO(main): motivation→eval links (loads, bytes) to revisit`; no WGMMA ± DXA load counts in the evaluation)
- **[mot-simt-gap]** "SIMT gap." (new 2026-12-18, the section's last paragraph; user-approved draft via main)
  - Message: On the roofline of the larger evaluation core (Fig. 1; setup stated once, in eval-roofline / sec:eval_roofline, not repeated here), the tuned SIMT kernel sits right of the SIMT ridge, so DRAM does not bind it, yet it reaches only 147 of its 256 FLOP/cycle, limited by its instructions; a tensor core raises the core's peak to 2,048, 13.9× above the kernel, a distance we call the SIMT gap; at the kernel's arithmetic intensity the DRAM roof stops at 470, so closing the gap needs both more MACs per instruction and more reuse per DRAM byte, which tensor cores provide (FourShadow not named again: mot-common-cause names it once).
  - Floats: Fig. fig:roofline (Fig. 1, the vertical "SIMT gap" arrow from point 1 to the 2,048 level)
  - Numbers: SIMT peak 256 = 32 threads × IW 4 × 2 FLOP, 16× the reference core's 16 (8 × 1 × 2) [D]; AI 7.35 FLOP/DRAM byte, 147 FLOP/cycle (147.4) ← EVAL_DEFAULT_DATA.md item 9.13 + roofline-points table, eval_default.json roof [M]; SIMT ridge 256/64 = 4 [D]; 2,048 tensor peak [S]; 13.9× = 2048/147.4 [D]; DRAM roof at AI 7.35 = 64 × 7.35 = 470 [D]; (57.6 % = 147.4/256, FINDINGS2.md §5, comment only — eval-roofline-gap prints 50–58 %)
  - Cites: —
  - Links: ← mot-setting (Fig. 1), mot-common-cause; → sec:eval_roofline (eval-roofline: the core's setup, the tensor-core points), eval-roofline-gap (SIMT's 88 % non-FMA issue)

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
  - Message: Three lines of work have built matrix units on Vortex: Virgo a cluster-level Gemmini array, CoopWarp a tensor core in the SIMT core (SimX) whose warps share an accumulator buffer, and Ten-Four (extended by RoadBlock) a fused dot-product unit for Vortex.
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
  - Message: This paper addresses both limitations: FourShadow derives its tensor core from the characterization of the SIMT-only core in Section III and builds it inside the core pipeline with WMMA, warp-group MMA and 2:4 sparsity, in both RTL and SimX.
  - Floats: Table tab:related_work_comparison (FourShadow row)
  - Numbers: —
  - Sources: sec:motivation; Table I FourShadow row (Level Core, RTL ✓, Cycle sim. ✓, Warp-group MMA ✓, 2:4 ✓)
  - Cites: —
  - Links: ← rel-limit-motivation, rel-limit-implementation; → sec:motivation, sec:design

## V. FourShadow Design  (hpca2027-latex-template/3_methodology.tex)
Captured 2026-11-29 from the source, then changed (user via main): V-G "Programming Model" and its figure (fig:sw_integrationv4,
Fig. 6; PDF stays in fig/) removed with its paragraphs (exposed primitives, metadata packing, operand and metadata delivery, tile
stride) and the commented-out ISA table and encoding text; the tile-stride fact moved into design-wg-buffers as one sentence; the
roadmap now ends at sec:design_sparse; 2026-12-17 (user): Overview first (V-A), then Base Tensor Core (V-B), Issue Width (V-C), Shared Memory and DXA (V-D), Warp-group (V-E), Sparse (V-F), design text only reordered; the overview no longer points to a programming model; the sparse-B reason stays inline; 2026-12-19 (user): V-A Overview removed, its paragraph merged into design-roadmap, so Base Tensor Core is V-A … Sparse V-E; 2026-12-19 (user): FourShadow is the whole tensor core of the Vortex SIMT core (WMMA, warp-group and sparse tensor cores), only its FEDP units come from Ten-Four, so V-A is renamed "WMMA Tensor Core" and "base tensor core" is retired
("the four registers a micro-op names", spelled out as A, B, C, D in design-sp-sym).

- **[design-roadmap]** (section opener, no head; absorbed the former design-overview paragraph and its V-A "Overview of FourShadow" subsection, user 2026-12-19)
  - Message: FourShadow is the tensor core of each Vortex SIMT core, with three parts shown in the datapath figure: the WMMA tensor core, the warp-group tensor core, which reads its operands from shared memory through the Warp-Group Tile Buffer Subsystem, and the sparse tensor core with 2:4 sparsity; only its fused dot-product (FEDP) units come from prior work (Ten-Four; FEDP is defined here); the section describes the WMMA tensor core and its concepts, then the issue width with warpgroups and shared memory, then the other two parts.
  - Floats: Fig. fig:figure_integration (figure*, source at the start of Section IV, 2_5_related_work.tex)
  - Numbers: —
  - Cites: rout2026tenfouropensourcefuseddot (FEDP units; also design-tcu-fedp)
  - Links: → sec:bg_tcu … sec:bg_smem, sec:design_wgmma … sec:design_sparse, design-wg-*, design-sp-*
- **[design-tcu-unit]** (V-A "WMMA Tensor Core", `sec:bg_tcu`)
  - Message: The WMMA tensor core executes WMMA in the TCU, a functional unit in each core's execute stage that shares the core's front end, register file, shared memory and caches (the TCU also holds the warp-group and sparse parts; TCU area in VI-C/VII covers them).
  - Floats: fig:figure_integration (cited)
  - Numbers: —
  - Cites: —
  - Links: → design-roadmap
- **[design-tcu-wmma]**
  - Message: WMMA computes D = AB + C on a grid of FEDP units (acronym defined in design-roadmap), each computing one output element (Eq. eq:fedp).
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
  - Message: The WMMA tensor core uses 24 of the 32 floating-point registers, eight each for A, B and C/D, and a tile is what one WMMA covers within that budget.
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
- **[design-wg-warpgroup]** (V-D "Warp-group Tensor Core", `sec:design_wgmma`) "Warpgroup and tensor blocks."
  - Message: WGMMA lets the warps of a warpgroup compute one matrix product, each warp on its own tensor block; all warps read the same B, so the warpgroup extends the tile in M only, to 2·IW·tcM rows.
  - Floats: Fig. fig:wgmma_operation (first cite; float restored 2026-12-12 with a minimal caption; since 2026-12-18 its source sits after design-wg-tile so it is met on p. 6 and lands at p. 6 L top, user; p. 7 L on 2026-12-17)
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
- **[design-wg-sync]** "Synchronous WGMMA." (co-author text, 88fb8e9; entry synced from the tex 2026-12-19; replaces design-wg-consistency, design-wg-fedp2k, design-wg-fedp2k-modes)
  - Message: Each warp's sequencer expands its own WGMMA; a synchronous WGMMA locks the issue slot from its first to its last micro-op, a lockstep gate lets one CTA own the shared B buffer, and copy and compute alternate.
  - Floats: fig:figure_integration (Lockstep block), fig:wgmma_operation(b) top
  - Numbers: —
  - Cites: —
  - Links: —
- **[design-wg-async]** "Asynchronous WGMMA." (co-author text, 88fb8e9; synced 2026-12-19)
  - Message: Asynchronous WGMMA follows Hopper's fence / mma_async / commit_group / wait_group sequence; WG_ARRIVE and a ping-pong turn gate grant a warpgroup the tensor core, only the closing WGMMA locks the issue slot, and gang fire lets one B fetch serve all tensor blocks.
  - Floats: fig:wgmma_operation(b)
  - Numbers: —
  - Cites: —
  - Links: —
- **[design-wg-alternatives]** "Explored alternatives."
  - Message: The evaluation also covers an eight-cycle FEDP pipeline and descriptors held in the TCU SRAM (TODO(ispass) on both).
  - Floats: —
  - Numbers: four → eight cycles
  - Cites: —
  - Links: → sec:eval_wgmma
- **[design-sp-def]** (V-E "Sparse Tensor Core", `sec:design_sparse`) "2:4 Structured Sparsity."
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
Rules (user via main, 2026-11-29, ISPASS redirect): no NVIDIA comparison; 2026-12-19 (user): the H100 sentence (meth-h100) deleted, no H100
measurement is printed anywhere (Fig. fig:nrc_h100 plots FourShadow only; the label/file name is invisible); the RTX 5080 column and the warp-level comparison are gone; the ASIC setup moved here from the Evaluation.

- **[meth-platform]** (section opener, no head)
  - Message: FourShadow is implemented in Vortex's RTL and in SimX, its cycle-level simulator; performance is measured in SimX processor cycles, and the RTL, simulated with Verilator, validates SimX (VII-D).
  - Floats: —
  - Numbers: —
  - Cites: vortex
  - Links: → eval-rtl-validation (sec:eval_validation)
- **[meth-config]** (VI-A "Hardware Configuration", `sec:method_hw`)
  - Message: Table II lists the single core's configurations; configurations are named (IW-x, NW-y), NRC is a kernel parameter; memory is the Vortex default, whose parameters Table II lists (2026-12-18: prose specs moved into the table).
  - Floats: Table tab:config (first cite; FourShadow only, two parameter/value pairs per row, one column wide; 2026-12-17: NW 4–64, the FEDP-width row replaced by "Shared mem. 64 KB"; 2026-12-18: memory rows L1 D-cache / L2 / DRAM and the SimX core clock added, "Clock freq." renamed to the synthesis clock)
  - Numbers: N = 2 NRC (Eq. eq:wg_tile); 128 threads, N/2 = NRC accumulators ← PTX ISA; table memory rows ← perf/wgmma ba616b739 VX_config.toml (part4 build/vortex-evaldef): DCACHE 16 KB, 4 ways, 64 B line, MSHR 16 per bank (clamp floor, latency 0), L2 off, 2 HBM2 channels, 800 MT/s = 2 × 400 MHz core clock, 2 × 16 B × 800 / 400 = 64 B/cycle (EVAL_DEFAULT_DATA.md item 9.1)
  - Cites: nvidia2026ptxisa, 10.1145/3771775.3786275 (VOLT, in the table)
  - Links: → eval-nrc
- **[meth-sweeps]** (VI-B "Software Configuration", `sec:method_sw`)
  - Message: The design-space sweeps run 128×128×K GEMMs, change one parameter at a time (the issue-width sweep scales the warps per core with it, NW = 4 IW) and report speedups from total kernel cycles; the kernels are a register-tiled SIMT FP32 kernel without shared memory, a dense or 2:4 sparse WMMA kernel loading fragments from global memory, and a WGMMA kernel staging tiles through a four-stage DXA ring (asynchronous, with a synchronous variant). The 256/512 and skinny repeats (old tree, no printed result) were dropped 2026-12-17.
  - Floats: —
  - Numbers: K ∈ {128…1024}; kernels sgemmx_nosmem, sgemm_tcu_x, sgemm_tcu_x_sp, sgemm_tcu_wg_pp (STAGES 4, PP_SYNC) ← EVAL_DEFAULT_DATA.md header
  - Cites: —
  - Links: → every eval sweep
- (meth-h100 removed 2026-12-19, user: "delete the H100 sentence"; no other paragraph referred to it)
- **[meth-asic]** (VI-C "ASIC Synthesis", `sec:eval_asic`, moved from the Evaluation)
  - Message: The whole core is synthesized in ASAP7 at 1 GHz (flip-flop register file), as a threads-per-warp sweep and a feature ladder, and every core meets timing.
  - Floats: —
  - Numbers: Design Compiler X-2025.06-SP1, ASAP7 7.5-track LVT TT, 1 GHz; sweep 16 warps IW 1; ladder NT = NW = IW = 4; eight cores meet 1 GHz ← fig/src/asic_runs.csv, asic_e3d_breakdown.csv (master 39e76eefa)
  - Cites: —
  - Links: → eval-nt-area, eval-ext-area; ← intro contribution (sec:eval_asic)

## VII. Evaluation  (hpca2027-latex-template/4_eval.tex)
Rules (user via main, 2026-11-29): characterization of a SIMT tensor core on Vortex on its own terms; Q1 dropped; no answer boxes. 2026-12-17
(user, default-hw branch): every VII-A/VII-B number from Part 4 results/EVAL_DEFAULT_DATA.md + eval_default.json (upstream perf/wgmma
ba616b739, toolchain v3.0.1, default memory, one core); kernels SIMT, WMMA D1, sparse WMMA, WGMMA; no FEDP2K, no sparse WGMMA, no TCU queue
depth, no wide loads, no fix/re-run wording; key numbers only (one or two per sentence); each edited subsection at 70–80 % of its words or less.
Structure: A (threads, issue width, sparse) · B "Tensor-Core Performance and Cost" (roofline, NRC, area; label sec:eval_wgmma kept because
design-wg-buffers cites it) · C FPGA. Removed headings: "Tensor-Core Extensions" (sec:eval_sparse; Motivation now cites sec:eval_sparse_sym)
and "Tensor Core Design Space Exploration". Do-not-touch (others own): Fig. fig:asic_area, fig:nrc_h100 + eval-nrc, eval-ext-area, the FPGA
subsection, meth-asic, the design text.

### A. Scaling Across the SIMT Hierarchy (`sec:eval_hierarchy`; A.1 Threads/Warp `sec:eval_threads`)
- **[eval-nt-speedup]**
  - Message: At (IW-1, NW-4), 16 threads per warp give the highest WMMA speedup over the SIMT FP32 kernel in every row, and 32 threads fall below 16 in every row.
  - Floats: Fig. fig:threads_sweep(a) (first cite; compact Fig. 6 from part4 figures/evaldef/paper/fig6_compact.pdf)
  - Numbers: FP8 peak 10.82× ← EVAL_DEFAULT_DATA.md items 6.4–6.7 (NT 16 best 12/12, NT 32 < NT 16 12/12)
  - Cites: —
  - Links: ← abstract, intro-findings, intro-contrib (threads per warp)
- **[eval-nt-wgmma]** (replaces eval-nt-block, 2026-12-17)
  - Message: The 16-thread peak is a WMMA result: a stream of back-to-back WGMMAs at (IW-4, NW-4) gains throughput per thread up to 32 threads.
  - Floats: Fig. fig:wg_nt_sparse(a) (first cite; compact Fig. 7)
  - Numbers: SS, NRC 32: 1.59 → 3.18 MACs/cycle/thread from 8 to 32 threads (2.69 at 16 not printed) ← EVAL_DEFAULT_DATA.md item 7.1 (evaldef-stream-20261217)
  - Cites: —
  - Links: ← eval-nt-speedup
- **[eval-nt-area]** (area clauses untouched; only the speedup trend updated)
  - Message: Thirty-two threads spend twice the TCU area of 16 for a lower speedup over SIMT (Fig. asic_area(a)); "no wider warp beats 16 threads" retired 2026-12-19 (reviewer W1: absolute cycles favour 32): the TCU grows at every step, the speedup follows only the per-unit dot-product growth. Never "best performance per area".
  - Floats: Fig. fig:asic_area(a) (first cite; do-not-touch; still plots the earlier speedups, `% TODO(fig8)`)
  - Numbers: TCU ×1.95 / ×3.43 / ×2.00, 91.7 kµm² ← fig/src/asic_runs.csv; BF16 speedup −8–17 %, ×1.65–1.96, −15–30 % ← EVAL_DEFAULT_DATA.md items 6.8–6.10
  - Cites: —
  - Links: ← meth-asic, intro-contrib (RTL area)
### A.2 Warps/Warpgroup (Issue Width) (`sec:eval_iw`)
- **[eval-iw-speedup]**
  - Message: With 4·IW warps per core, BF16 WGMMA speeds up with every doubling of the issue width, eight still 1.26–1.64× over four; instruction issue does not limit the kernel (scheduler busy 10–26 % of cycles at IW 4 and 8). The area argument for IW 4 stays in eval-iw-area.
  - Floats: Fig. fig:iw_sweep(b)
  - Numbers: IW 2 1.59–1.95×, IW 4 2.29–3.88×, IW 8 2.89–5.65×; IW 8 over IW 4 1.26–1.64× ← EVAL_DEFAULT_DATA.md items 6.11–6.15, eval_default.json fig6b (`% TODO(fig6b)`: K 128 cells STAGES 2, NT 32 IW 8 cell on 128 KB); scheduler busy 10–26 % ← item 6.18 (evaldef-iwp1-20261217)
  - Cites: —
  - Links: → eval-iw-area; ← intro-findings, intro-contrib
- (eval-iw-issue deleted 2026-12-17: front-end cause refuted, scheduler busy 10–26 %, item 6.18; it described an older kernel)
- **[eval-iw-area]** (area clauses untouched)
  - Message: Each issue slot adds a tensor block (estimated TCU 100.8 → 201.5 / 403.1 / 806.2 kµm² at NT 32); at 32 threads IW 8 doubles the estimated TCU of IW 4 for 0.73–1.00× of its speed, so for K ≥ 512 four is the widest issue width whose added area still buys speed; warps of 4 and 8 threads still gain 1.26–1.80× from eight (Fig. iw_sweep(b)). (2026-12-19; "practical optimum" retired; "estimated" kept by user decision.)
  - Floats: Fig. fig:asic_area(b) (do-not-touch; still plots the earlier speedups, `% TODO(fig8)`)
  - Numbers: 58.6 / 115.6 / 230.6 kµm², estimated 455–462 at IW 8 ← fig/src/asic_area_speedup.py (b); 1.42–1.48× ← eval_default.json fig6b NT 16
  - Cites: —
  - Links: ← eval-iw-speedup; ← abstract, intro-findings, intro-contrib (RTL area)
### A.3 Sparse Tensor Cores (`sec:eval_sparse_sym`; moved to the end of A, 2026-12-17)
- **[eval-sparse-sym]**
  - Message: Sparsity speeds up the asymmetric 2:4 layouts in every cell because their micro-ops halve with every FEDP unit active; symmetric layouts run close to dense (dense micro-op count), the 4-thread cells held below dense by 3–6 % extra metadata instructions; the measured speedups follow these micro-op counts (sec:design_sparse, cited earlier in the ¶), which confirms the sparse datapath (2026-12-18).
  - Floats: Fig. fig:wg_nt_sparse(b) (compact Fig. 7, panel "2:4 sparse over dense WMMA"; cells = dense ÷ sparse cycles, > 1 = sparse faster; caption "Speedup of 2:4 sparse over dense WMMA", 2026-12-18)
  - Numbers: 128×128×K, (IW-1, NW-4): asym 1.26–1.86×, symmetric 0.83–1.01× (NT 4 0.83–0.88, NT 16 0.87–1.01 in the source comment); 3–6 % ← SPARSE_PARITY.md §7.5 = EVAL_DEFAULT_DATA.md items 7.8–7.11. Mechanism: design-sp-asym / design-sp-sym
  - Cites: —
  - Links: ← abstract, intro-findings, intro-contrib; ← sec:design_sparse; ← mot-close (Motivation cites sec:eval_sparse_sym)

### B. Tensor-Core Performance and Cost (`sec:eval_wgmma`)
- **[eval-roofline]** (B.1 "Roofline Model Performance Analysis", `sec:eval_roofline`)
  - Message: Tensor cores turn the instruction-bound SIMT kernel into a DRAM-bound one: the four tensor-core points lie left of the tensor ridge, and WMMA, sparse WMMA and async WGMMA draw the same 32–33 B/cycle, so WGMMA's 2.91× over WMMA matches its 2.9× higher arithmetic intensity (tile reuse from shared memory vs fragments in 24 of 32 FP registers loaded from global memory); sync WGMMA moves the same bytes 2.43× slower, so the gain needs the asynchronous copy. (2026-12-18 rewrite; setup points to Table II.)
  - Floats: Fig. fig:roofline (Fig. 1 since 2026-12-18: float moved to the Motivation, first cited in mot-setting; this ¶ cites it back and keeps the only statement of the core's setup); Table tab:config (core and memory)
  - Numbers: 512³ FP16, 32 threads, 64 warps, IW 4, four DXA workers, 64 KB, 64 B/cycle; B/cycle D1 33.0, S3 31.9, async 33.2 (= FLOP/cycle ÷ AI: 323.3/9.79, 365.5/11.45, 942.0/28.41); 2.91× = 942.0/323.3 vs AI 28.41/9.79 = 2.90×; 2.43× = 942.0/388.4 ← EVAL_DEFAULT_DATA.md items 9.1–9.6, 9.13, roofline-points table; FINDINGS2.md §2 (B/cycle table); 24 of 32 registers ← design-tcu-regmap
  - Cites: —
  - Links: → eval-roofline-gap; ← design-tcu-regmap (24 registers); ← mot-simt-gap (points here for the setup)
- **[eval-roofline-gap]** (new 2026-12-18, no head)
  - Message: Four of the five points reach 50–58 % of their roof, and each gap lies in a platform part outside the tensor core: SIMT's non-FMA issue (88 % of its gap), the DRAM model for dense and sparse WMMA (a pure read stream reaches 43.7 of 64 B/cycle; more misses in flight 1.19× for dense WMMA), DXA reads in flight then DRAM for async WGMMA (8 reads per worker; 32 give 1.18×); sync WGMMA reaches 22 % at 13.7 B/cycle because each step waits for its copy and barriers.
  - Floats: Fig. fig:roofline
  - Numbers: 57.6 / 51.6 / 49.9 / 51.8 % of roof, sync 21.5 %; 88 %; 43.7 B/cycle; 1.19×; 8 reads, 1.18×; 13.7 B/cycle ← 00_doc/issue_gap_study/FINDINGS2.md §2, §3, §5; explainers/roofline_gap_default.html §2, §5
  - Cites: —
  - Links: ← eval-roofline
- **[eval-nrc]** (B.2 `sec:eval_nrc`, do-not-touch, moved only)
  - Message: More accumulator registers cut the cycles of a long-K GEMM: at K 2048, cycles normalized to NRC 8 at K 64 are 5.52 (NRC 8), 5.09 (NRC 16) and 3.00 (NRC 32).
  - Floats: Fig. fig:nrc_h100 (first cite, unchanged)
  - Numbers: 5.52×, 5.09×, 3.00× at K 2048 ← fig/src/nrc_h100_scaling.csv
  - Cites: —
  - Links: ← meth-platform, meth-config, intro-findings, intro-contrib (accumulator registers), abstract
- **[eval-ext-area]** (B.3 "Area Cost of the Tensor-Core Extensions", do-not-touch, moved only)
  - Message: At 32 threads per warp the WMMA-only TCU is 100,770 µm²; 2:4 sparsity adds 17.8 % (mostly metadata storage and gather logic) and WGMMA 2.9 % (mostly tile buffers). Area only: the power numbers (193.9 mW, +21.8 %, +0.6 %) were removed 2026-12-19 (user).
  - Floats: — (fig:asic_breakdown float is inside a comment block)
  - Numbers: 100,770 µm²; 17,902 µm² (17.8 %), 16,790 µm²; 2,938 µm² (2.9 %), 2,685 µm² ← fig/src/fourshadow_asic_expt3.csv, fourshadow_asic_expt3_breakdown.csv
  - Cites: —
  - Links: ← meth-asic
- (eval-fedp2k entry removed 2026-12-17: FEDP2K is not designed in the paper; its subsection had already left the tex)

### C. End-to-End Evaluation (`sec:eval_e2e`; co-author subsection, entry synced from the tex 2026-12-19)
- **[eval-e2e]**
  - Message: On one FourShadow core, six inference workloads (CNN, NeRF, MoE, Llama-3.2-1B prefill and decode, GCN; FlashAttention removed 2026-12-19, user option C) run 1.01× (sparse WMMA), 2.04× (WGMMA) and 2.71× (sparse WGMMA) faster than WMMA in geometric mean; sparse WMMA gains little because it reloads the sparsity mask every step.
  - Floats: Fig. fig:akili_e2e (first cite)
  - Numbers: 1.01 / 2.04 / 2.71× (1.013 / 2.037 / 2.706, asserted) ← fig/src/akili_e2e_speedup.py (co-authors' run logs; six workloads)
  - Cites: —
  - Links: ← abstract, intro-findings, intro-contrib (six inference workloads), concl (geomeans)

### D. Simulator Validation (`sec:eval_validation`, new 2026-12-19)
- **[eval-rtl-validation]**
  - Message: SimX, FourShadow's cycle-level simulator, matches a Verilator simulation of the RTL within 2.6 % on average and 9.2 % at most, with identical instruction counts in all 36 cells and all 70 grid ratios within 10 %, within the range of published simulators (15 % / ≤ 5 % against RTL, 7–15 % against silicon).
  - Floats: Table tab:rtlval (first cite; source before the paragraph, `[t]`; dense / sparse WMMA and async WGMMA × NT 4–32 × IW 1/2/4, NW = 4 IW, BF16)
  - Numbers: 2.6 / 9.2 % / 36 cells / 70 ratios within 10 % ← Part 4 results/RTLVAL.md §1, §6b and RTLVAL_TABLES.md "Paper table view"; 15 % ← STONNE arXiv 2006.07137 p. 6; 5 % ← SCALE-Sim v3 arXiv 2504.15377v2 p. 10; 7–15 % ← Endo SAMOS'14 p. 6 (7.4 %), LLMCompass ISCA'24 p. 1084 (10.9 %), COCOSSim ISPASS'25 p. 179 (13 %), Accel-Sim ISCA'20 p. 479 (15 %)
  - Cites: stonne, scalesim3, endo2014gem5, llmcompass, cocossim, accel-sim
  - Links: ← rel-prior / Table I (FourShadow has RTL and a cycle-level simulator); ← intro-contrib item 3
  - Cut for the 9-page limit (2026-12-19, not printed): the setup sentence (kernel sizes, BF16, NW = 4 IW; in the table's `% Source`), the ratio kinds, and the largest-error sentence (dense NT 32 IW 2: 23 % longer SimX memory latency at an equal request count).

(FPGA Design Flow subsection, eval-fpga-setup and eval-fpga-e2e: commented out in the tex by the co-authors on 2026-12-18; their former entries are in git history.)

## Float map (Section III)
| float | label | source | first-citing id | lands |
|---|---|---|---|---|
| Fig. 1, one-column `figure` `[t]`, `fig/roofline_512.pdf` (Part 4 `fig1_roofline_motiv.pdf`, 252 × 116 pt; caption "Roofline of a $512^3$ GEMM on one core (tensor cores FP16, SIMT FP32).") | fig:roofline | 2_3_motivation.tex, after mot-setting (moved from 4_eval.tex VII-B, 2026-12-18) | mot-setting (again mot-simt-gap; cited back by eval-roofline) | PDF p. 3 top of the left column (source met in p. 3 L, where the opener ends) |
| Fig. 2, one-column `figure` `[t]`, (a)(b) side by side, legend of (b) on top, `fig/motiv_simt3.pdf` (script `fig/src/motiv_simt3.py`; 252 × 99 pt; panel (c) and the binding-limit labels of (a) removed, user via main 2026-12-14) | fig:motiv_simt | 2_3_motivation.tex, after mot-gemv-bytes (moved there 2026-12-19, user: Fig. 2 in p. 3 R; after mot-work-per-instr it was met in p. 3 L and stacked under Fig. 1) | mot-tuned-baseline ((b) mot-work-per-instr) | PDF p. 3 top of the right column (build 2026-12-19). |

## Float map (Section IV)
| float | label | source | first-citing id | lands |
|---|---|---|---|---|
| Table I, one-column `table`, placement `[t]` | tab:related_work_comparison | 2_5_related_work.tex, right after the IV heading (moved from the end of the section, 2026-12-18) | rel-prior (the Introduction cites it first) | PDF p. 4 top of the left column since the 2026-12-18 roofline move (Section IV now starts on p. 4 L; was p. 3 R top, user 2026-12-18) |
| (the tiling figure is Fig. 4, see the Sections V–VII map) | fig:tiling_equations | — | design-tcu-tile | — |

## Float map (Sections V–VII), build 2026-12-18 after the roofline move to the Motivation (11 PDF pages, no cover; References p. 10 L y≈565); rows Fig. 6 onward re-measured 2026-12-19 after the user's five edits (V-A Overview merged, Figs. 2/7/8 moved; References p. 9 R y≈607, body ≈ 8.92)
Every figure before the old Fig. 9 shifted by one number (the roofline became Fig. 1) and about one column later in the page flow (Motivation +1
paragraph + Fig. 1); the user's 2026-12-18 float pages (Fig. 2 → p. 4, Figs. 3/4 → p. 5, Fig. 5 → p. 6, Table II → p. 7 L top) no longer hold.
| float | label | source | first-citing id | lands |
|---|---|---|---|---|
| Fig. 3, figure*, `fig/fourshadow_uarch_v3.pdf` | fig:figure_integration | 2_5_related_work.tex, after Table I at the start of Section IV | intro-fourshadow | p. 5 top (both columns) |
| Fig. 4 | fig:tiling_equations | 3_methodology.tex, after design-tcu-regmap | design-tcu-tile | p. 5 L under Fig. 3 |
| Fig. 5 | fig:figure_register_mapping | 3_methodology.tex, after design-smem-banks in V-C | design-tcu-regmap | p. 6 L top |
| Fig. 6 | fig:wgmma_operation | 3_methodology.tex, after design-wg-tile | design-wg-warpgroup | p. 6 L top (build 2026-12-19; was p. 6 R before the V-A merge shortened the text) |
| Table II | tab:config | 3_methodology.tex, after design-sp-uarch (`[t]`) | meth-config | p. 7 L top |
| Fig. 7 | fig:threads_sweep, fig:iw_sweep | 3_5_experimental_methodology.tex, after meth-platform (`[t]`; moved from the VII-A1 heading 2026-12-19, user: Fig. 7 in p. 7 R) | eval-nt-speedup | p. 7 R top (one column before its first citation on p. 8 L) |
| Fig. 8 | fig:wg_nt_sparse | 4_eval.tex, after eval-nt-area | eval-nt-wgmma | p. 8 L top (user 2026-12-19) |
| Fig. 9 | fig:asic_area | 4_eval.tex, after eval-sparse-sym | eval-nt-area | p. 8 R top (build 2026-12-19) |
| (Fig. 1) | fig:roofline | moved to 2_3_motivation.tex (Section III map) | mot-setting | p. 3 L |
| Fig. 10 | fig:nrc_h100 | 4_eval.tex, after the VII-B2 heading | eval-nrc | p. 9 L top (build 2026-12-19; regenerated 1.85 → 1.2 in tall, fonts ≥ 8 pt) |
| Fig. 11 (six workloads since 2026-12-19, same size) | fig:akili_e2e | 4_eval.tex, after eval-e2e (moved 2026-12-19: after the VII-C heading it was met in p. 9 L and stacked under Fig. 10) | eval-e2e | p. 9 R top (build 2026-12-19) |
| Table III | tab:rtlval | 4_eval.tex, after the VII-D heading (`[t]`) | eval-rtl-validation | p. 9 R under Fig. 11 (build 2026-12-19 after the five edits; References p. 9 R y≈607) |

## VIII. Conclusion  (hpca2027-latex-template/5_conclusion.tex)
- **[concl]** (one paragraph)
  - Message: FourShadow gives Vortex a complete, reconfigurable tensor core; its key is that threads per warp, issue width and accumulators are build parameters changed alone in RTL and simulation; the paper traces Vortex's GEMM inefficiency to one MAC per lane per instruction, adds WMMA and WGMMA with 2:4 sparsity, and finds that widening the tensor core yields diminishing returns (WMMA's speedup over SIMT peaks at 16 threads; at 32 threads IW 8 doubles the area of IW 4 for no meaningful speedup, 2026-12-19); on SimX WGMMA speeds up six inference workloads 2.04× over dense WMMA in geometric mean, sparse WGMMA 2.71×; because FourShadow is open in RTL and simulation, researchers can study alternative instruction encodings, operand delivery, warpgroup scheduling and sparsity formats and measure their cycles and area (reviewer W4).
  - Floats: —
  - Numbers: 2.04× / 2.71× ← eval-e2e (10.18× gone with the FPGA subsection)
  - Cites: —
  - Links: ← intro-contrib
