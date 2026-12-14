# Báo cáo nhóm · Day 27

## 1. Thông tin nhóm

- Tên nhóm: XeBayTestNa
- Nhánh thực hiện: A (chỉ chỉnh ngưỡng; có thêm bảng px xe đỗ / xe chạy theo camera và hồi quy px theo tốc độ trong `ket-qua/qc_px_static_moving.csv`)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md) — P1 Trịnh Vinh Khánh, P2 Hoàng Hải Đăng, P3 Trần Ngọc Quân, P4 Nguyễn Khánh Trình, P5 Nguyễn Thiên Phúc.

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- Bảng ngưỡng đã khóa tại tag `lock-d27`: xem `ket-qua/thresholds.yaml`. Giữ toàn bộ ngưỡng mặc định vì trên 41 track của seq 01–04 mỗi ngưỡng nằm trong khoảng trống giữa cụm sạch và đuôi lỗi: `size_cv` 0,05 (40/41 track ≤ 0,021, một track 0,111); `yaw_jump_deg` 120 (40/41 track 0°, một track 180°); `moving_px` 6 (gap camera sạch ≤ 1,5 px, camera lỗi 7,5 px); `v_max_car_ms` 50 (tốc độ thật max 13,36 m/s); `calib_deg` 0,5 giữ theo tiêu chí lô.
- Bộ kiểm tra báo 8 cờ trên seq 01–04: `calib_step` 1, `moving_only` 1, `size_drift` 1, `yaw_flip` 1, `implied_speed` 2, `size_plausible` 1, `no_support` 1. Seq02 không có cờ; số đo của seq02 nằm xa mọi ngưỡng nên kết luận sạch, không chỉnh ngưỡng.
- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem `ket-qua/check_report.md`.
  - 01-cam03 từ frame 8: xe đỗ 1,4 → 18,7 px, xe chạy 20,5 px (lệch như nhau), hệ số chặn 19,1 px → **calibration** (`SNS`).
  - 03-cam05: xe đỗ 2,1 px, xe chạy 9,6 px, dốc 2,92 px/(m/s) → **đồng bộ thời gian** (`SNS`/`PRC`).
- Quỹ lượt mở ảnh đã dùng: `14 / 30` lượt (chi tiết trong `ket-qua/audit_log.csv`); precision tổng 11/11, từng luật trong `check_report.md`.

## 3. Kết quả sequence kiểm tra (sequence 05)

Tóm tắt cờ phát hiện trong `ket-qua/flags_holdout.csv` sau tag `lock-d27`:

Chạy đúng một lần sau tag `lock-d27`, ngưỡng không đổi (đã kiểm `git diff lock-d27 -- ket-qua/thresholds.yaml` rỗng). 3 cờ:

- `calib_step` cam01 frame 12–19, 0,75° (> 0,5°): xe đỗ 2,3 → 13,4 px, xe chạy 2,1 → 12,4 px, lệch như nhau → **calibration** (`SNS`), Rework cam01 từ f12.
- `implied_speed` track 3 và track 8, frame 14–15 (95 / 91 m/s): hai track đổi tọa độ cho nhau tại f15 → **nhầm ID** (`LBL`), đã xác nhận trên ảnh (lượt 13–14) → Rework.
- cam03 và cam05: 0 cờ, xe đỗ 2,3 / 2,2 px, xe chạy 2,6 / 2,1 px → Release.

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong `ket-qua/qc6.csv` và `ket-qua/decision.md`):

| Đơn vị | Quyết định | Điều kiện mở lại |
| --- | --- | --- |
| 01 · cam03 · frame 8–19 | Rework (`SNS`, calibration) | Calib lại extrinsic cam03; mở khi px trung vị xe đỗ f8–19 ≤ 3 px và `calib_step` hết cờ. Frame 0–7 Release |
| 03 · cam05 · xe chạy, frame 0–19 | Rework (`SNS`/`PRC`, đồng bộ) | Ước lượng và bù time offset cam05; mở khi gap xe chạy − xe đỗ ≤ 6 px mọi frame |
| 01 · track 3 · frame 10–19 | Rework (`LBL`, kích thước trôi +25 %) | Đã xác nhận; sửa `l` về 4,35 m |
| 03 · track 2 · frame 6–9 | Rework (`LBL`, yaw lật 180°) | Đã xác nhận; sửa yaw về −3,14 |
| 03 · track 4 ↔ 6 · frame 12–19 | Rework (`LBL`, nhầm ID, 84 m/s) | Đã xác nhận; hoán đổi lại ID |
| 04 · track 5 · frame 0–19 | Rework (`LBL`, l = 9,50 m) | Đã xác nhận: hộp dài hơn hẳn xe thật; sửa lại box |
| 04 · track 90 · frame 4–11 | Rework (`MDL`/`LBL`, box ma < 10 điểm) | Đã xác nhận; xóa track 90 |
| 10 camera × sequence còn lại của seq 01–04 | Release | Xe đỗ 1,6–3,1 px, xe chạy 1,7–3,1 px |
| 05 · cam01 · frame 12–19 | Rework (`SNS`, calibration 0,75°) | Calib lại cam01; mở khi xe đỗ f12–19 ≤ 3 px. Frame 0–11 Release |
| 05 · track 3 ↔ 8 · frame 15–19 | Rework (`LBL`, nhầm ID, 95 / 91 m/s) | Đã xác nhận; hoán đổi lại ID |
| 05 · cam03, cam05 | Release | 0 cờ |

Cả 11 cờ (8 cờ seq 01–04, 3 cờ holdout) đã được xác nhận `correct=yes` qua 14 lượt mở ảnh, nên các dòng trước đây Hold nay là Rework.

## 5. Tổng hợp đóng góp và phần nâng cao (nếu có)

- Chi tiết đóng góp cá nhân và Exit ticket nằm trong từng tệp `report/team/<MSSV>_<HoTen>.md`.
- Phân công: P1 chốt ngưỡng và lý do; P2 chạy `labkit`, `fusion_checks_l2.py`, sửa định dạng lý do ngưỡng, số liệu `check_report.md`, tag và push; P3 nhật ký và quỹ lượt CVAT; P4 `qc6.csv`, `decision.md`, `scripts/p4_qc_evidence.py` (px xe đỗ / xe chạy và hồi quy theo tốc độ); P5 `TEAM.md`, giữ giờ, slide, báo cáo nhóm và máy CVAT `seq05` (holdout).
- Dùng AI: nhóm dùng trợ lý AI trên số liệu và mã nguồn để soát định dạng ngưỡng, tổng hợp số trong `check_report.md` và soạn khung báo cáo. Nhóm kiểm lại bằng cách chạy lại `fusion_checks_l2.py` (cờ không đổi), đối chiếu từng con số với `track_health_0N.csv` và `qc_px_static_moving.csv`, và chạy `labkit --checkpoint`. Với 14 lượt mở ảnh, trợ lý AI dựng ảnh chiếu cuboid lên camera (cùng hình học với CVAT, kèm detection 2D và mũi tên hướng đầu xe) và đọc ảnh đó để viết nháp cột `finding` trong `audit_log.csv`; cột `reviewer` là người phụ trách máy của sequence đó.
- Không làm phần cộng điểm Xưởng tính năng CVAT.
