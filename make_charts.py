#!/usr/bin/env python3
"""Draw the page's charts as inline SVG and inject them into the section partials.

Each chart replaces whatever sits between <!-- chart:NAME --> and <!-- /chart:NAME --> in
sections/*.html, so rerunning is idempotent. Colours are CSS classes over theme tokens, so one
SVG is right in light and dark mode. Every number comes from the paper (Tables 2-4, Figure 2-4)
or, for the direction scatter, from data/adhd_top_loci_direction.tsv in the code repository.

    python3 make_charts.py && python3 build_io_page.py
"""
import csv
import glob
import math
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))


def euler():		# autism and ADHD drawn to scale from the weighted prevalence; the two circles slide together when scrolled into view
    asd, adhd, both = 4.26, 10.78, 2.02
    r1, r2 = math.sqrt(asd / math.pi), math.sqrt(adhd / math.pi)
    def lens(d):
        a = r1**2 * math.acos((d**2 + r1**2 - r2**2) / (2 * d * r1)) + r2**2 * math.acos((d**2 + r2**2 - r1**2) / (2 * d * r2))
        return a - 0.5 * math.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))
    lo, hi = abs(r1 - r2) + 1e-6, r1 + r2 - 1e-6
    for _ in range(80):		# bisection: the centre distance that gives the observed overlap
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if lens(mid) > both else (lo, mid)
    d = (lo + hi) / 2
    s = 92		# pixels per unit
    W, H = 640, 390
    cx1 = 230; cx2 = cx1 + d * s; cy = 205
    return "\n".join([
        f'<svg class="chart euler" viewBox="0 0 {W} {H}" role="img" aria-label="Autism 4.26%, ADHD 10.78%, both 2.02% of US children">',
        f'<g class="e-asd"><circle cx="{cx1:.1f}" cy="{cy}" r="{r1 * s:.1f}" class="ef-asd"/></g>',
        f'<g class="e-adhd"><circle cx="{cx2:.1f}" cy="{cy}" r="{r2 * s:.1f}" class="ef-adhd"/></g>',
        f'<text class="cpt" x="{cx1 - r1 * s * 0.45:.1f}" y="{cy - 4}">Autism only</text><text class="cval" x="{cx1 - r1 * s * 0.45:.1f}" y="{cy + 14}">2.24%</text>',
        f'<text class="cpt eboth" x="{(cx1 + r1 * s + cx2 - r2 * s) / 2:.1f}" y="{cy - 4}">Both</text><text class="cval eboth" x="{(cx1 + r1 * s + cx2 - r2 * s) / 2:.1f}" y="{cy + 14}">2.02%</text>',
        f'<text class="cpt" x="{cx2 + r2 * s * 0.42:.1f}" y="{cy - 4}">ADHD only</text><text class="cval" x="{cx2 + r2 * s * 0.42:.1f}" y="{cy + 14}">8.76%</text>',
        f'<text class="elab e-asdt" x="{cx1 - r1 * s * 0.2:.1f}" y="{cy - r1 * s - 12:.1f}">Autism 4.26%</text>',
        f'<text class="elab e-adhdt" x="{cx2:.1f}" y="{cy - r2 * s - 12:.1f}">ADHD 10.78%</text>',
        '</svg>'])


def forest(rows, aria, vmin, vmax, ticks, null, xlabel, log=True, L=250, W=760):		# point-and-interval chart shared by the effect-size and robustness figures
    R, top, row = W - 150, 26, 34
    H = top + row * len(rows) + 40
    f = (lambda v: math.log(v)) if log else (lambda v: v)
    sx = lambda v: L + (R - L) * (f(v) - f(vmin)) / (f(vmax) - f(vmin))
    out = [f'<svg class="chart forest" viewBox="0 0 {W} {H}" role="img" aria-label="{aria}">']
    yb = top + row * len(rows)
    for t in ticks:
        out.append(f'<line class="cg" x1="{sx(t):.1f}" y1="{top - 10}" x2="{sx(t):.1f}" y2="{yb}"/><text class="ct" x="{sx(t):.1f}" y="{yb + 16}">{t:g}</text>')
    out.append(f'<line class="cchance" x1="{sx(null):.1f}" y1="{top - 12}" x2="{sx(null):.1f}" y2="{yb}"/>')
    out.append(f'<text class="cax" x="{(L + R) / 2:.1f}" y="{yb + 34}">{xlabel}</text>')
    for i, (lab, est, lo, hi, k) in enumerate(rows):
        y = top + row * i + 12
        out.append(f'<text class="crow ctr" x="{L - 14}" y="{y + 4}">{lab}</text>')
        out.append(f'<line class="fbar {k}" x1="{sx(lo):.1f}" y1="{y}" x2="{sx(hi):.1f}" y2="{y}"/>')
        out.append(f'<circle class="cdot {k}" cx="{sx(est):.1f}" cy="{y}" r="6.5" data-series="{lab}" data-group="estimate" data-value="{est}" data-unit=""><title>{lab}: {est} ({lo}–{hi})</title></circle>')
        out.append(f'<text class="cval cl" x="{R + 14}" y="{y + 4}">{est:g} ({lo:g}–{hi:g})</text>')
    out.append('</svg>')
    return "\n".join(out)


def effects():
    return forest([("Observed / expected co-occurrence", 4.41, 4.02, 4.77, "k-pink"),
                   ("Risk ratio: ADHD with vs without autism", 5.19, 4.64, 5.75, "k-blue"),
                   ("Odds ratio", 8.98, 7.43, 10.80, "k-orange")],
                  "Comorbidity effect sizes with 95% intervals", 0.8, 14, [1, 2, 5, 10], 1, "times more than chance (log scale)")


def robust():
    return forest([("2024, ever told (main)", 8.98, 7.43, 10.80, "k-orange"),
                   ("Adjusted for age, sex, education", 9.00, 7.32, 11.32, "k-blue"),
                   ("Current diagnosis", 9.18, 7.65, 11.12, "k-blue"),
                   ("2023 survey", 10.17, 8.40, 12.03, "k-blue"),
                   ("2022 survey", 7.38, 6.13, 8.57, "k-blue"),
                   ("Boys", 7.55, 6.15, 9.17, "k-blue"),
                   ("Girls", 10.47, 7.18, 16.42, "k-blue")],
                  "Odds ratio for ADHD given autism under every check", 0.8, 20, [1, 2, 5, 10, 20], 1, "odds ratio for ADHD given autism (log scale)")


def direction():		# ADHD effect vs autism effect at ADHD's 545 strongest loci
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "adhd_top_loci_direction.tsv")), delimiter="\t"))
    shared = {"rs4916723": "chr5", "rs77960": "chr5", "rs6082363": "chr20"}
    W, H, L, R, T, B = 640, 420, 60, 610, 20, 370
    sx = lambda v: L + (R - L) * (v + 8.5) / 17
    sy = lambda v: B - (B - T) * (v + 6) / 12
    out = [f'<svg class="chart scat" viewBox="0 0 {W} {H}" role="img" aria-label="ADHD versus autism effect at 545 loci; 86% in the same direction">',
           f'<rect class="qsame" x="{sx(0):.1f}" y="{T}" width="{R - sx(0):.1f}" height="{sy(0) - T:.1f}"/>',
           f'<rect class="qsame" x="{L}" y="{sy(0):.1f}" width="{sx(0) - L:.1f}" height="{B - sy(0):.1f}"/>',
           f'<line class="caxis" x1="{L}" y1="{sy(0):.1f}" x2="{R}" y2="{sy(0):.1f}"/><line class="caxis" x1="{sx(0):.1f}" y1="{T}" x2="{sx(0):.1f}" y2="{B}"/>']
    for t in (-8, -4, 4, 8):
        out.append(f'<text class="ct" x="{sx(t):.1f}" y="{B + 16}">{t}</text>')
    for t in (-4, 4):
        out.append(f'<text class="ct ctr" x="{L - 8}" y="{sy(t) + 4:.1f}">{t}</text>')
    out.append(f'<text class="cax" x="{(L + R) / 2}" y="{B + 36}">ADHD effect (z)</text>')
    out.append(f'<text class="cax" transform="translate(16 {(T + B) / 2}) rotate(-90)">autism effect (z)</text>')
    for i, r in enumerate(rows):
        za, zs = float(r["z_adhd"]), float(r["z_asd"])
        k = "k-pink" if za * zs > 0 else "k-grey"
        out.append(f'<circle class="sdot {k}" style="--i:{i % 40}" cx="{sx(za):.1f}" cy="{sy(max(-5.9, min(5.9, zs))):.1f}" r="3"/>')
    for r in rows:
        if r["SNP"] in shared:
            x, y = sx(float(r["z_adhd"])), sy(float(r["z_asd"]))
            right = x > (L + R) / 2
            out.append(f'<circle class="ring" cx="{x:.1f}" cy="{y:.1f}" r="8"/><text class="clab{" ctr" if right else ""}" x="{x - 12 if right else x + 11:.1f}" y="{y + 4:.1f}">{shared[r["SNP"]]} {r["SNP"]}</text>')
    out.append(f'<text class="qlab" x="{R - 8}" y="{sy(0) - 10:.1f}">same direction</text><text class="qlab ql" x="{L + 8}" y="{sy(0) + 20:.1f}">same direction</text>')
    out.append('</svg>')
    return "\n".join(out)


def rg():		# the genetic correlation on its natural 0-to-1 scale
    W, H, L, R, y = 680, 130, 40, 640, 66
    sx = lambda v: L + (R - L) * v
    est, lo, hi = 0.437, 0.34, 0.53
    return "\n".join([
        f'<svg class="chart rg" viewBox="0 0 {W} {H}" role="img" aria-label="Genetic correlation 0.44, 95% interval 0.34 to 0.53, on a scale from 0 to 1">',
        f'<line class="rgtrack" x1="{L}" y1="{y}" x2="{R}" y2="{y}"/>',
        f'<line class="rgfill" x1="{L}" y1="{y}" x2="{sx(est):.1f}" y2="{y}"/>',
        f'<line class="fbar k-pink" x1="{sx(lo):.1f}" y1="{y}" x2="{sx(hi):.1f}" y2="{y}"/>',
        f'<circle class="cdot k-pink" cx="{sx(est):.1f}" cy="{y}" r="9"><title>rg = 0.44 (0.34–0.53)</title></circle>',
        f'<path class="grove" d="M{sx(0.36) - 7:.1f},{y - 22} L{sx(0.36) + 7:.1f},{y - 22} L{sx(0.36):.1f},{y - 11} Z"/>',
        f'<text class="cpt" x="{sx(est):.1f}" y="{y - 30}">this study 0.44</text>',
        f'<text class="ct" x="{sx(0.36):.1f}" y="{y + 30}">Grove 2019: 0.36</text>',
        f'<text class="ct cl" x="{L - 6}" y="{y + 30}">0 unrelated</text><text class="ct ctr" x="{R + 6}" y="{y + 30}">1 identical</text>',
        '</svg>'])


CHARTS = {"euler": euler, "effects": effects, "robust": robust, "direction": direction, "rg": rg}


def main():
    for path in sorted(glob.glob(os.path.join(ROOT, "sections", "*.html"))):
        text = open(path, encoding="utf-8").read()
        new = text
        for name, fn in CHARTS.items():
            pat = re.compile(r"(<!-- chart:%s -->)(.*?)(\s*<!-- /chart:%s -->)" % (name, name), re.S)
            new = pat.sub(lambda m: m.group(1) + "\n" + fn() + m.group(3), new)
        if new != text:
            open(path, "w", encoding="utf-8").write(new)
            print(f"  injected into {os.path.relpath(path, ROOT)}")


if __name__ == "__main__":
    main()
