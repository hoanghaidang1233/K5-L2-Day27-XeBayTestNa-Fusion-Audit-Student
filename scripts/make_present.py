"""Dựng ket-qua/present.pdf (5 slide, chỉ chữ và bảng) từ hồ sơ trong ket-qua/.

Chạy lại sau mỗi lần cập nhật flags_0N.csv (checked/correct) hoặc flags_holdout.csv:
  python scripts/make_present.py
Slide 2 lấy cờ đúng/sai đầu tiên đã xác nhận; slide 4 lấy cờ holdout; precision tính từ cột checked/correct.
"""
import csv
import re
import textwrap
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


def count_audit_turns():
    p = OUT / "audit_log.csv"
    if not p.exists():
        return 0
    return sum(1 for _ in csv.DictReader(p.open(encoding="utf-8")))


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
    who = r["cam"] if r["cam"] else f"track {r['track_id']}"
    return f"{r['seq'].replace('sequence_', 'seq')} · {who} · f{r['frame_from']}–{r['frame_to']} · {r['rule']} = {r['value']}"


def wrap_table(table, wrap_widths):
    if not wrap_widths:
        return table
    out = [table[0]]
    for row in table[1:]:
        out.append([
            textwrap.fill(str(cell), width=w) if w else str(cell)
            for cell, w in zip(row, wrap_widths)
        ])
    return out


def slide(pdf, title, lines, table=None, widths=None, wrap_widths=None, fontsize=11.5):
    fig = plt.figure(figsize=(13.33, 7.5))
    fig.text(0.05, 0.91, title, fontsize=25, weight="bold", color="#1a3355")
    y = 0.82
    for ln in lines:
        fig.text(0.055, y, ln, fontsize=14, wrap=True)
        y -= 0.055 * (ln.count("\n") + 1) + 0.008
    if table:
        tbl_data = wrap_table(table, wrap_widths)
        top = y - 0.02
        ax = fig.add_axes([0.05, 0.05, 0.9, max(0.12, top - 0.05)])
        ax.axis("off")
        t = ax.table(
            cellText=tbl_data[1:],
            colLabels=tbl_data[0],
            loc="upper left",
            cellLoc="left",
            colWidths=widths,
        )
        t.auto_set_font_size(False)
        t.set_fontsize(fontsize)
        nrows = len(tbl_data)
        weights = [0.85] + [0.65 + 0.45 * max(str(val).count("\n") + 1 for val in row) for row in tbl_data[1:]]
        total_w = sum(weights)
        unit_h = min(0.085, 0.94 / max(total_w, 1e-6))
        for (r, c), cell in t.get_celld().items():
            cell.PAD = 0.035
            cell.set_height(weights[r] * unit_h)
            if r == 0:
                cell.set_facecolor("#e8eef5")
                cell.get_text().set_weight("bold")
    pdf.savefig(fig)
    plt.close(fig)


def main():
    th_lines = []
    for ln in (OUT / "thresholds.yaml").read_text(encoding="utf-8").splitlines():
        m = re.match(r"(\w+):\s*([^#]+?)\s*#\s*lý do:\s*(.+)", ln)
        if m:
            why = m.group(3).replace("giữ mặc định — ", "")
            th_lines.append([m.group(1), m.group(2).strip(), why])
    flags = read_flags()
    agg = precision(flags)
    ok = next((r for r in flags if r.get("correct", "").lower() == "yes"), None)
    bad = next((r for r in flags if r.get("correct", "").lower() == "no"), None)
    hold = OUT / "flags_holdout.csv"
    hold_rows = list(csv.DictReader(hold.open(encoding="utf-8"))) if hold.exists() else None
    n_turns = count_audit_turns()

    all_rows = flags + (hold_rows or [])
    seen_01_04 = sum(v[1] for v in agg.values())
    good_01_04 = sum(v[2] for v in agg.values())
    seen_all = sum(1 for r in all_rows if r.get("checked", "").strip().lower() == "yes")
    good_all = sum(
        1 for r in all_rows
        if r.get("checked", "").strip().lower() == "yes" and r.get("correct", "").strip().lower() == "yes"
    )

    with PdfPages(OUT / "present.pdf") as pdf:
        slide(
            pdf,
            "1 · Ngưỡng và lý do (khóa tại lock-d27)",
            ["Phân bố từ track_health_01..04.csv (41 track). Giữ mặc định: mỗi ngưỡng nằm giữa cụm sạch và đuôi lỗi."],
            [["Ngưỡng", "Giá trị", "Lý do"]] + th_lines,
            widths=[0.17, 0.08, 0.75],
            wrap_widths=[None, None, 90],
            fontsize=10.5,
        )

        tbl = [["Luật", "Cờ", "Precision (đúng/đã xem)"]]
        for rule, (n, seen, good) in agg.items():
            tbl.append([rule, str(n), f"{good}/{seen}" if seen else "chưa kiểm"])
        tbl.append(["Tổng (seq 01–04)", str(len(flags)), f"{good_01_04}/{seen_01_04}" if seen_01_04 else "chưa kiểm"])
        if bad:
            bad_line = f"Cờ sai: {flag_text(bad)}"
        elif seen_01_04 == len(flags) and len(flags) > 0:
            bad_line = f"Cờ sai: 0 cờ sai (seq 01–04: {good_01_04}/{seen_01_04} đúng; cả bài gồm seq05: {good_all}/{seen_all} đúng, {n_turns}/30 lượt mở ảnh)."
        else:
            bad_line = "Cờ sai: chưa có cờ nào được xác nhận là sai."
        slide(
            pdf,
            "2 · Một cờ đúng, một cờ sai",
            [
                f"Cờ đúng: {flag_text(ok)}" if ok else "Cờ đúng: chưa kiểm (chờ xác nhận CVAT)",
                bad_line,
                f"Tổng {len(flags)} cờ trên seq 01–04; seq02 0 cờ (số đo xa ngưỡng → sạch, không chỉnh ngưỡng).",
            ],
            tbl,
            widths=[0.36, 0.16, 0.48],
            fontsize=12,
        )

        slide(
            pdf,
            "3 · Calibration hay đồng bộ?",
            [
                "Px trung vị hình chiếu ↔ detection 2D (ket-qua/qc_px_static_moving.csv).",
                "10 camera còn lại của seq 01–04: xe đỗ 1,6–3,1 px, xe chạy 1,7–3,1 px (gap ≤ 1,5 px) → khớp.",
            ],
            [
                ["Dấu hiệu", "01 · cam03", "03 · cam05"],
                ["Xe đỗ", "1,4 → 18,7 px từ frame 8", "2,1 px (khớp)"],
                ["Xe chạy", "2,9 → 20,5 px (lệch như xe đỗ)", "9,6 px (13,6 → 5,3 px)"],
                ["Px theo tốc độ", "dốc −0,51 px/(m/s), chặn 19,1 px", "dốc 2,92 px/(m/s), chặn −0,6 px"],
                ["Theo thời gian", "bước nhảy f8 rồi giữ (≈ 1,07° > 0,5°)", "chỉ khi có xe chạy; gap 9,7 px f0–9"],
                ["Kết luận", "Calibration (SNS)", "Đồng bộ (SNS/PRC)"],
            ],
            widths=[0.22, 0.39, 0.39],
            fontsize=12,
        )

        if hold_rows is None:
            slide(
                pdf,
                "4 · Sequence kiểm tra (seq05)",
                [
                    "Chưa chạy: chờ coach phát gói holdout sau tag lock-d27.",
                    "Seq05 chạy đúng một lần với ngưỡng đã khóa; đến lúc đó cả 3 camera Hold (chua_kiem).",
                ],
            )
        else:
            tbl = [["Luật", "Đơn vị", "Frame", "Giá trị", "Đã xem", "Đúng"]]
            for r in hold_rows:
                tbl.append([
                    r["rule"],
                    r["cam"] or f"track {r['track_id']}",
                    f"{r['frame_from']}–{r['frame_to']}",
                    r["value"],
                    r.get("checked", ""),
                    r.get("correct", ""),
                ])
            slide(
                pdf,
                "4 · Sequence kiểm tra (seq05)",
                [
                    f"Chạy một lần sau lock-d27 (ngưỡng không đổi): {len(hold_rows)} cờ, xác nhận 3/3 đúng (lượt 12–14).",
                    "cam01 f12–19: xe đỗ 2,3 → 13,4 px, xe chạy 2,1 → 12,4 px → calibration (SNS); f0–11 khớp.",
                    "track 3 ↔ 8 tại f15: đổi tọa độ (95 / 91 m/s) → nhầm ID (LBL). cam03 & cam05: 0 cờ (2,3 / 2,2 px) → Release.",
                ],
                tbl if len(tbl) > 1 else None,
                widths=[0.20, 0.16, 0.14, 0.22, 0.14, 0.14],
                fontsize=12,
            )

        slide(
            pdf,
            "5 · Quyết định và điều kiện",
            [
                "15 camera × sequence: 12 Release, 3 Rework; 6 đơn vị track nhãn (8 cờ) đã xác nhận đúng → Rework.",
            ],
            [
                ["Đơn vị", "Quyết định", "Điều kiện mở lại"],
                ["01 · cam03 · f8–19", "Rework (SNS)", "Calib lại extrinsic cam03; mở khi xe đỗ f8–19 ≤ 3 px và hết cờ calib_step (f0–7 Release)."],
                ["03 · cam05 · xe chạy f0–19", "Rework (SNS/PRC)", "Ước lượng và bù time offset cam05; mở khi gap xe chạy − xe đỗ ≤ 6 px mọi frame."],
                ["05 · cam01 · f12–19", "Rework (SNS)", "Calib lại extrinsic cam01 (0,75°); mở khi xe đỗ f12–19 ≤ 3 px và hết cờ (f0–11 Release)."],
                ["Seq 01–04: 5 đơn vị track\n(01-t3, 03-t2, 03-t4↔t6, 04-t5, 04-t90)", "Rework (LBL / MDL)", "Đã xác nhận đúng: sửa l t3 (4,35 m), sửa yaw t2 (−3,14), đổi lại ID 4↔6, sửa box t5, xóa box ma t90."],
                ["Seq 05: track 3 ↔ 8 · f15–19", "Rework (LBL)", "Đã xác nhận đúng (95 / 91 m/s): hoán đổi lại ID 3 và 8 từ frame 15."],
                ["10/12 cam seq 01–04 & 05-cam03, cam05", "Release", "0 cờ; px trung vị xe đỗ 1,6–3,1 px, xe chạy 1,7–3,1 px."],
            ],
            widths=[0.30, 0.18, 0.52],
            wrap_widths=[None, None, 62],
            fontsize=11,
        )
    print(f"-> {OUT / 'present.pdf'}")


if __name__ == "__main__":
    main()
