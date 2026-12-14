# Báo cáo cá nhân — Trịnh Vinh Khánh - 2A202603220

## 1. Thông tin thành viên

- Họ tên: Trịnh Vinh Khánh
- MSSV: 2A202603220
- Email: 26ai.khanhtv2@vinuni.edu.vn
- Bí danh & vai trò trong nhóm: P1 — Trưởng guideline, máy CVAT seq01

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ:**
  Đọc phân bố từ `track_health_01..04.csv` (10-11 track/sequence) và chốt giữ nguyên 5 ngưỡng mặc định vì mỗi cái đều rơi đúng vào "khe hở" tự nhiên của phân bố:
  - `size_cv = 0.05` — nằm giữa p90 (0.011) và p95 (0.061) của sequence_01, tách nhóm track ổn định khỏi nhóm trôi kích thước.
  - `moving_px = 6.0` — trên mức residual cao nhất của 2 sequence sạch (seq01/02, max 4.6px), dưới đuôi bất thường của seq03/04 (6.6–8.5px).
  - `yaw_jump_deg = 120` — nằm giữa p95 (99°) và p99 (163.8°) của sequence_03, bắt được lật gần 180° thật nhưng bỏ qua khúc cua bình thường.
  - `v_max_car_ms = 50` — tốc độ ngụ ý thật cao nhất quan sát được chỉ 13.36 m/s, cách xa ngưỡng nên an toàn, không gây báo động giả.
  - `calib_min_frames = 3` — khoảng 15% độ dài mỗi sequence (20 frame), đủ lọc nhiễu 1-frame nhưng vẫn nhạy với lỗi kéo dài.
  - `calib_deg = 0.5` giữ nguyên vì là tiêu chí của lô, không được chỉnh.

- **Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao):**
  Đã xem cờ `calib_step` ở sequence_01, camera **cam03**, khoảng frame **8–19** (giá trị đo: 1.10°, gấp hơn 2 lần ngưỡng calib_deg=0.5). Mở CVAT quan sát trực tiếp ở frame trong khoảng này, so sánh điểm LiDAR, cuboid 3D và ảnh chiếu trên cam03 — **không phát hiện lệch rõ bằng mắt** giữa cuboid và vị trí xe thật trên ảnh. Kết luận: cờ này **SAI** (false positive). Có thể do ngưỡng 0.5° nhạy hơn mức mắt người phân biệt được ở khoảng cách/độ phân giải ảnh hiện tại, hoặc độ lệch 1.10° tuy vượt ngưỡng số nhưng vẫn nằm trong sai số hợp lý khi nhìn bằng mắt thường.

- **Một lần đổi ý khi thấy số liệu mới:**
  Ban đầu đọc output `flags_03.csv` thấy nhãn `yaw_flip` và tưởng đây là một luật riêng biệt (vì không khớp tên với 6 luật trong `rules_on`). Sau khi kiểm tra trực tiếp code (`fusion_checks_l2.py`, dòng 171), xác nhận `yaw_flip` thực chất là một *loại cờ con* do hàm `size_drift` phát ra, nên đã xếp lại đúng vào hàng `size_drift` trong bảng đúng/sai của `check_report.md` thay vì tạo hàng riêng.

- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ:**
  Lệch **calibration** không phụ thuộc vận tốc — xe đỗ và xe chạy lệch cùng một khoảng trên ảnh. Lệch **đồng bộ** thời gian thì tăng theo vận tốc — xe đỗ vẫn khớp (vì không di chuyển trong khoảng lệch 0,1–0,2s), còn xe chạy càng nhanh thì cuboid càng tụt lại sau thân xe trên ảnh. Vì vậy luôn so sánh nhóm xe đỗ (track speed_ms ≈ 0, gồm track 1–6 ở sequence_01) với nhóm xe chạy (track 7–10) trước khi kết luận nguyên nhân.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`:
  - `thresholds.yaml` — toàn bộ 5 ngưỡng chỉnh (và xác nhận giữ `calib_deg: 0.5`).
  - `check_report.md` — phần "Ngưỡng và lý do chọn" và bảng đúng/sai của bộ kiểm tra (cột "Cờ báo", phần "Sequence sạch").
  
## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Vì xe đỗ khớp mà chỉ xe chạy lệch, lỗi không đồng đều theo vận tốc → nhiều khả năng là **lệch đồng bộ thời gian giữa ảnh và nhãn** (mã nguyên nhân **SNS** — sensor/sync), không phải calibration (nếu là calib thì xe đỗ cũng phải lệch như nhau).

2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Sequence 05 là **hold-out**, dùng để kiểm tra xem bộ ngưỡng có tổng quát hóa tốt hay không. Nếu chỉnh ngưỡng sau khi đã thấy kết quả trên holdout, ngưỡng sẽ bị "nhìn trộm đáp án" (data leakage), làm sai lệch đánh giá thật của bộ kiểm tra — khóa ngưỡng trước (tag `lock-d27`) đảm bảo phép thử công bằng và đáng tin.

3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Hai nguyên nhân có thể: **(1) ID switch** — track bị gán nhầm giữa hai object ở xa nhau, khiến quãng đường/frame tính ra tốc độ ảo rất cao; **(2) ghost box/lỗi fusion** — cuboid nhảy vị trí đột ngột do lỗi khớp điểm LiDAR, không phải xe thật di chuyển. Để phân biệt, mở đúng frame trước và sau khi tốc độ nhảy vọt: nếu thấy cuboid "nhảy" sang một xe khác hẳn ở xa (hình dạng/vị trí không liên tục hợp lý) → ID switch; nếu cùng một vị trí nhưng cuboid tự dưng lệch khỏi mọi điểm LiDAR hợp lý → lỗi fusion/ghost.