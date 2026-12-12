"""Zero-float pytest verification suite for Cycle #41 (sun-bhanot-creutz-spinodal-lsi)."""
from __future__ import annotations

import hashlib
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_PATH = ROOT / "certificates" / "report.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_report() -> dict:
    return json.loads(REPORT_PATH.read_text(encoding="utf-8"))


def test_verifier_ast_zero_float() -> None:
    rep = load_report()
    assert rep["ast_zero_float_counts"] == [0, 0, 0, 0]
    assert rep["precision_dps"] == 55


def test_lean_hygiene_and_zero_forbidden_axioms() -> None:
    rep = load_report()
    la = rep["lean_audit"]
    assert la["theorem_count"] == 15
    assert la["allowed_axioms_only"] == "[propext, Quot.sound]"
    assert la["forbidden_axioms_found"] == 0
    assert la["status"] == "15/15 CLEAN_AXIOMS_ZERO"
    audit_txt = (ROOT / "lean" / "audit_axioms_output.txt").read_text(encoding="utf-8")
    for bad in ("sorryAx", "Classical.choice", "Lean.ofReduceBool", "Lean.trustCompiler"):
        assert bad not in audit_txt


def test_report_integrity_and_sha256_lock() -> None:
    rep = load_report()
    locked = rep["artifact_sha256"]
    assert len(locked) == 6
    for rel, expected in locked.items():
        assert sha256_file(ROOT / rel) == expected, f"SHA-256 mismatch for {rel}"
    payload = {k: v for k, v in rep.items() if k != "report_payload_sha256"}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assert hashlib.sha256(canonical).hexdigest() == rep["report_payload_sha256"]


def test_weyl_normalization_and_compact_lyapunov_cert() -> None:
    rep = load_report()
    w_lo, w_hi = rep["su3_weyl_normalization_check"]["weyl_integral_enclosure"]
    assert Decimal(w_lo) <= Decimal("1") <= Decimal(w_hi)
    assert Decimal(w_hi) - Decimal(w_lo) < Decimal("0.30")
    ly = rep["su3_lyapunov_compact_complement_cert"]
    assert ly["uncertified_boxes"] == 0
    assert ly["boxes_processed"] > 0
    assert ly["excluded_trace_radius"] == "1/8"
    assert ly["certified_c_star_grad2_lower"] == "1/100"
    assert ly["certified_eta_star_neg_half_lap_lower"] == "1/40"


def test_su3_cubic_spinodal_bump_separation() -> None:
    rep = load_report()
    rows = rep["su3_cubic_spinodal_bump_certs"]
    assert [r["beta_A"] for r in rows] == [10, 40, 160, 640]
    for r in rows:
        assert r["beta_F"] == 12 * r["beta_A"]
        assert Decimal(r["scaled_cp_ba23_lower"]) > Decimal("0.0001")
        assert Decimal(r["scaled_cls_over_ba13_lower"]) > Decimal("0.002")
        assert Decimal(r["bump_ent_over_2ba_var_lower"]) > Decimal("15")


def test_su3_metastable_and_saddle_switch() -> None:
    rep = load_report()
    rows = rep["su3_metastable_and_saddle_switch_certs"]
    assert [r["beta_F"] for r in rows] == [-40, -20, 0, 60, 120, 180]
    by_bf = {r["beta_F"]: r for r in rows}
    assert by_bf[-40]["exact_barrier_dv_rational"] == "180/1"
    assert by_bf[-20]["exact_barrier_dv_rational"] == "170/1"
    assert by_bf[0]["exact_barrier_dv_rational"] == "160/1"
    assert by_bf[60]["exact_barrier_dv_rational"] == "135/2"
    assert by_bf[120]["exact_barrier_dv_rational"] == "20/1"
    assert by_bf[180]["exact_barrier_dv_rational"] == "5/2"
    assert Decimal(by_bf[-40]["log_cp_lower"]) > Decimal("100")
    assert Decimal(by_bf[0]["log_cp_lower"]) > Decimal("90")
    assert Decimal(by_bf[60]["log_cls_lower"]) > Decimal(by_bf[60]["log_cp_lower"])


def test_all_n_universality_dichotomy_table() -> None:
    rep = load_report()
    rows = rep["all_n_universality_dichotomy_table"]
    assert len(rows) == 6
    by_nk = {(r["N"], r["k"]): r for r in rows}
    assert by_nk[(2, 1)]["local_degeneracy_class"] == "A3_quartic_isotropic"
    assert by_nk[(2, 1)]["global_regime_at_line"] == "unimodal_sharp"
    assert by_nk[(3, 1)]["local_degeneracy_class"] == "A2_cubic"
    assert by_nk[(3, 1)]["global_regime_at_line"] == "unimodal_sharp"
    assert Decimal(by_nk[(3, 1)]["alpha_c_enclosure"][0]) <= Decimal("12") <= Decimal(by_nk[(3, 1)]["alpha_c_enclosure"][1])
    assert by_nk[(4, 2)]["local_degeneracy_class"] == "A3_quartic_isotropic"
    assert by_nk[(4, 2)]["global_regime_at_line"] == "metastable_zeta1_wells"
    assert Decimal(by_nk[(4, 2)]["alpha_c_enclosure"][0]) <= Decimal("8") <= Decimal(by_nk[(4, 2)]["alpha_c_enclosure"][1])
    assert by_nk[(5, 2)]["local_degeneracy_class"] == "A2_cubic"
    assert by_nk[(5, 2)]["global_regime_at_line"] == "metastable_zeta1_wells"
    assert by_nk[(6, 2)]["local_degeneracy_class"] == "A2_cubic"
    assert by_nk[(6, 2)]["global_regime_at_line"] == "metastable_zeta1_wells"
    assert by_nk[(6, 3)]["local_degeneracy_class"] == "A3_quartic_isotropic"
    assert by_nk[(6, 3)]["global_regime_at_line"] == "metastable_zeta1_wells"
