# Static COHSEX and Γ-only GW of slabs in CP2K: atomic charges in the correction for small q

Inputs, outputs and scripts of the benchmark for the CP2K pull request "Γ-only GW and static COHSEX of slabs: Löwdin instead of Mulliken charges in the correction for small q".

## What is tested

Γ-only GW (G₀W₀, evGW₀) and static COHSEX of slabs (periodic in x and y) use a correction for small q: there the screened interaction W(q) of a layer behaves as 1/q, and this part is added separately. For `METHOD GPW` it is added to the correlation self-energy Σᶜ in the basis of the atomic orbitals. The charge of an orbital product ψ<sub>n</sub>ψ<sub>m</sub> is represented by point charges on the atoms.

In the current CP2K master of 23 December 2026 these atomic charges are Mulliken charges, C<sub>κn</sub>(SC)<sub>κm</sub> summed over the atomic orbitals κ of an atom. They have no upper bound: for high empty orbitals of a diffuse, nearly linearly dependent basis they are much larger than 1 with alternating sign, and Σᶜ of these levels is wrong by up to thousands of eV. Static COHSEX then prints one of these levels as conduction band minimum; with `&COHSEX QP_UPDATE`, which mixes the empty levels, the printed gap is 0.000 eV.

The pull request uses Löwdin charges, from the orthonormal coefficients S<sup>½</sup>C, whose magnitude is at most 1.

The reference is the same calculation with `METHOD GAPW`, where the correction is added in the auxiliary (RI) basis and not in the atomic orbitals, so that no atomic charges are needed.

## Example: hBN monolayer, 6×6 supercell

72 atoms, aug-DZVP-MOLOPT-GTH tier 1, PBE, static COHSEX, 1584 levels.

| Σᶜ (eV) of level (PBE energy in eV) | current CP2K master | with the pull request | GAPW |
|---|---:|---:|---:|
| 143, valence band maximum (−5.822) | 0.012 | −0.001 | −0.021 |
| 147, conduction band minimum (−1.046) | −2.281 | −2.290 | −2.154 |
| 1000 (55.220) | −4.303 | −5.890 | −5.970 |
| 1346 (96.948) | −103.217 | −3.094 | −2.985 |
| 1347 (97.012) | −140.026 | −3.144 | −3.108 |
| 1348 (97.134) | 168.086 | −2.785 | −2.711 |
| **printed gap (eV)** | −26.324 | 8.297 | 8.453 |

Over all 1584 levels, the largest deviation of Σᶜ from GAPW is 269 eV with the current CP2K master and 9.5 eV with the pull request. It is larger than 1 eV for 666 levels with the current CP2K master and for 55 levels with the pull request. Σᶜ of all levels is in `levels/`.

## Findings

- hBN, static COHSEX, printed gap with the current CP2K master → with the pull request: 6×6 −26.324 → 8.297 eV (GAPW 8.453 eV), 4×4 −146.248 → 9.329 eV (GAPW 9.229 eV), 3×3 −1400.053 → 7.517 eV (GAPW 3.802 eV; this cell is too small for a comparison with GAPW).
- The error does not depend on the RI basis, the RI-RS grid, `TIKHONOV`, `EPS_DEFAULT` or `CUTOFF`. The tensor-based GW code has the same error (hBN 3×3: −1417.858 eV, 4×4: −152.550 eV).
- G₀W₀ gaps are hardly affected. 6×6 supercells: hBN 6.561 → 6.587 eV, SiC 3.992 → 3.994 eV, AlN 5.364 → 5.363 eV, MoS₂ 2.416 → 2.409 eV; hBN 9×9: 6.728 → 6.700 eV.
- Layer of H₂ molecules, 2×2, diffuse basis (regtest `QS/regtest-cohsex/08_static_COHSEX_PBE_RIRS_2D_H2.inp`), static COHSEX gap: 0.014 eV with the current CP2K master, 19.707 eV with the pull request, GAPW 20.023 eV.
- Layers of H₂ molecules with SZV-GTH, G₀W₀ direct gap, current CP2K master / with the pull request: 2×2 19.192 / 19.240 eV, 3×3 26.511 / 26.510 eV, 4×4 26.578 / 26.578 eV, 6×6 26.434 / 26.434 eV. Apart from the wrong levels, the choice of the charges matters only in very small cells.

## Table of all test cases

A "wrong level" is an empty level whose Σᶜ lies outside −20 ... 5 eV.

Number of wrong levels (largest |Σᶜ| of an empty level in brackets) and indirect gaps. `hbnN`, `sc_...`: N×N supercells; `tensor`: tensor-based code; `qp`: `&COHSEX QP_UPDATE`; `g0w0`: G₀W₀; `dzvp_sr`: DZVP-MOLOPT-SR-GTH; `h2_fast_120`: the regtest `QS/regtest-cohsex/08`; `h2_eigval`: the same with `EPS_EIGVAL 1.0E-2`, which removes the nearly linearly dependent functions.

In all 18 static COHSEX calculations with the full basis, the current CP2K master has wrong levels; with the pull request there is none. The printed gap was wrong by more than 1 eV in 11 of the 18.

| case | gap, current master (eV) | wrong levels (largest abs. Σᶜ, eV) | gap, this pull request (eV) | wrong levels (largest abs. Σᶜ, eV) | gap, GAPW (eV) |
|---|---|---|---|---|---|
| H2_aug_2x2_GPW | stopped, both | | | | |
| H2_aug_3x3_GPW | stopped, both | | | | |
| H2_aug_4x4_GPW | stopped, both | | | | |
| H2_aug_6x6_GPW | stopped, both | | | | |
| H2_aug_8x8_GPW | 17.689 | | 17.689 | | 17.714 |
| H2_szv_2x2_GPW | 19.192 | | 19.240 | | 18.997 |
| H2_szv_3x3_GPW | 26.493 | | 26.493 | | 26.457 |
| H2_szv_4x4_GPW | 26.552 | | 26.552 | | 26.514 |
| H2_szv_6x6_GPW | 26.420 | | 26.420 | | 26.398 |
| H2_szv_8x8_GPW | 26.360 | | 26.360 | | 26.345 |
| h2_DZVP | 0.014 | 2 (105) | 18.323 | 0 (5) |  |
| h2_SZV | 0.019 | 9 (227) | 16.538 | 0 (18) | 16.161 |
| h2_TZVP | 1.551 | 42 (15136) | 18.347 | 0 (5) |  |
| h2_eigval | 19.424 | 0 (7) | 19.372 | 0 (2) |  |
| h2_fast_120 | 0.014 | 9 (177) | 19.707 | 0 (4) | 20.023 |
| hbn3_base | -1400.053 | 182 (3907) | 7.517 | 0 (14) | 3.802 |
| hbn3_g0w0 | 5.964 | | 5.986 | | 5.468 |
| hbn3_tensor | -1417.858 | 180 (3964) | 7.962 | 0 (13) |  |
| hbn4_base | -146.248 | 225 (1466) | 9.329 | 0 (13) | 9.229 |
| hbn4_dzvp_sr | 10.262 | 24 (95) | 10.221 | 0 (8) | 10.740 |
| hbn4_g0w0 | 7.538 | | 7.602 | | 7.601 |
| hbn4_tensor | -152.550 | 222 (1481) | 9.600 | 0 (13) |  |
| hbn6_base | -26.324 | 223 (264) | 8.297 | 0 (13) | 8.453 |
| hbn6_dzvp_sr | 8.710 | 8 (13) | 8.703 | 0 (8) |  |
| hbn6_g0w0 | 6.571 | | 6.596 | |  |
| hbn6_qp | 0.000 | 223 (264) | 8.257 | 0 (13) |  |
| sc_AlN_6x6_cohsex | 6.981 | 22 (79) | 6.976 | 0 (14) |  |
| sc_AlN_6x6_g0w0 | 5.364 | | 5.363 | |  |
| sc_MoS2_6x6_cohsex | 2.915 | 254 (73) | 2.897 | 0 (13) |  |
| sc_MoS2_6x6_g0w0 | 2.416 | | 2.409 | |  |
| sc_SiC_6x6_cohsex | 5.229 | 333 (1246) | 5.227 | 0 (13) |  |
| sc_SiC_6x6_g0w0 | 3.992 | | 3.994 | |  |
| sc_SiC_9x9_cohsex | 5.205 | 226 (239) | 5.205 | 0 (13) |  |
| sc_SiC_9x9_g0w0 | 3.967 | | 3.968 | |  |
| sc_hBN_6x6_cohsex | -15.193 | 229 (431) | 8.287 | 0 (13) |  |
| sc_hBN_6x6_g0w0 | 6.561 | | 6.587 | |  |
| sc_hBN_9x9_cohsex | 8.475 | 88 (69) | 8.476 | 0 (13) |  |
| sc_hBN_9x9_g0w0 | 6.728 | | 6.700 | |  |


The cases `H2_aug_NxN` with N < 8 stop with an error message in both versions, because CP2K finds the cell too small for the k-point overlap matrix of the density of states.

## Files

- `runs/<case>/run.inp`: CP2K input of the test case.
- `runs/<case>/run_master.out.gz`: output of the current CP2K master of 23 December 2026.
- `runs/<case>/run_with_patch.out.gz`: output with the pull request. GAPW cases have only `run.inp` and `run_master.out.gz`, because the pull request does not change GAPW.
- `levels/`: Σᶜ of all levels of the hBN 6×6 supercell as text files.
- `fix.patch`: the pull request as a patch. The runs used an earlier version with the same formula.
- `table_all_cases.py`: script that reads the outputs and writes the table of all test cases.
