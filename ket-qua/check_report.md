# Bảng đúng/sai của bộ kiểm tra · Day 27

Cờ sinh bằng `scripts/fusion_checks_l2.py` với `ket-qua/thresholds.yaml` (ngưỡng mặc định, lý do ghi trên từng dòng). Cột "Đã xem / Đúng / Sai / Precision" điền sau khi P3 ghi lượt mở ảnh vào `ket-qua/audit_log.csv` và P2 điền `checked` / `correct` vào `ket-qua/flags_0N.csv`.

| Luật | Sequence | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| calib_step | 01 | 1 | | | | | cam03 f8–19, 1,10° (> 0,5°) |
| moving_only | 03 | 1 | | | | | cam05 f0–9, xe chạy − xe đỗ = 9,7 px (> 6 px) |
| size_plausible | 04 | 1 | | | | | track 5, l = 9,50 m (dải 3,0–6,0 m) |
| size_drift | 01 | 1 | | | | | track 3 f10–19, +25 % so với các frame đầu |
| yaw_flip | 03 | 1 | | | | | track 2 f6–9, nhảy 180° (> 120°) |
| implied_speed | 03 | 2 | | | | | track 4 và 6 f11–12, 84 m/s (> 50 m/s) |
| no_support | 04 | 1 | | | | | track 90 f4–11, < 10 điểm LiDAR |
| **Tổng** | | **8** | | | | | Luật nào < 3 cờ thì xem hết |

Sequence sạch (nếu có) và ngưỡng đã chỉnh vì nó:

- **Sequence 02: 0 cờ.** Kiểm xem có phải do ngưỡng quá lỏng không: trên `track_health_02.csv` (10 track) `size_cv` max = 0,0, `max_yaw_jump_deg` max = 0°, `l_mean` 4,21–4,63 m, `median_residual_px` max = 4,6 px; theo camera xe đỗ 1,6–2,1 px, xe chạy 2,3–3,1 px, gap ≤ 1,5 px (`ket-qua/qc_px_static_moving.csv`). Mọi số đều xa ngưỡng (size_cv 0,05; yaw 120°; moving_px 6 px), nên seq02 sạch theo số đo chứ không phải do ngưỡng lỏng. **Không chỉnh ngưỡng.**
- Siết ngưỡng cũng không có lợi: hạ `size_cv` xuống 0,02 sẽ cờ thêm track 4 và 6 của seq03 (0,0208 / 0,021), vốn đã bị `implied_speed` bắt. Với `moving_px`, gap lớn nhất ở camera sạch là 1,5 px còn camera lỗi là 7,5 px; 6 px đã nằm trong khoảng trống giữa hai cụm.

Phân biệt đồng bộ và calibration (px trung vị, `ket-qua/qc_px_static_moving.csv`):

| Seq · cam | Xe đỗ (px) | Xe chạy (px) | Gap | Dốc theo tốc độ (px/(m/s)) | Hệ số chặn (px) | Kết luận |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 01 · cam03, f0–7 | 1,4 | 2,9 | — | | | Khớp |
| 01 · cam03, f8–19 | 18,7 | 20,5 | ≈ 0 | −0,51 | 19,1 | **Calibration**: xe đỗ và xe chạy lệch như nhau, bước nhảy tại f8 (≈ 1,07°) |
| 03 · cam05 | 2,1 | 9,6 | 7,5 | 2,92 | −0,6 | **Đồng bộ**: xe đỗ khớp, xe chạy lệch và tăng theo tốc độ |
| Các camera còn lại | 1,6–3,1 | 1,7–3,1 | ≤ 1,5 | | | Khớp |

Câu chốt: ở 01-cam03 xe đỗ lệch 1,4 → 18,7 px từ frame 8 và xe chạy lệch 20,5 px (bằng xe đỗ) → calibration (`SNS`); ở 03-cam05 xe đỗ chỉ 2,1 px nhưng xe chạy 9,6 px, dốc 2,92 px/(m/s) → đồng bộ thời gian (`SNS`/`PRC`).

Nhánh C: recall = … / … (mẫu số = số lỗi nhóm đã xác nhận; đây là ước lượng).
