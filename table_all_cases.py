#!/usr/bin/env python3
"""Table of all test cases from the outputs: band edges, gap and number of empty levels whose correlation
self-energy lies outside -20...5 eV, for the current CP2K master, the pull request and GAPW.
Run in the folder that contains runs/ (current master, GAPW) and runs_fix/ (pull request)."""
import os
import re

SIGMA_C_LOWEST_EV, SIGMA_C_HIGHEST_EV = -20.0, 5.0


def read(folder):
    try:
        text = open(f"{folder}/run.out", errors="replace").read()
    except OSError:
        return None
    if "PROGRAM ENDED" not in text:
        return None
    r = {"gap": None, "wrong": None, "max": None}
    for name in ("static COHSEX", "G0W0", "evGW0"):
        m = re.findall(rf"^ {name} indirect band gap \(eV\):\s+(\S+)", text, re.M)
        if m:
            r["gap"], r["method"] = float(m[-1]), name
    levels = f"{folder}/Quasiparticle_energies_singlepole"
    if os.path.exists(levels) and r.get("method") == "static COHSEX":
        seen, wrong, largest = set(), 0, 0.0
        for line in open(levels):
            w = line.split()
            if len(w) >= 6 and w[1] == "(vir)" and w[0] not in seen:
                seen.add(w[0])
                s = float(w[3])
                wrong += not SIGMA_C_LOWEST_EV < s < SIGMA_C_HIGHEST_EV
                largest = max(largest, abs(s))
        r["wrong"], r["max"] = wrong, largest
    return r


def show(r):
    if r is None:
        return "not run | |"
    gap = "-" if r["gap"] is None else f"{r['gap']:.3f}"
    return f"{gap} | " + ("|" if r["wrong"] is None else f"{r['wrong']} ({r['max']:.0f}) |")


GAPW = {"hbn3_base": "hbn3_gapw", "hbn4_base": "hbn4_gapw", "hbn6_base": "hbn6_gapw", "hbn4_dzvp_sr": "hbn4_dzvp_sr_gapw",
        "hbn3_g0w0": "hbn3_gapw_g0w0", "hbn4_g0w0": "hbn4_gapw_g0w0", "h2_SZV": "h2_SZV_gapw", "h2_fast_120": "h2_fast_120_gapw"}
print("| case | gap, current master (eV) | wrong levels (largest abs. Σᶜ, eV) | gap, this pull request (eV) | wrong levels (largest abs. Σᶜ, eV) | gap, GAPW (eV) |")
print("|---|---|---|---|---|---|")
for case in sorted(os.listdir("runs_fix")):
    if case.startswith("login_") or case == "hbn3_cut1000":
        continue
    old, new = read(f"runs/{case}"), read(f"runs_fix/{case}")
    if new is None and case.startswith("hbn") and case.endswith("_base"):
        new = read(f"runs_fix/login_{case[:4].replace('hbn', 'hbn')}")
    if old is None and new is None:
        print(f"| {case} | stopped, both | | | | |")
        continue
    folder = GAPW.get(case, case.replace("_GPW", "_GAPW"))
    ref = None if folder == case else (read(f"runs/{folder}") or read(f"runs_fix/{folder}"))
    print(f"| {case} | {show(old)} {show(new)} {'' if ref is None or ref['gap'] is None else format(ref['gap'], '.3f')} |")
