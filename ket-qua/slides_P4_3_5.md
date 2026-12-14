# Nội dung slide 3 và 5 (P4 soạn, P5 dựng vào present.pdf)

## Slide 3 · Calibration hay đồng bộ?

| | 01 · cam03 | 03 · cam05 |
| --- | --- | --- |
| Xe đỗ | 1,4 → **18,7 px** từ frame 8 | **2,1 px** (khớp) |
| Xe chạy | 2,9 → **20,5 px** (lệch như xe đỗ) | **9,6 px** (13,6 → 5,3 px) |
| Px theo tốc độ | dốc −0,51 px/(m/s), chặn **19,1 px** | dốc **2,92 px/(m/s)**, chặn −0,6 px |
| Theo thời gian | Bước nhảy tại f8 rồi giữ (≈ 1,07° > 0,5°) | Chỉ khi có xe chạy; cờ f0–9 gap 9,7 px |
| Kết luận | **Calibration** (`SNS`) | **Đồng bộ** (`SNS`/`PRC`) |

10 camera còn lại: xe đỗ 1,6–3,1 px, xe chạy 1,7–3,1 px → khớp.

## Slide 5 · Quyết định và điều kiện

- **01 cam03 f8–19 · Rework**: calib lại cam03; mở khi xe đỗ ≤ 3 px. f0–7 Release.
- **03 cam05 · Rework xe chạy**: bù time offset; mở khi gap xe chạy − xe đỗ ≤ 6 px mọi frame.
- **6 track nhãn · Hold → Rework**: 01-t3 `l` +25% · 03-t2 yaw 180° · 03-t4↔t6 nhầm ID (84 m/s) · 04-t5 `l` 9,50 m · 04-t90 box ma < 10 điểm.
- **10/12 camera Release**; seq05 Hold đến khi chạy holdout.
- Precision mỗi luật: điền `đúng/đã xem` từ `audit_log.csv` (chưa kiểm).
