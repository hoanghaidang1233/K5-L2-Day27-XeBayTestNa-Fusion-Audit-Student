# Quyết định bàn giao · Day 27

Người lập: P4 (Trưởng QC). Bằng chứng px: `ket-qua/qc_px_static_moving.csv` (sinh bằng `scripts/p4_qc_evidence.py`, cùng residual và `moving_speed_ms: 1.0` với `fusion_checks_l2.py`). Cờ: chạy `fusion_checks_l2.py` với `ket-qua/thresholds.yaml` hiện tại. **Đã xác nhận 11/11 cờ** (8 cờ seq 01–04 và 3 cờ holdout seq05) qua 14 lượt mở ảnh ghi trong `ket-qua/audit_log.csv`; cả 11 cờ `correct=yes`, nên mọi dòng Hold chuyển thành Rework.

| Sequence | Đơn vị (camera/track/đoạn) | Quyết định | Con số làm bằng chứng | Điều kiện |
| --- | --- | --- | --- | --- |
| 01 | cam03, frame 0–7 | Release | Xe đỗ 1,4 px, xe chạy 2,9 px | — |
| 01 | cam03, frame 8–19 | Rework (`SNS`) | Bước nhảy tại frame 8: xe đỗ 1,4 → 18,7 px (≈ 1,07°, vượt `calib_deg` 0,5°); xe chạy 20,5 px, lệch như xe đỗ; độ dốc theo tốc độ −0,51 px/(m/s), hệ số chặn 19,1 px → calibration, không phải đồng bộ | Calib lại extrinsic cam03 từ frame 8; mở lại khi px trung vị xe đỗ cam03 f8–19 ≤ 3 px và `calib_step` hết cờ |
| 01 | track 3, frame 10–19 | Rework (`LBL`) | `l` 4,35 → 5,44 m (+25%) từ frame 10; `size_cv` 0,111 | Đã xác nhận (lượt 4: f12 hộp dài hơn thân xe); sửa `l` về 4,35 m cho f10–19 |
| 01 | cam01, cam05 | Release | Xe đỗ 2,4 / 2,4 px; xe chạy 2,0 / 2,2 px | — |
| 02 | cam01, cam03, cam05 | Release | 0 cờ. Xe đỗ 1,7 / 1,6 / 2,1 px; xe chạy 2,3 / 3,1 / 2,5 px; `size_cv` mọi track = 0 | P1 xác nhận ngưỡng không quá lỏng (seq02 sạch cả trên số px, không chỉ do ngưỡng) |
| 03 | cam05, frame 0–19 (chỉ xe chạy) | Rework (`SNS`; `PRC` cũng chấp nhận) | Xe đỗ 2,1 px (khớp); xe chạy 9,6 px (13,6 px f0–7 → 5,3 px f8–19); độ dốc 2,92 px/(m/s), hệ số chặn −0,6 px → đồng bộ thời gian. `moving_only` chỉ cờ f0–9 (gap 9,7 px) vì track 10 (79,8 px) và track 8 (33,0 px) rời khung sau f4 / f15 | Ước lượng và bù time offset cam05; mở lại khi gap xe chạy − xe đỗ ≤ 6 px mọi frame. Xe đỗ cam05 giữ nguyên |
| 03 | track 2, frame 6–9 | Rework (`LBL`) | yaw −3,14 → 0,00 tại f6, quay lại −3,14 tại f10 (nhảy 180° > `yaw_jump_deg` 120) | Đã xác nhận (lượt 7: hướng đầu xe lật ở f6, trở lại ở f10); sửa yaw f6–9 về −3,14 |
| 03 | track 4 ↔ 6, frame 12–19 | Rework (`LBL`) | Cả hai đều xe đỗ (0,6 / 0,5 m/s) nhưng tại f12 đổi chỗ: x 23,1 ↔ 31,5 m, tốc độ ngầm 84 m/s (> `v_max_car_ms` 50) → nhầm ID | Đã xác nhận (lượt 8–9: ID 4 và 6 đổi xe tại f12); hoán đổi lại ID 4/6 cho f12–19 |
| 03 | cam01, cam03 | Release | Xe đỗ 2,2 / 2,1 px; xe chạy 1,7 / 2,2 px | — |
| 04 | track 5, frame 0–19 | Rework (`LBL`) | `l` = 9,50 m mọi frame (dải xe con 3,0–6,0 m) | Đã xác nhận (lượt 10: hộp dài hơn hẳn detection 2D, không có xe dài 9,5 m); sửa lại box theo xe thật (tách hoặc thu `l`) |
| 04 | track 90, frame 4–11 | Rework (`MDL`; `LBL` cũng chấp nhận) | 8 frame, < 10 điểm LiDAR trong box, đứng yên tại (22,0; −9,0), không khớp detection 2D nào (residual trống) → box ma | Đã xác nhận (lượt 11: hộp trên mặt đường trống, không có xe); xóa track 90 |
| 04 | cam01, cam03, cam05 | Release | Xe đỗ 2,6 / 1,8 / 3,1 px; xe chạy 2,1 / 2,9 / 2,3 px | — |
| 05 | cam01, frame 0–11 | Release | Xe đỗ 2,3 px, xe chạy 2,1 px | — |
| 05 | cam01, frame 12–19 | Rework (`SNS`) | `calib_step` 0,75° (> 0,5°) từ f12: xe đỗ 2,3 → 13,4 px, xe chạy 2,1 → 12,4 px, lệch như nhau → calibration (`ket-qua/qc_px_seq05.csv`) | Calib lại extrinsic cam01 từ frame 12; mở lại khi px trung vị xe đỗ cam01 f12–19 ≤ 3 px và `calib_step` hết cờ |
| 05 | track 3 ↔ 8, frame 15–19 | Rework (`LBL`) | Tại f15 hai track đổi tọa độ: t3 (18,9; −6,1) → (13,6; 1,8), t8 (14,3; 1,8) → (18,9; −6,0); tốc độ ngầm 95 / 91 m/s (> 50). t3 là xe đỗ (0,66 m/s), t8 xe chạy (6,18 m/s) → nhầm ID | Đã xác nhận (lượt 13–14: ID 3 và 8 đổi xe tại f15); hoán đổi lại ID 3/8 từ f15 |
| 05 | cam03, cam05 | Release | Xe đỗ 2,3 / 2,2 px; xe chạy 2,6 / 2,1 px; 0 cờ | — |

Mã nguyên nhân: `LBL` (người gán nhãn; box ma chấp nhận cả `MDL`), `MDL` (mô hình tiền gán nhãn / box ma), `SNS` (cảm biến/calib; đồng bộ chấp nhận cả `PRC`), `PRC` (quy trình/xử lý dữ liệu; đồng bộ chấp nhận cả `SNS`).

## Tóm tắt

- 15 camera × sequence (gồm holdout 05): 12 Release, 3 Rework (01-cam03 từ f8 và 05-cam01 từ f12: calibration; 03-cam05: đồng bộ). Không Hold cả sequence nào.
- 8 cờ nhãn ở 6 đơn vị track: cả 8 cờ đã xác nhận đúng trên ảnh → Rework (5 `LBL` gồm 05-t3↔t8, 1 `MDL`).
- Holdout 05 chạy một lần với ngưỡng đã khóa `lock-d27` vẫn bắt được đúng hai kiểu lỗi đã gặp ở 4 sequence luyện (bước nhảy calibration, nhầm ID) → ngưỡng tổng quát được.
- Lượt CVAT P4 đề nghị P3 dùng (≤ 30): 01-cam03 f7 vs f8 (2), 03-cam05 f2 và f15 (2), 6 đơn vị track nhãn (6 lượt, 05-t3↔t8 xem f14/f15) + 05-cam01 f11 vs f12 (2) = 14 lượt.

## Ghi chú ràng buộc

- Số px phụ thuộc `moving_speed_ms: 1.0` (xe "đỗ" có tốc độ nhãn 0,4–0,8 m/s do dao động nhãn; xe chạy 6,8–13,4 m/s). P1 đổi ngưỡng này thì chạy lại `p4_qc_evidence.py`.
- Track 8 ở 01-cam03 (4,4 px) và track 10 (10,3 px) thấp hơn các xe khác vì phần lớn frame của chúng trước f8 hoặc rời khung; không đổi kết luận calibration (hệ số chặn 19,1 px).
