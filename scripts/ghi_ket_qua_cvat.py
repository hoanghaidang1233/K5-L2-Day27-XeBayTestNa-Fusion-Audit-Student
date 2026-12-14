"""Ghi kết quả xem CVAT vào hồ sơ: audit_log.csv, cột checked/correct, bảng precision, slide.

Người xem chỉ điền 2 cột trong local/ket_qua_cvat.csv cho những lượt ĐÃ MỞ ẢNH:
  ung_ho_co = yes  (ảnh cho thấy đúng lỗi cờ báo) | no (ảnh không có lỗi đó)
  finding   = một câu mô tả điều nhìn thấy trên ảnh
Lượt nào để trống = chưa xem, không được ghi vào audit_log.

  python scripts/ghi_ket_qua_cvat.py
"""
import csv
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "ket-qua"
SRC = ROOT / "local" / "ket_qua_cvat.csv"


def flag_files():
    files = {f"{i:02d}": OUT / f"flags_{i:02d}.csv" for i in range(1, 5)}
    files["05"] = OUT / "flags_holdout.csv"
    return files


def key_of(seq, row):
    unit = row["cam"] if row["kind"] in ("calib", "sync") else row["track_id"]
    return f"{seq}|{row['rule']}|{unit}"


def main():
    rows = [r for r in csv.DictReader(SRC.open(encoding="utf-8"))
            if r["ung_ho_co"].strip().lower() in ("yes", "no")]
    if not rows:
        sys.exit("Chưa có lượt nào điền ung_ho_co (yes/no) trong local/ket_qua_cvat.csv: không ghi gì.")
    missing = [r["luot"] for r in rows if not r["finding"].strip()]
    if missing:
        sys.exit(f"Lượt {missing} thiếu finding: ghi điều nhìn thấy trên ảnh rồi chạy lại.")

    # 1. audit_log.csv: chỉ các lượt đã mở ảnh
    per_track, per_seq = defaultdict(int), defaultdict(int)
    with (OUT / "audit_log.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["seq", "frame", "track_id", "cam", "reviewer", "reason", "finding"])
        for r in rows:
            w.writerow([f"sequence_{r['seq']}", r["frame"], r["track_id"], r["cam"], r["reviewer"],
                        r["reason"], r["finding"].strip()])
            per_track[(r["seq"], r["track_id"])] += 1
            per_seq[r["seq"]] += 1
    over = [k for k, v in per_track.items() if v > 3] + [k for k, v in per_seq.items() if v > 10]
    if len(rows) > 30 or over:
        print(f"CẢNH BÁO quỹ lượt: tổng {len(rows)}/30, vượt: {over}")

    # 2. checked/correct: cờ đúng khi mọi lượt gắn với nó đều ủng hộ
    verdict = defaultdict(list)
    for r in rows:
        verdict[r["flag"]].append(r["ung_ho_co"].strip().lower() == "yes")
    stats = defaultdict(lambda: [0, 0, 0, []])  # cờ, đã xem, đúng, ghi chú
    for seq, path in flag_files().items():
        if not path.exists():
            continue
        data = list(csv.DictReader(path.open(encoding="utf-8")))
        for row in data:
            k = key_of(seq, row)
            st = stats[(row["rule"], seq)]
            st[0] += 1
            if k in verdict:
                row["checked"], row["correct"] = "yes", "yes" if all(verdict[k]) else "no"
                st[1] += 1
                st[2] += row["correct"] == "yes"
            else:  # chưa có lượt trong audit_log thì không được coi là đã xem
                row["checked"], row["correct"] = "", ""
            st[3].append(f"{row['cam'] or 't' + row['track_id']} f{row['frame_from']}–{row['frame_to']} {row['value']}")
        with path.open("w", newline="", encoding="utf-8") as h:
            w = csv.DictWriter(h, fieldnames=list(data[0].keys()) if data else
                               ["seq", "kind", "cam", "track_id", "frame_from", "frame_to", "rule", "value", "checked", "correct"],
                               lineterminator="\n")
            w.writeheader()
            w.writerows(data)

    # 3. bảng precision trong check_report.md
    lines = ["| Luật | Sequence | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |",
             "| --- | --- | ---: | ---: | ---: | ---: | --- | --- |"]
    tot = [0, 0, 0]
    for (rule, seq), (n, seen, good, notes) in sorted(stats.items(), key=lambda x: (x[0][1], x[0][0])):
        label = seq + (" (holdout)" if seq == "05" else "")
        prec = f"{good}/{seen}" if seen else "chưa kiểm"
        lines.append(f"| {rule} | {label} | {n} | {seen} | {good} | {seen - good} | {prec} | {'; '.join(notes)} |")
        tot = [tot[0] + n, tot[1] + seen, tot[2] + good]
    lines.append(f"| **Tổng** | | **{tot[0]}** | **{tot[1]}** | **{tot[2]}** | **{tot[1] - tot[2]}** | "
                 f"**{tot[2]}/{tot[1]}** | Quỹ lượt đã dùng {len(rows)}/30 |")
    rep = OUT / "check_report.md"
    text = rep.read_text(encoding="utf-8")
    text = re.sub(r"\| Luật \| Sequence \|.*?\n\| \*\*Tổng\*\*[^\n]*", "\n".join(lines), text, count=1, flags=re.S)
    rep.write_text(text, encoding="utf-8", newline="\n")

    # 4. số lượt trong báo cáo nhóm, rồi dựng lại slide
    gr = ROOT / "report" / "team" / "group_report.md"
    g = gr.read_text(encoding="utf-8")
    g = re.sub(r"- Quỹ lượt mở ảnh đã dùng:[^\n]*",
               f"- Quỹ lượt mở ảnh đã dùng: `{len(rows)} / 30` lượt (chi tiết trong `ket-qua/audit_log.csv`); "
               f"precision tổng {tot[2]}/{tot[1]}, từng luật trong `check_report.md`.", g, count=1)
    gr.write_text(g, encoding="utf-8", newline="\n")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "make_present.py")], check=True)
    print(f"Đã ghi {len(rows)} lượt; cờ đã xem {tot[1]}/{tot[0]}, đúng {tot[2]}.")


if __name__ == "__main__":
    main()
