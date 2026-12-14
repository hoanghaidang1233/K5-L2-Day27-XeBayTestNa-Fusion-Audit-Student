"""Dựng ket-qua/present.pdf (5 slide, chỉ chữ và bảng) từ hồ sơ trong ket-qua/.

Chạy lại sau mỗi lần cập nhật flags_0N.csv (checked/correct) hoặc flags_holdout.csv:
  python scripts/make_present.py
Slide 2 lấy cờ đúng/sai đầu tiên đã xác nhận; slide 4 lấy cờ holdout; precision tính từ cột checked/correct.
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "ket-qua"


def read_flags():
    rows = []
    for p in sorted(OUT.glob("flags_0*.csv")):
        rows += list(csv.DictReader(p.open(encoding="utf-8")))
    return rows


def precision(rows):
    agg = defaultdict(lambda: [0, 0, 0])  # cờ, đã xem, đúng
    for r in rows:
        a = agg[r["rule"]]
        a[0] += 1
        if r.get("checked", "").strip().lower() == "yes":
            a[1] += 1
            a[2] += r.get("correct", "").strip().lower() == "yes"
    return agg


def flag_text(r):
    who = f"cam {r['cam']}" if r["cam"] else f"track {r['track_id']}"
    return f"{r['seq'].replace('sequence_', 'seq')} · {who} · f{r['frame_from']}–{r['frame_to']} · {r['rule']} = {r['value']}"


def slide(pdf, title, lines, table=None, widths=None):
    fig = plt.figure(figsize=(13.33, 7.5))
    fig.text(0.05, 0.9, title, fontsize=26, weight="bold", color="#1a3355")
    y = 0.8
    for ln in lines:
        fig.text(0.06, y, ln, fontsize=15, wrap=True)
        y -= 0.065
    if table:
        ax = fig.add_axes([0.05, 0.05, 0.9, max(0.1, y - 0.08)])
        ax.axis("off")
        t = ax.table(cellText=table[1:], colLabels=table[0], loc="upper left", cellLoc="left", colWidths=widths)
        t.auto_set_font_size(False)
        t.set_fontsize(12)
        t.scale(1, 1.6)
    pdf.savefig(fig)
    plt.close(fig)


def main():
    th_lines = []
    for ln in (OUT / "thresholds.yaml").read_text(encoding="utf-8").splitlines():
        m = re.match(r"(\w+):\s*([^#]+?)\s*#\s*lý do:\s*(.+)", ln)
        if m:
            why = m.group(3).replace("giữ mặc định — ", "")
            th_lines.append([m.group(1), m.group(2), why if len(why) <= 100 else why[:99] + "…"])
    flags = read_flags()
    agg = precision(flags)
    ok = next((r for r in flags if r.get("correct", "").lower() == "yes"), None)
    bad = next((r for r in flags if r.get("correct", "").lower() == "no"), None)
    hold = OUT / "flags_holdout.csv"
    hold_rows = list(csv.DictReader(hold.open(encoding="utf-8"))) if hold.exists() else None

    with PdfPages(OUT / "present.pdf") as pdf:
        slide(pdf, "1 · Ngưỡng và lý do (khóa tại lock-d27)",
              ["Phân bố từ track_health_01..04.csv (41 track). Giữ mặc định: mỗi ngưỡng nằm giữa cụm sạch và đuôi lỗi."],
              [["Ngưỡng", "Giá trị", "Lý do"]] + th_lines, widths=[0.16, 0.07, 0.77])

        tbl = [["Luật", "Cờ", "Precision (đúng/đã xem)"]]
        for rule, (n, seen, good) in agg.items():
            tbl.append([rule, str(n), f"{good}/{seen}" if seen else "chưa kiểm"])
        slide(pdf, "2 · Một cờ đúng, một cờ sai",
              [f"Cờ đúng: {flag_text(ok)}" if ok else "Cờ đúng: chưa kiểm (chờ xác nhận CVAT)",
               f"Cờ sai: {flag_text(bad)}" if bad else "Cờ sai: chưa có cờ nào được xác nhận là sai",
               f"Tổng {len(flags)} cờ trên seq 01–04; seq02 0 cờ (số đo xa ngưỡng → sạch, không chỉnh ngưỡng)."],
              tbl)

        slide(pdf, "3 · Calibration hay đồng bộ?",
              ["Px trung vị hình chiếu ↔ detection 2D (ket-qua/qc_px_static_moving.csv)."],
              [["", "01 · cam03", "03 · cam05"],
               ["Xe đỗ", "1,4 → 18,7 px từ frame 8", "2,1 px (khớp)"],
               ["Xe chạy", "2,9 → 20,5 px (lệch như xe đỗ)", "9,6 px (13,6 → 5,3 px)"],
               ["Px theo tốc độ", "dốc −0,51 px/(m/s), chặn 19,1 px", "dốc 2,92 px/(m/s), chặn −0,6 px"],
               ["Theo thời gian", "bước nhảy f8 rồi giữ (≈1,07° > 0,5°)", "chỉ khi có xe chạy; gap 9,7 px f0–9"],
               ["Kết luận", "Calibration (SNS)", "Đồng bộ (SNS/PRC)"],
               ["10 camera còn lại", "xe đỗ 1,6–3,1 px", "xe chạy 1,7–3,1 px → khớp"]])

        if hold_rows is None:
            slide(pdf, "4 · Sequence kiểm tra (seq05)",
                  ["Chưa chạy: chờ coach phát gói holdout sau tag lock-d27.",
                   "Seq05 chạy đúng một lần với ngưỡng đã khóa; đến lúc đó cả 3 camera Hold (chua_kiem)."])
        else:
            tbl = [["Luật", "Đơn vị", "Frame", "Giá trị", "Đã xem", "Đúng"]]
            for r in hold_rows:
                tbl.append([r["rule"], r["cam"] or f"track {r['track_id']}", f"{r['frame_from']}–{r['frame_to']}",
                            r["value"], r.get("checked", ""), r.get("correct", "")])
            slide(pdf, "4 · Sequence kiểm tra (seq05)",
                  [f"Chạy một lần sau lock-d27: {len(hold_rows)} cờ."], tbl if len(tbl) > 1 else None)

        slide(pdf, "5 · Quyết định và điều kiện",
              ["01 · cam03 f8–19 · Rework (SNS): calib lại cam03; mở khi xe đỗ ≤ 3 px. f0–7 Release.",
               "03 · cam05 · Rework xe chạy (SNS/PRC): bù time offset; mở khi gap ≤ 6 px mọi frame.",
               "01-t3 l +25% · 03-t2 yaw 180° · 03-t4↔t6 nhầm ID 84 m/s · 04-t5 l 9,50 m · 04-t90 box ma",
               "   → Hold, chuyển Rework (LBL / MDL) khi cờ được xác nhận đúng trên CVAT.",
               "05 · cam01 f12–19 · Rework (SNS, 0,75°) · 05-t3↔t8 nhầm ID 95/91 m/s → Hold.",
               "10/12 camera của seq 01–04 và cam03, cam05 của seq05: Release."])
    print(f"-> {OUT / 'present.pdf'}")


if __name__ == "__main__":
    main()
