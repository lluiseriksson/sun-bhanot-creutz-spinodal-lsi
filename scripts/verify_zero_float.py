#!/usr/bin/env python3
"""
AST-audited zero-float 55-digit interval-arithmetic certificate verifier for:

  "Spinodal Universality Dichotomy and Sharp 8-Dimensional Spectral-Gap vs.
   Log-Sobolev Separation for Higher-Rank SU(N) Bhanot-Creutz Lattice
   Yang-Mills Plaquette Measures"

Author: Lluis Eriksson
License: MIT
Dependencies: Python 3.12 stdlib + mpmath (working precision mp.dps = 55).

Strictly zero binary floats:
  - AST hygiene check enforces 0 float literals, 0 float() calls, 0 forbidden
    imports (math, numpy, scipy, ctypes, cmath), and 0 int/int literal divisions.
  - All definite 2D Weyl-alcove integrals and 3D compact-complement branch-and-bound
    certificates use mathematically outward-rounded mpmath.iv interval arithmetic.
  - All printed 6-decimal bounds are mathematically directed outward (floored for
    lower bounds, ceiled for upper bounds) via exact scaled integer floor/ceil (_fmt_scaled_int).
"""
from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from mpmath import iv, mp

mp.dps = 55
iv.dps = 55

ROOT = Path(__file__).resolve().parent.parent
LEAN_DIR = ROOT / "lean"
CERT_DIR = ROOT / "certificates"
REPORT_PATH = CERT_DIR / "report.json"

FORBIDDEN_IMPORTS = {"math", "numpy", "scipy", "ctypes", "cmath"}
FORBIDDEN_AXIOMS = ("sorryAx", "Classical.choice", "Lean.ofReduceBool", "Lean.trustCompiler")
EXPECTED_LEAN_THEOREMS = [
    "SUNBhanotCreutzSpinodalLSI.all_n_square_completion_exact",
    "SUNBhanotCreutzSpinodalLSI.all_n_center_quartic_cancellation_exact",
    "SUNBhanotCreutzSpinodalLSI.su3_cayley_hamilton_quartic_identity",
    "SUNBhanotCreutzSpinodalLSI.su3_isotropic_cubic_gradient_identity",
    "SUNBhanotCreutzSpinodalLSI.su3_slice_derivative_factorization",
    "SUNBhanotCreutzSpinodalLSI.su3_hessian_para_at_saddle",
    "SUNBhanotCreutzSpinodalLSI.su3_hessian_perp_at_saddle",
    "SUNBhanotCreutzSpinodalLSI.su3_laplacian_at_saddle_identity",
    "SUNBhanotCreutzSpinodalLSI.su3_cubic_arrhenius_barrier_identity",
    "SUNBhanotCreutzSpinodalLSI.su3_saddle_switch_identity",
    "SUNBhanotCreutzSpinodalLSI.su3_identity_well_subdominance_identity",
    "SUNBhanotCreutzSpinodalLSI.zero_cross_term_lyapunov_identity",
    "SUNBhanotCreutzSpinodalLSI.lyapunov_bump_numerator_identity",
    "SUNBhanotCreutzSpinodalLSI.su3_hessian_ball_3_5_exact",
    "SUNBhanotCreutzSpinodalLSI.su3_chord_potential_identities",
]


def iv_rat(num: int, den: int = 1) -> iv.mpf:
    return iv.mpf(num) / iv.mpf(den)


def _fmt_scaled_int(val_int: int, decimals: int = 6) -> str:
    sign = "-" if val_int < 0 else ""
    mag = abs(val_int)
    scale = 10 ** decimals
    whole = mag // scale
    frac = mag % scale
    return f"{sign}{whole}.{frac:0{decimals}d}"


def fmt_lower_6(x: iv.mpf) -> str:
    """Directed downward-rounded 6-decimal string (<= x.a)."""
    scale = iv.mpf(10 ** 6)
    lo_int = int(mp.floor(mp.mpf((x * scale).a)))
    return _fmt_scaled_int(lo_int, 6)


def fmt_upper_6(x: iv.mpf) -> str:
    """Directed upward-rounded 6-decimal string (>= x.b)."""
    scale = iv.mpf(10 ** 6)
    hi_int = int(mp.ceil(mp.mpf((x * scale).b)))
    return _fmt_scaled_int(hi_int, 6)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def ast_audit_zero_float(path: Path) -> list[int]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    n_float_lit = 0
    n_float_call = 0
    n_forbidden_imp = 0
    n_int_div = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            n_float_lit += 1
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "float":
            n_float_call += 1
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in FORBIDDEN_IMPORTS:
                    n_forbidden_imp += 1
        elif isinstance(node, ast.ImportFrom) and node.module:
            if node.module.split(".")[0] in FORBIDDEN_IMPORTS:
                n_forbidden_imp += 1
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            if (
                isinstance(node.left, ast.Constant)
                and isinstance(node.left.value, int)
                and isinstance(node.right, ast.Constant)
                and isinstance(node.right.value, int)
            ):
                n_int_div += 1
    return [n_float_lit, n_float_call, n_forbidden_imp, n_int_div]


def audit_lean_axioms() -> dict[str, object]:
    audit_path = LEAN_DIR / "audit_axioms_output.txt"
    text = audit_path.read_text(encoding="utf-8")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    found = {}
    for ln in lines:
        for thm in EXPECTED_LEAN_THEOREMS:
            prefix = f"'{thm}' depends on axioms:"
            if ln.startswith(prefix):
                found[thm] = ln[len(prefix):].strip()
    assert len(found) == len(EXPECTED_LEAN_THEOREMS), (
        f"Expected {len(EXPECTED_LEAN_THEOREMS)} audited theorems, found {len(found)}"
    )
    for thm, ax in found.items():
        for bad in FORBIDDEN_AXIOMS:
            assert bad not in ax, f"Forbidden axiom {bad} in {thm}: {ax}"
        assert ax == "[propext, Quot.sound]", f"Unexpected axioms for {thm}: {ax}"
    return {
        "theorem_count": len(found),
        "allowed_axioms_only": "[propext, Quot.sound]",
        "forbidden_axioms_found": 0,
        "status": f"{len(found)}/{len(found)} CLEAN_AXIOMS_ZERO",
    }


def iv_clip_01(x: iv.mpf) -> iv.mpf:
    lo = x.a
    hi = x.b
    if hi <= 0:
        return iv.mpf(0)
    if lo >= 1:
        return iv.mpf(1)
    a = iv.mpf(0).a if lo < 0 else lo
    b = iv.mpf(1).b if hi > 1 else hi
    return iv.mpf([a, b])


def iv_x2_log_x2(x: iv.mpf) -> iv.mpf:
    """Outward interval enclosure of t -> t^2 * log(t^2) for t in [0, 1].
    Note g(t) = 2 t^2 log(t) decreases on [0, e^{-1/2}] from 0 to -e^{-1}, then increases to 0 at 1."""
    xc = iv_clip_01(x)
    a = xc.a
    b = xc.b
    if b <= 0:
        return iv.mpf(0)
    t_min = iv.exp(iv_rat(-1, 2))
    g_min = -iv.exp(iv.mpf(-1))

    def eval_pt(v):
        if v <= 0:
            return iv.mpf(0)
        vv = iv.mpf(v)
        return (vv * vv) * iv.log(vv * vv)

    ga = eval_pt(a)
    gb = eval_pt(b)
    lo = ga.a if ga.a < gb.a else gb.a
    hi = ga.b if ga.b > gb.b else gb.b
    if a <= t_min.b and b >= t_min.a:
        if g_min.a < lo:
            lo = g_min.a
    return iv.mpf([lo, hi])


def su3_weyl_sq(t1: iv.mpf, t2: iv.mpf) -> iv.mpf:
    """Exact |Delta_Weyl(t1, t2)|^2 = 64 sin^2((t1-t2)/2) sin^2((2t1+t2)/2) sin^2((t1+2t2)/2)."""
    half = iv_rat(1, 2)
    s12 = iv.sin((t1 - t2) * half)
    s13 = iv.sin((iv.mpf(2) * t1 + t2) * half)
    s23 = iv.sin((t1 + iv.mpf(2) * t2) * half)
    return iv.mpf(64) * (s12 ** 2) * (s13 ** 2) * (s23 ** 2)


def certify_weyl_normalization() -> dict[str, str]:
    """Self-test: (1 / (24 pi^2)) int_{[-pi, pi]^2} |Delta_Weyl|^2 dt1 dt2 contains 1."""
    n = 144
    two_pi = iv.mpf(2) * iv.pi
    h = two_pi / iv.mpf(n)
    total = iv.mpf(0)
    for i in range(n):
        t1 = iv.mpf([(-iv.pi + iv.mpf(i) * h).a, (-iv.pi + iv.mpf(i + 1) * h).b])
        for j in range(n):
            t2 = iv.mpf([(-iv.pi + iv.mpf(j) * h).a, (-iv.pi + iv.mpf(j + 1) * h).b])
            total += su3_weyl_sq(t1, t2) * h * h
    norm = total / (iv.mpf(24) * iv.pi * iv.pi)
    assert norm.a <= 1 and norm.b >= 1, f"Weyl normalization failed: {norm}"
    return {
        "grid": f"{n}x{n}",
        "weyl_integral_enclosure": [fmt_lower_6(norm), fmt_upper_6(norm)],
    }


def certify_lyapunov_compact_complement() -> dict[str, object]:
    """
    Rigorous 3D interval branch-and-bound proof on K x [0, 1]:
      K = {(t1, t2) in [-pi, pi]^2 : s0 >= 1/8, s1 >= 1/8, s2 >= 1/8},
      V_tau = (1 - tau) * (-12 Re Tr - |Tr|^2) + tau * (-Re Tr), tau in [0, 1].
    Certifies that at EVERY point of K x [0, 1],
      EITHER |grad_K V_tau|^2 >= c_star = 1/100
      OR     -(1/2) Delta_K V_tau >= eta_star = 1/40.
    Uses S3 symmetry t1 >= t2 and conjugation symmetry (t1, t2) -> (-t1, -t2) (t1 + t2 >= 0).
    """
    delta_cut = iv_rat(1, 8)
    c_star = iv_rat(1, 100)
    eta_star = iv_rat(1, 40)
    half = iv_rat(1, 2)
    sq3_2 = iv.sqrt(iv.mpf(3)) * half
    inv3 = iv_rat(1, 3)
    four_thirds = iv_rat(4, 3)

    # Cover [-pi, pi]^2 with initial 8x8x4 grid (pruning t1.b < t2.a by t1 <-> t2 symmetry)
    stack = []
    n_ang = 8
    n_tau = 4
    step_ang = iv.mpf(2) * iv.pi / iv.mpf(n_ang)
    for i in range(n_ang):
        a1 = (-iv.pi + step_ang * iv.mpf(i)).a
        b1 = (-iv.pi + step_ang * iv.mpf(i + 1)).b
        for j in range(n_ang):
            a2 = (-iv.pi + step_ang * iv.mpf(j)).a
            b2 = (-iv.pi + step_ang * iv.mpf(j + 1)).b
            if b1 < a2 or (b1 + b2) < 0:
                continue
            for k in range(n_tau):
                ta = iv_rat(k, n_tau).a
                tb = iv_rat(k + 1, n_tau).b
                stack.append((a1, b1, a2, b2, ta, tb, 0))

    boxes_processed = 0
    boxes_pruned_balls = 0
    boxes_certified_grad = 0
    boxes_certified_lap = 0
    max_depth = 0

    while stack:
        a1, b1, a2, b2, ta, tb, depth = stack.pop()
        boxes_processed += 1
        if depth > max_depth:
            max_depth = depth
        t1 = iv.mpf([a1, b1])
        t2 = iv.mpf([a2, b2])
        t3 = -t1 - t2
        tau = iv.mpf([ta, tb])

        c1, c2, c3 = iv.cos(t1), iv.cos(t2), iv.cos(t3)
        sn1, sn2, sn3 = iv.sin(t1), iv.sin(t2), iv.sin(t3)
        re_tr = c1 + c2 + c3
        im_tr = sn1 + sn2 + sn3
        abs2 = (re_tr ** 2) + (im_tr ** 2)

        s0 = iv.mpf(3) - re_tr
        s1 = iv.mpf(3) + half * re_tr - sq3_2 * im_tr
        s2 = iv.mpf(3) + half * re_tr + sq3_2 * im_tr

        # Prune if strictly inside any of the 3 excluded balls s_k < 1/8
        if s0.b < delta_cut.a or s1.b < delta_cut.a or s2.b < delta_cut.a:
            boxes_pruned_balls += 1
            continue

        # V_tau = -bF_tau * Re Tr - bA_tau * |Tr|^2 where bA_tau = 1 - tau, bF_tau = 12*(1 - tau) + tau = 12 - 11*tau
        bA_t = iv.mpf(1) - tau
        bF_t = iv.mpf(12) - iv.mpf(11) * tau

        # -(1/2) Delta_K V_tau = -(4/3) bF_t Re Tr - 3 bA_t (|Tr|^2 - 1)
        neg_half_lap = -four_thirds * bF_t * re_tr - iv.mpf(3) * bA_t * (abs2 - iv.mpf(1))
        if neg_half_lap.a >= eta_star.b:
            boxes_certified_lap += 1
            continue

        # |grad_K V_tau|^2
        A_coeff = bF_t + iv.mpf(2) * bA_t * re_tr
        B_coeff = iv.mpf(2) * bA_t * im_tr
        g1 = A_coeff * sn1 - B_coeff * c1
        g2 = A_coeff * sn2 - B_coeff * c2
        g3 = A_coeff * sn3 - B_coeff * c3
        gm = (g1 + g2 + g3) * inv3
        d1 = g1 - gm
        d2 = g2 - gm
        d3 = g3 - gm
        grad2 = (d1 ** 2) + (d2 ** 2) + (d3 ** 2)
        if grad2.a >= c_star.b:
            boxes_certified_grad += 1
            continue

        assert depth < 24, f"Branch-and-bound failed to certify box at depth {depth}"
        w1 = b1 - a1
        w2 = b2 - a2
        wt = (tb - ta) * iv.mpf(3).a
        if w1 >= w2 and w1 >= wt:
            mid = (a1 + b1) / iv.mpf(2).a
            stack.append((a1, mid, a2, b2, ta, tb, depth + 1))
            stack.append((mid, b1, a2, b2, ta, tb, depth + 1))
        elif w2 >= wt:
            mid = (a2 + b2) / iv.mpf(2).a
            stack.append((a1, b1, a2, mid, ta, tb, depth + 1))
            stack.append((a1, b1, mid, b2, ta, tb, depth + 1))
        else:
            mid = (ta + tb) / iv.mpf(2).a
            stack.append((a1, b1, a2, b2, ta, mid, depth + 1))
            stack.append((a1, b1, a2, b2, mid, tb, depth + 1))

    return {
        "excluded_trace_radius": "1/8",
        "certified_c_star_grad2_lower": "1/100",
        "certified_eta_star_neg_half_lap_lower": "1/40",
        "boxes_processed": boxes_processed,
        "boxes_pruned_excluded_balls": boxes_pruned_balls,
        "boxes_certified_grad2": boxes_certified_grad,
        "boxes_certified_neg_half_lap": boxes_certified_lap,
        "max_bisection_depth": max_depth,
        "uncertified_boxes": 0,
    }


def certify_su3_spinodal_bumps() -> list[dict[str, object]]:
    """
    Concrete finite-coupling elementary radial bump lower bounds on the SU(3) cubic
    spinodal line beta_F = 12*beta_A for beta_A in {10, 40, 160, 640} (zero external criteria).
    Test function: f_rho(g) = clip((2*rho - s1(g)) / rho, 0, 1) with rho = (1/4) * beta_A^{-2/3}.
    Computes exact 2D Weyl-alcove outward-rounded interval Riemann sums over Q_rho = [-L_rho, L_rho]^2
    around (2*pi/3, 2*pi/3) and a strict subset Q_0 around (0, 0) for the rigorous lower bound on Z_main.
    """
    results = []
    half = iv_rat(1, 2)
    inv3 = iv_rat(1, 3)
    sq3_2 = iv.sqrt(iv.mpf(3)) * half
    two_pi_3 = iv_rat(2, 3) * iv.pi
    weyl_norm = iv.mpf(24) * iv.pi * iv.pi

    for bA_int in (10, 40, 160, 640):
        bA = iv.mpf(bA_int)
        bF = iv.mpf(12 * bA_int)
        # rho = (1/4) * bA^{-2/3}
        bA_13 = iv.power(bA, iv_rat(1, 3))
        bA_23 = bA_13 * bA_13
        rho = iv_rat(1, 4) / bA_23
        # Since 2*sin^2(x_j/2) <= s1 <= 2*rho => |sin(x_j/2)| <= sqrt(rho) and arcsin'(t) = (1-t^2)^{-1/2} <= (1-rho)^{-1/2},
        # we have |x_j| <= 2*sqrt(rho / (1 - rho)), so {s1 <= 2*rho} is strictly contained in [-L_rho, L_rho]^2.
        L_rho = iv.mpf(2) * iv.sqrt(rho / (iv.mpf(1) - rho))
        n_bump = 36
        hx = (iv.mpf(2) * L_rho) / iv.mpf(n_bump)
        area_x = hx * hx
        I_supp = iv.mpf(0)
        I_f2 = iv.mpf(0)
        I_f2log = iv.mpf(0)
        I_dir = iv.mpf(0)

        for i in range(n_bump):
            x1_lo = (-L_rho + iv.mpf(i) * hx).a
            x1_hi = (-L_rho + iv.mpf(i + 1) * hx).b
            x1 = iv.mpf([x1_lo, x1_hi])
            for j in range(n_bump):
                x2_lo = (-L_rho + iv.mpf(j) * hx).a
                x2_hi = (-L_rho + iv.mpf(j + 1) * hx).b
                x2 = iv.mpf([x2_lo, x2_hi])
                x3 = -x1 - x2
                # Exact zero-cancellation SU(3) chord-length variables around omega I:
                #   s1 = 2*(sin^2(x1/2) + sin^2(x2/2) + sin^2((x1+x2)/2))
                #   y  = sin(x1) + sin(x2) - sin(x1+x2) = 4*sin(x1/2)*sin(x2/2)*sin((x1+x2)/2)
                #   V_{12*bA, bA}(omega e^{iH}) - V(omega I) = bA * (6*sqrt(3)*y - s1^2 - y^2)
                sh1 = iv.sin(x1 * half)
                sh2 = iv.sin(x2 * half)
                sh12 = iv.sin((x1 + x2) * half)
                s1 = iv.mpf(2) * ((sh1 ** 2) + (sh2 ** 2) + (sh12 ** 2))
                if s1.a >= (iv.mpf(2) * rho).b:
                    continue

                w_weyl = su3_weyl_sq(x1, x2)
                y_cub = iv.mpf(4) * sh1 * sh2 * sh12
                dV_w = bA * (iv.mpf(6) * iv.sqrt(iv.mpf(3)) * y_cub - (s1 ** 2) - (y_cub ** 2))
                wt = w_weyl * iv.exp(-dV_w) * area_x

                f_val = iv_clip_01((iv.mpf(2) * rho - s1) / rho)
                I_supp += wt
                I_f2 += (f_val ** 2) * wt
                I_f2log += iv_x2_log_x2(f_val) * wt

                # Gradient is nonzero only when s1 overlaps (rho, 2*rho)
                if s1.b > rho.a and s1.a < (iv.mpf(2) * rho).b:
                    sx1, sx2, sx3 = iv.sin(x1), iv.sin(x2), iv.sin(x3)
                    sm = y_cub * inv3
                    gs1_sq = ((sx1 - sm) ** 2) + ((sx2 - sm) ** 2) + ((sx3 - sm) ** 2)
                    if s1.a >= rho.b and s1.b <= (iv.mpf(2) * rho).a:
                        ind = iv.mpf(1)
                    else:
                        ind = iv.mpf([0, 1])
                    I_dir += ind * (gs1_sq / (rho ** 2)) * wt

        I_supp = I_supp / weyl_norm
        I_f2 = I_f2 / weyl_norm
        I_f2log = I_f2log / weyl_norm
        I_dir = I_dir / weyl_norm

        # 2) Rigorous LOWER bound on Z_main = (1/(24 pi^2)) int_{[-pi, pi]^2} |Delta_Weyl|^2 exp(-(V - V(I)))
        # Integrating over strict subset Q_0 = [-L0, L0]^2 around (0, 0) gives a guaranteed lower bound!
        L0 = iv.mpf(5) / iv.sqrt(iv.mpf(18 * bA_int))
        if L0.b > iv_rat(1, 2).a:
            L0 = iv_rat(1, 2)
        n_main = 32
        hm = (iv.mpf(2) * L0) / iv.mpf(n_main)
        area_m = hm * hm
        Z_main_sub = iv.mpf(0)
        for i in range(n_main):
            t1 = iv.mpf([(-L0 + iv.mpf(i) * hm).a, (-L0 + iv.mpf(i + 1) * hm).b])
            for j in range(n_main):
                t2 = iv.mpf([(-L0 + iv.mpf(j) * hm).a, (-L0 + iv.mpf(j + 1) * hm).b])
                sh1 = iv.sin(t1 * half)
                sh2 = iv.sin(t2 * half)
                sh12 = iv.sin((t1 + t2) * half)
                s0_loc = iv.mpf(2) * ((sh1 ** 2) + (sh2 ** 2) + (sh12 ** 2))
                y0_loc = iv.mpf(4) * sh1 * sh2 * sh12
                # Exact zero-cancellation formula: V(e^{iH}) - V(I) = (bF + 6*bA)*s0 - bA*(s0^2 + y0^2)
                dV_I = iv.mpf(18) * bA * s0_loc - bA * ((s0_loc ** 2) + (y0_loc ** 2))
                Z_main_sub += su3_weyl_sq(t1, t2) * iv.exp(-dV_I) * area_m
        Z_main_lo = iv.mpf((Z_main_sub / weyl_norm).a)
        assert Z_main_lo.a > 0, f"Z_main_lo nonpositive at bA={bA_int}"

        # nu(supp) <= exp(-54 bA) * I_supp / Z_main_lo
        action_gap = iv.mpf(54) * bA
        nu_supp_ub = iv.exp(-action_gap) * (I_supp / Z_main_lo)
        assert nu_supp_ub.b < iv_rat(1, 100).a, f"Support prob too large at bA={bA_int}: {nu_supp_ub}"

        # Cauchy-Schwarz: Var(f) >= (1 - nu_supp_ub) * E[f^2], so
        # C_P >= (1 - nu_supp_ub) * (I_f2 / I_dir)
        cp_lb_iv = (iv.mpf(1) - nu_supp_ub) * (I_f2 / I_dir)
        scaled_cp_lb = bA_23 * cp_lb_iv

        # Ent(f^2) / (2 E(f)) >= (I_f2log + I_f2 * (54*bA + log(Z_main_lo / I_f2))) / (2 * I_dir)
        log_inv_Ef2_lb = action_gap + iv.log(Z_main_lo / I_f2)
        ent_over_2dir_lb = (I_f2log + I_f2 * log_inv_Ef2_lb) / (iv.mpf(2) * I_dir)
        scaled_cls_lb = ent_over_2dir_lb / bA_13

        # Single-test-function ratio Ent(f^2) / (2 * bA * Var(f))
        # Since Var(f) <= E[f^2], cancelling the common positive factor I_f2 algebraically
        # before interval division eliminates wrapping dependency:
        # Ent(f^2) / (2 * bA * Var(f)) >= (log_inv_Ef2_lb + I_f2log / I_f2) / (2 * bA)
        ratio_lb = (log_inv_Ef2_lb + I_f2log / I_f2) / (iv.mpf(2) * bA)

        results.append(
            {
                "beta_A": bA_int,
                "beta_F": 12 * bA_int,
                "scaled_cp_ba23_lower": fmt_lower_6(scaled_cp_lb),
                "scaled_cls_over_ba13_lower": fmt_lower_6(scaled_cls_lb),
                "bump_ent_over_2ba_var_lower": fmt_lower_6(ratio_lb),
                "z_main_lower_log": fmt_lower_6(iv.log(Z_main_lo)),
            }
        )
    return results


def certify_su3_metastable_and_saddle_switch() -> list[dict[str, object]]:
    """
    Certifies the exact piecewise Arrhenius depth m(V) across the SU(3) upper half-plane
    at beta_A = 20, beta_F in {-40, -20, 0, 60, 120, 180}, together with concrete finite-coupling
    lower bounds on log C_P and log C_LS via an explicit Lipschitz potential-level cutoff
    supported on the connected sublevel component around omega I.
    """
    bA_int = 20
    bA = iv.mpf(bA_int)
    half = iv_rat(1, 2)
    sq3_2 = iv.sqrt(iv.mpf(3)) * half
    weyl_norm = iv.mpf(24) * iv.pi * iv.pi

    rows = []
    for bF_int in (-40, -20, 0, 60, 120, 180):
        # Exact rational barrier m(V)
        if bF_int >= 0:
            dv_exact = Fraction((12 * bA_int - bF_int) ** 3, 216 * bA_int * bA_int)
            regime = "cubic_center_vortex_wedge" if bF_int > 0 else "first_order_saddle_switch"
        else:
            dv_exact = Fraction(8 * bA_int, 1) + Fraction(-bF_int, 2)
            regime = "cp2_saddle_broken_phase"
        dv_iv = iv_rat(dv_exact.numerator, dv_exact.denominator)
        bF = iv.mpf(bF_int)
        v_omega = iv_rat(3, 2) * bF - iv.mpf(9) * bA
        v_I = iv.mpf(-3) * bF - iv.mpf(9) * bA

        # For bA = 20, Hess V(omega I) = (6*bA - bF/2) = 120 - bF/2 >= 30 (for bF <= 180)
        k_well = iv.mpf(6 * bA_int) - half * bF
        L_core = iv_rat(1, 6) * iv.sqrt(dv_iv / k_well)
        if L_core.b > iv_rat(1, 6).a:
            L_core = iv_rat(1, 6)
        n_core = 24
        hc = (iv.mpf(2) * L_core) / iv.mpf(n_core)
        area_c = hc * hc
        I_core = iv.mpf(0)
        h1_s = v_omega + iv_rat(4, 5) * dv_iv
        h2_s = v_omega + iv_rat(9, 10) * dv_iv
        for i in range(n_core):
            x1 = iv.mpf([(-L_core + iv.mpf(i) * hc).a, (-L_core + iv.mpf(i + 1) * hc).b])
            for j in range(n_core):
                x2 = iv.mpf([(-L_core + iv.mpf(j) * hc).a, (-L_core + iv.mpf(j + 1) * hc).b])
                sh1 = iv.sin(x1 * half)
                sh2 = iv.sin(x2 * half)
                sh12 = iv.sin((x1 + x2) * half)
                s1_c = iv.mpf(2) * ((sh1 ** 2) + (sh2 ** 2) + (sh12 ** 2))
                y_c = iv.mpf(4) * sh1 * sh2 * sh12
                # Exact zero-cancellation formula: V(omega e^{iH}) - V(omega I) = (6*bA - bF/2)*s1 + (sqrt(3)/2)*bF*y - bA*(s1^2 + y^2)
                dV_c = (iv.mpf(6) * bA - half * bF) * s1_c + sq3_2 * bF * y_c - bA * ((s1_c ** 2) + (y_c ** 2))
                v_val = v_omega + dV_c
                assert v_val.b <= h1_s.a, f"Core box exceeded H1_s at bF={bF_int}: {v_val.b} > {h1_s.a}"
                I_core += su3_weyl_sq(x1, x2) * iv.exp(-dV_c) * area_c
        I_core_lo = iv.mpf((I_core / weyl_norm).a)
        assert I_core_lo.a > 0

        # By Theorem 1.4, any path from omega I to I or omega^2 I crosses height >= v_omega + dv.
        # Since Q_core is connected, contains omega I, and satisfies V <= h1_s everywhere,
        # Q_core lies strictly inside the connected component C_{h1_s} of {V <= h1_s} containing omega I.
        # Global upper bound on |grad_K V|^2 on SU(3):
        # |dV/dt_j| <= |bF| + 6*bA => sum (g_j - mean)^2 <= sum g_j^2 <= 3*(|bF| + 6*bA)^2.
        gmax_sq = iv.mpf(3) * (abs(bF) + iv.mpf(6) * bA) ** 2
        # Normalized Dirichlet energy upper bound (dividing out Z^{-1} exp(-v_omega)):
        # int_{ramp} |grad f|^2 exp(-(V - v_omega)) dHaar <= (gmax_sq / (h2_s - h1_s)^2) * exp(-(h1_s - v_omega))
        I_dir_ub = (gmax_sq / ((h2_s - h1_s) ** 2)) * iv.exp(-(h1_s - v_omega))

        # 3) Variance lower bound:
        # For bF <= 0: by conjugation symmetry g -> conj(g) mapping C_{H2}(omega I) to disjoint C_{H2}(omega^2 I),
        # mu(supp(f)) <= 1/2 EXACTLY, so by Cauchy-Schwarz Var(f) >= (1/2) * E[f^2]!
        # For bF > 0: since V(omega I) - V(I) = (9/2) * bF >= 135, check mu(C_{H2}) <= (1/2) rigorously via Z_main_lo!
        if bF_int <= 0:
            var_factor = iv_rat(1, 2)
            # For bF <= 0, Z_main_lo >= 2 * I_core_lo (two symmetric wells omega I, omega^2 I!)
            # Actually for entropy lower bound we only need C_LS >= C_P universally!
            cp_lb = var_factor * (I_core_lo / I_dir_ub)
            log_cp_lb = iv.log(cp_lb)
            log_cls_lb = log_cp_lb
        else:
            # Rigorous lower bound on Z_main around I (shifted by v_I):
            L0 = iv.mpf(4) / iv.sqrt(bF + iv.mpf(6) * bA)
            if L0.b > iv_rat(1, 3).a:
                L0 = iv_rat(1, 3)
            n_m = 20
            hm = (iv.mpf(2) * L0) / iv.mpf(n_m)
            area_m = hm * hm
            Z_I = iv.mpf(0)
            for i in range(n_m):
                t1 = iv.mpf([(-L0 + iv.mpf(i) * hm).a, (-L0 + iv.mpf(i + 1) * hm).b])
                for j in range(n_m):
                    t2 = iv.mpf([(-L0 + iv.mpf(j) * hm).a, (-L0 + iv.mpf(j + 1) * hm).b])
                    sh1 = iv.sin(t1 * half)
                    sh2 = iv.sin(t2 * half)
                    sh12 = iv.sin((t1 + t2) * half)
                    s0_m = iv.mpf(2) * ((sh1 ** 2) + (sh2 ** 2) + (sh12 ** 2))
                    y0_m = iv.mpf(4) * sh1 * sh2 * sh12
                    dV_I = (bF + iv.mpf(6) * bA) * s0_m - bA * ((s0_m ** 2) + (y0_m ** 2))
                    Z_I += su3_weyl_sq(t1, t2) * iv.exp(-dV_I) * area_m
            Z_I_lo = iv.mpf((Z_I / weyl_norm).a)
            # Upper bound on mu(C_{H2}): since V >= v_omega on C_{H2},
            # mu(C_{H2}) <= exp(-(v_omega - v_I)) / Z_I_lo = exp(-(9/2)*bF) / Z_I_lo!
            gap_wI = v_omega - v_I
            mu_supp_ub = iv.exp(-gap_wI) / Z_I_lo
            assert mu_supp_ub.b < iv_rat(1, 100).a, f"mu_supp_ub too large at bF={bF_int}: {mu_supp_ub}"
            cp_lb = (iv.mpf(1) - mu_supp_ub) * (I_core_lo / I_dir_ub)
            log_cp_lb = iv.log(cp_lb)
            # Entropy lower bound: Ent(f^2) >= E[f^2] log(1/E[f^2]) - e^{-1} mu(ramp)
            # Note E[f^2] <= mu(supp) <= mu_supp_ub, and mu(ramp) <= exp(-(h1_s - v_I)) / Z_I_lo,
            # while E[f^2] >= I_core_lo * exp(-gap_wI) / Z (actually compare ratios where Z cancels!):
            # Wait: mu(ramp) / (Z^{-1} exp(-v_omega)) <= exp(-(h1_s - v_omega))!
            # So Ent(f^2) / (2 E(f)) >= (I_core_lo * log(1/mu_supp_ub) - exp(-1) * exp(-(h1_s - v_omega))) / (2 * I_dir_ub)
            # Check that I_core_lo * log(1/mu_supp_ub) >> exp(-1) * exp(-(h1_s - v_omega))!
            ent_num = I_core_lo * iv.log(iv.mpf(1) / mu_supp_ub) - iv.exp(iv.mpf(-1)) * iv.exp(-(h1_s - v_omega))
            cls_lb = ent_num / (iv.mpf(2) * I_dir_ub)
            log_cls_lb = iv.log(cls_lb) if cls_lb.a > cp_lb.a else log_cp_lb

        rows.append(
            {
                "beta_A": bA_int,
                "beta_F": bF_int,
                "regime": regime,
                "exact_barrier_dv": fmt_lower_6(dv_iv),
                "exact_barrier_dv_rational": f"{dv_exact.numerator}/{dv_exact.denominator}",
                "log_cp_lower": fmt_lower_6(log_cp_lb),
                "log_cls_lower": fmt_lower_6(log_cls_lb),
            }
        )
    return rows


def certify_all_n_universality_table() -> list[dict[str, object]]:
    """Exact 55-digit enclosures of center-spinodal thresholds alpha_c(N, k) = -2N / cos(2pi k / N),
    cubic coefficient (N/3)*tan(2pi k / N), local center-sector degeneracy class, and global
    unimodality status (unimodal for N in {2, 3}; permanent zeta_1*I metastability for N >= 4
    because cos(2pi/N) >= 0) for N in {2, 3, 4, 5, 6}."""
    rows = []
    for N in (2, 3, 4, 5, 6):
        # For N >= 4, cos(2*pi/N) >= 0, so zeta_1*I and zeta_{N-1}*I have strictly positive Hessian
        # (2*N*bA + bF*cos(2*pi/N))*g_K >= 2*N*bA*g_K > 0 for ALL bF > 0, bA > 0!
        global_regime = "unimodal_sharp" if N <= 3 else "metastable_zeta1_wells"
        for k in range(1, N // 2 + 1):
            ang = iv.mpf(2 * k) * iv.pi / iv.mpf(N)
            cs = iv.cos(ang)
            if cs.b >= 0:
                continue
            sn = iv.sin(ang)
            alpha_c = iv.mpf(-2 * N) / cs
            action_gap_ratio = iv.mpf(N) * (iv.mpf(1) - cs) * alpha_c
            if 2 * k == N:
                # Exact algebraic identity sin(pi) = 0 at the real antipode -I
                uclass = "A3_quartic_isotropic"
                cubic_coeff = ["0.000000", "0.000000"]
                exponents = "(-1/2, +1/2)"
            else:
                uclass = "A2_cubic"
                cc = (iv.mpf(N) / iv.mpf(3)) * (sn / cs)
                cubic_coeff = [fmt_lower_6(cc), fmt_upper_6(cc)]
                exponents = "(-2/3, +1/3)"
            rows.append(
                {
                    "N": N,
                    "k": k,
                    "local_degeneracy_class": uclass,
                    "local_bump_exponents_cp_cls": exponents,
                    "global_regime_at_line": global_regime,
                    "alpha_c_enclosure": [fmt_lower_6(alpha_c), fmt_upper_6(alpha_c)],
                    "cubic_coeff_enclosure": cubic_coeff,
                    "action_gap_over_ba_enclosure": [
                        fmt_lower_6(action_gap_ratio),
                        fmt_upper_6(action_gap_ratio),
                    ],
                }
            )
    return rows


def main() -> None:
    ast_counts = ast_audit_zero_float(Path(__file__))
    assert ast_counts == [0, 0, 0, 0], f"AST zero-float violation: {ast_counts}"

    lean_audit = audit_lean_axioms()
    weyl_check = certify_weyl_normalization()
    lyap_cert = certify_lyapunov_compact_complement()
    su3_spinodal = certify_su3_spinodal_bumps()
    su3_metastable = certify_su3_metastable_and_saddle_switch()
    all_n_table = certify_all_n_universality_table()

    locked_files = [
        "lean/SUNBhanotCreutzSpinodalLSI.lean",
        "lean/AuditAxioms.lean",
        "lean/audit_axioms_output.txt",
        "lean/lakefile.lean",
        "lean/lean-toolchain",
        "scripts/verify_zero_float.py",
    ]
    artifact_sha256 = {rel: sha256_file(ROOT / rel) for rel in locked_files}

    payload = {
        "schema_version": "1.0",
        "precision_dps": 55,
        "rounding_mode": "6-decimal mathematically directed outward rounding",
        "ast_zero_float_counts": ast_counts,
        "lean_audit": lean_audit,
        "su3_weyl_normalization_check": weyl_check,
        "su3_lyapunov_compact_complement_cert": lyap_cert,
        "su3_cubic_spinodal_bump_certs": su3_spinodal,
        "su3_metastable_and_saddle_switch_certs": su3_metastable,
        "all_n_universality_dichotomy_table": all_n_table,
        "artifact_sha256": artifact_sha256,
    }
    canonical_bytes = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    payload_sha256 = hashlib.sha256(canonical_bytes).hexdigest()
    report = dict(payload)
    report["report_payload_sha256"] = payload_sha256

    CERT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print("PASS_INTERVAL_AND_EXACT_Q")
    print(f"AST_AUDIT: {ast_counts}")
    print(f"LEAN_AUDIT: {lean_audit['status']}")
    print(f"WEYL_NORM: {weyl_check['weyl_integral_enclosure']}")
    print(
        f"LYAPUNOV_COMPACT_K: boxes={lyap_cert['boxes_processed']} "
        f"(balls={lyap_cert['boxes_pruned_excluded_balls']}, "
        f"grad2={lyap_cert['boxes_certified_grad2']}, "
        f"lap={lyap_cert['boxes_certified_neg_half_lap']}, uncert=0)"
    )
    for row in su3_spinodal:
        print(
            f"SU3_SPINODAL bA={row['beta_A']}: bA^(2/3)*C_P >= {row['scaled_cp_ba23_lower']}, "
            f"C_LS/bA^(1/3) >= {row['scaled_cls_over_ba13_lower']}, "
            f"Ent/(2*bA*Var) >= {row['bump_ent_over_2ba_var_lower']}"
        )
    for row in su3_metastable:
        print(
            f"SU3_META bF={row['beta_F']:+3d} ({row['regime']}): dV={row['exact_barrier_dv']} "
            f"({row['exact_barrier_dv_rational']}), logC_P >= {row['log_cp_lower']}, logC_LS >= {row['log_cls_lower']}"
        )
    print(f"REPORT_PAYLOAD_SHA256: {payload_sha256}")


if __name__ == "__main__":
    main()
