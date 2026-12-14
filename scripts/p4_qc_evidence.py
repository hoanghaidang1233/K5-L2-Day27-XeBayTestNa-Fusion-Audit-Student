"""P4 (Truong QC) - tach calibration va dong bo bang px xe do / xe chay, theo camera x sequence.

Usage (tu goc repo; data o ../sequence_0N hoac data/sequence_0N):
  python scripts/p4_qc_evidence.py --data .. --seqs 01 02 03 04 --out ket-qua/qc_px_static_moving.csv
Dung cung residual va moving_speed_ms voi fusion_checks_l2.py (doc ket-qua/thresholds.yaml).
"""
import argparse, csv, sys
from pathlib import Path
import numpy as np, yaml

sys.path.insert(0, str(Path(__file__).parent))
import fusion_checks_l2 as F


def med(v):
    return round(float(np.median(v)), 1) if len(v) else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    ap.add_argument("--seqs", nargs="+", default=["01", "02", "03", "04"])
    ap.add_argument("--thresholds", default="ket-qua/thresholds.yaml")
    ap.add_argument("--split", type=int, default=8, help="frame tach truoc/sau (calib_step seq01 cam03)")
    ap.add_argument("--out", default="ket-qua/qc_px_static_moving.csv")
    a = ap.parse_args()
    th = {**F.DEFAULTS, **(yaml.safe_load(Path(a.thresholds).read_text(encoding="utf-8")) or {})}
    cols = ["seq", "cam", "static_px", "moving_px", "gap_px", f"static_px_f<{a.split}", f"static_px_f>={a.split}",
            f"moving_px_f<{a.split}", f"moving_px_f>={a.split}", "slope_px_per_ms", "intercept_px", "signature"]
    with open(a.out, "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h); w.writerow(cols)
        for s in a.seqs:
            ctx = F.load_context(Path(a.data) / f"sequence_{s}", th)
            for cam in ctx["calib"]["intrinsic"]:
                R = [r for r in ctx["residuals"] if r["cam"] == cam]
                st = [r["px"] for r in R if not r["moving"]]; mv = [r["px"] for r in R if r["moving"]]
                xs, ys = [], []
                for tid, v in ctx["speeds"].items():
                    px = [r["px"] for r in R if r["track_id"] == tid]
                    if px:
                        xs.append(v); ys.append(np.median(px))
                slope, icpt = np.polyfit(xs, ys, 1) if len(xs) > 1 else (0.0, 0.0)
                gap = float(np.median(mv) - np.median(st)) if st and mv else 0.0
                sig = "calib" if np.median(st) > 9 else ("sync" if gap > th["moving_px"] / 2 and slope > 1 else "ok")
                pick = lambda moving, early: [r["px"] for r in R if r["moving"] == moving and (r["frame"] < a.split) == early]
                w.writerow([s, cam, med(st), med(mv), round(gap, 1), med(pick(False, True)), med(pick(False, False)),
                            med(pick(True, True)), med(pick(True, False)), round(float(slope), 2), round(float(icpt), 1), sig])
    print("->", a.out)


if __name__ == "__main__":
    main()
