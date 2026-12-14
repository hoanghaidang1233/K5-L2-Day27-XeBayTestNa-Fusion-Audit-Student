# Báo cáo cá nhân — HoangHaiDang-2A202603189

## 1. Thông tin thành viên

- Họ tên: Hoàng Hải Đăng
- MSSV: 2A202603189
- Email: -
- Bí danh & vai trò trong nhóm: P2 · Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, giữ tên tệp, tag, push; máy CVAT `seq02`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Fork repo nhóm, giải nén gói `day27_practice.zip` vào `data/`, nâng `cvat-sdk` lên ≥ 2.84 và tạo task CVAT `D27-XEBAYTESTNA-seq02` (task 84, 10 track).
- Chạy `python -m labkit --health` cho seq 01–04, sinh `ket-qua/track_health_01..04.csv`.
- Ngưỡng đã đề xuất và con số làm căn cứ: `moving_speed_ms: 1.0` — trên 41 track, xe đỗ có tốc độ nhãn 0,36–0,75 m/s, xe chạy 6,77–13,36 m/s, nên 1,0 nằm trong khoảng trống giữa hai cụm. Sửa định dạng `# lý do:` cho cả 6 ngưỡng để qua `labkit --checkpoint thresholds` và bổ sung số trên cả 4 sequence (ví dụ `size_cv`: 40/41 track ≤ 0,021, một track 0,111).
- Một cờ đã xem trên ảnh chiếu (seq / frame / track / camera, đúng hay sai, vì sao): seq03, frame 11 → 12, track 4 và 6, cam03 (`implied_speed` 84 m/s). Ở f11 ID 4 nằm trên xe xanh lá bên trái, ID 6 trên xe ở xa bên phải; sang f12 ID 6 nằm trên xe xanh lá và ID 4 nhảy sang xe ở xa. Cả hai xe không di chuyển, chỉ ID đổi chỗ → cờ **đúng**, lỗi nhầm ID (`LBL`). Ảnh dựng bằng `local/dung_anh_luot.py` (chiếu cuboid như CVAT, có trợ lý AI hỗ trợ đọc ảnh).
- Một lần đổi ý khi thấy số liệu mới: seq02 không có cờ nào, ban đầu tôi nghi ngưỡng quá lỏng. Xem `track_health_02.csv` thì `size_cv` max 0,0, yaw jump max 0°, gap xe chạy − xe đỗ ≤ 1,5 px theo mọi camera, xa các ngưỡng (0,05; 120°; 6 px), nên kết luận seq02 sạch theo số đo, giữ nguyên ngưỡng.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so px trung vị xe đỗ với xe chạy trên cùng camera. 01-cam03 từ frame 8: xe đỗ 18,7 px, xe chạy 20,5 px (lệch như nhau) → calibration. 03-cam05: xe đỗ 2,1 px, xe chạy 9,6 px, dốc 2,92 px/(m/s) → đồng bộ.

## 3. Bằng chứng

- `ket-qua/track_health_01..04.csv` (commit "T2 track health + thresholds khuon").
- `ket-qua/thresholds.yaml` — sửa định dạng lý do (commit "fix: dinh dang # ly do cho thresholds").
- `ket-qua/check_report.md` — phần số liệu: số cờ theo luật, phân tích seq02 sạch, bảng xe đỗ / xe chạy.
- `ket-qua/flags_0N.csv` — cột `checked` / `correct` cho 11 cờ (11/11 đúng, 14 lượt / 30) ghi bằng `scripts/ghi_ket_qua_cvat.py` từ `audit_log.csv`; tag `lock-d27` (commit `3963599`, 11:07) khóa ngưỡng trước khi chạy holdout; `ket-qua/flags_holdout.csv` (seq05 chạy đúng một lần sau tag, 3 cờ) và `ket-qua/qc_px_seq05.csv`; `scripts/ghi_ket_qua_cvat.py` ghi kết quả CVAT vào `audit_log.csv`, `checked`/`correct`, precision và dựng lại slide bằng một lệnh.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lệch đồng bộ thời gian giữa camera và LiDAR/nhãn. Xe đỗ không di chuyển nên dù lệch thời gian vẫn khớp; xe chạy đã đi thêm một đoạn trong khoảng lệch nên hộp trượt khỏi thân xe, và lệch tăng theo tốc độ. Calibration sai thì xe đỗ cũng phải lệch. Mã `SNS` (cảm biến/timestamp), chấp nhận cả `PRC` nếu lỗi do bước xử lý ghép thời gian.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Nếu chỉnh ngưỡng sau khi đã thấy kết quả seq05 thì ngưỡng bị "học" theo chính dữ liệu kiểm tra, kết quả sẽ đẹp giả và không cho biết bộ kiểm tra hoạt động thế nào trên lô mới. Tag `lock-d27` chứng minh ngưỡng được chọn chỉ từ seq 01–04, nên kết quả seq05 là ước lượng trung thực của độ bắt lỗi và cờ sai.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: (a) Nhầm ID: hai xe đổi ID cho nhau giữa hai frame nên vị trí "nhảy" xa; (b) hộp đặt sai vị trí ở một frame (box lỗi), xe thật không di chuyển. Mở ảnh ở frame ngay sau bước nhảy, trên camera nhìn thấy xe: nếu ID đó giờ nằm trên một xe khác và xe cũ mang ID kia → nhầm ID; nếu hộp nằm chỗ không có xe hoặc lệch khỏi thân xe → box lỗi. Ví dụ seq03 track 4 và 6, frame 12, cam03.
