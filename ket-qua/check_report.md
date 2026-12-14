# Bảng đúng/sai của bộ kiểm tra · Day 27

Cờ sinh bằng `scripts/fusion_checks_l2.py` với `ket-qua/thresholds.yaml` (ngưỡng mặc định, lý do ghi trên từng dòng). Cột "Đã xem / Đúng / Sai / Precision" điền sau khi P3 ghi lượt mở ảnh vào `ket-qua/audit_log.csv` và P2 điền `checked` / `correct` vào `ket-qua/flags_0N.csv`.

| Luật | Sequence | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| calib_step | 01 | 1 | 1 | 1 | 0 | 1/1 | cam03 f8–19 1.10 deg |
| size_drift | 01 | 1 | 1 | 1 | 0 | 1/1 | t3 f10–19 25% vs first frames |
| implied_speed | 03 | 2 | 2 | 2 | 0 | 2/2 | t4 f11–12 84 m/s; t6 f11–12 84 m/s |
| moving_only | 03 | 1 | 1 | 1 | 0 | 1/1 | cam05 f0–9 moving-static 9.7 px |
| yaw_flip | 03 | 1 | 1 | 1 | 0 | 1/1 | t2 f6–9 heading jump > threshold |
| no_support | 04 | 1 | 1 | 1 | 0 | 1/1 | t90 f4–11 < 10 pts |
| size_plausible | 04 | 1 | 1 | 1 | 0 | 1/1 | t5 f0–19 l=9.50 w=1.77 h=1.50 |
| calib_step | 05 (holdout) | 1 | 1 | 1 | 0 | 1/1 | cam01 f12–19 0.75 deg |
| implied_speed | 05 (holdout) | 2 | 2 | 2 | 0 | 2/2 | t3 f14–15 95 m/s; t8 f14–15 91 m/s |
| **Tổng** | | **11** | **11** | **11** | **0** | **11/11** | Quỹ lượt đã dùng 14/30 |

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

## Kiểm chéo bằng số liệu thô (KHÔNG phải lượt mở ảnh)

Đọc trực tiếp `labels.json` và point cloud `lidar/*.pcd` (điểm cao hơn mặt đường 0,2 m, cùng cách đếm với luật `no_support`). Đây là bằng chứng số, không tính vào quỹ 30 lượt và không thay cho xác nhận trên CVAT; cột `checked`/`correct` chỉ điền sau khi có người mở ảnh.

| Cờ | Số liệu thô | Gợi ý kết luận | Lượt CVAT để chốt |
| --- | --- | --- | --- |
| 01 · track 3 · size_drift | `l` = 4,35 m ở f0–9, nhảy lên 5,44 m từ f10. Điểm LiDAR trong hộp trải dọc ±2,2 m (≈ 4,4 m) ở cả f5 và f12 → xe không đổi, hộp dài thêm ≈ 1,1 m | Đúng · `LBL` | f12 cam01 |
| 03 · track 2 · yaw_flip | yaw = −3,14 ở f4–5, 0,00 ở f6–9, −3,14 lại từ f10; xe đỗ (0,48 m/s) | Đúng · `LBL` | f7 cam01 |
| 03 · track 4 / 6 · implied_speed | f11: t4 (23,0; 5,4), t6 (31,5; 5,3) → f12: t4 (31,5; 5,3), t6 (23,1; 5,3). Hai xe đỗ đổi tọa độ cho nhau đúng 8,5 m | Đúng · nhầm ID · `LBL` | f11 và f12 cam03 |
| 04 · track 5 · size_plausible | l = 9,50 m. Điểm LiDAR (theo dải 1 m dọc hộp): 0, 0, 93, 48, 45, 59, 40, 90, 0, 0 → điểm chỉ phủ ≈ 6 m giữa, hai đầu 2 m trống, không có khoảng hở giữa (không phải 2 xe) | Đúng · hộp quá dài cho một xe · `LBL` | f5 cam01 |
| 04 · track 90 · no_support | 0 điểm trên mặt đường trong hộp ở cả 8 frame f4–11 (xe đỗ bên cạnh, track 1, có 367 điểm); không khớp detection 2D nào | Đúng · box ma · `MDL`/`LBL` | f7 cam01 |
| 01 · cam03 · calib_step | Xem bảng px xe đỗ / xe chạy ở trên (1,4 → 18,7 px từ f8, xe chạy 20,5 px) | Đúng · calibration · `SNS` | f7 và f8 cam03 |
| 03 · cam05 · moving_only | Xe đỗ 2,1 px, xe chạy 9,6 px, dốc 2,92 px/(m/s) | Đúng · đồng bộ · `SNS`/`PRC` | f2 cam05 (xe đỗ + xe chạy) |

Nhánh C: recall = … / … (mẫu số = số lỗi nhóm đã xác nhận; đây là ước lượng).
