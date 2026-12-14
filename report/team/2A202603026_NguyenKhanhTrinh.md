# Báo cáo cá nhân — NguyenKhanhTrinh-2A202603026

## 1. Thông tin thành viên

- Họ tên: Nguyễn Khánh Trình
- MSSV: 2A202603026
- Email: 26ai.trinhnk@vinuni.edu.vn
- Bí danh & vai trò trong nhóm: P4 · Trưởng QC (`qc6.csv`, `decision.md`, kiểm mỗi nhận định có một con số; máy CVAT: `seq04`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ:** Ngưỡng do P1 chốt. Phần của tôi là kiểm `moving_speed_ms: 1.0`, ngưỡng quyết định xe nào tính là "xe chạy" khi tách calibration và đồng bộ. Trên 4 sequence, xe đỗ có tốc độ nhãn 0,4–0,8 m/s (dao động nhãn), còn xe chạy 6,8–13,4 m/s. Ngưỡng 1,0 nằm trong khoảng trống giữa hai nhóm nên không track nào bị xếp nhầm. Tôi viết `scripts/p4_qc_evidence.py` để tính px trung vị xe đỗ / xe chạy cho từng camera × sequence, dùng cùng residual với `fusion_checks_l2.py`.
- **Một cờ đã xem trên CVAT:** seq 04, track 90, frame 6–7, `cam01`, `no_support` (< 10 điểm LiDAR, box đứng yên tại (22,0; −9,0)), lượt 11 trong `audit_log.csv`. Trên ảnh hộp t90 nằm trên mặt đường trống giữa hai xe, không có xe và không có detection 2D nào → cờ **đúng**, box ma (`MDL`), Rework: xóa track 90. Lượt 10 cùng máy (track 5, `l` = 9,50 m) cũng đúng: hộp dài hơn hẳn xe thật.
- **Một lần đổi ý khi thấy số liệu mới:** Ban đầu tôi định Rework 03-cam05 chỉ frame 0–9, vì cờ `moving_only` chỉ báo đoạn đó (gap 9,7 px). Khi tách theo track, xe đỗ cam05 khớp suốt 20 frame (2,1 px), còn độ lệch xe chạy tăng theo tốc độ (dốc 2,92 px/(m/s), chặn −0,6 px). Gap tụt sau f9 chỉ vì track 10 (79,8 px) và track 8 (33,0 px) rời khung sau f4 / f15, không phải vì lỗi tự hết. Tôi đổi đơn vị Rework thành cả seq 03 (f0–19) cho xe chạy, giữ nguyên xe đỗ.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ:** Xe đỗ. Calibration làm xe đỗ lệch như xe chạy (01-cam03: xe đỗ 1,4 → 18,7 px từ f8, xe chạy 20,5 px; hệ số chặn 19,1 px, dốc ≈ 0). Lệch đồng bộ để xe đỗ khớp, chỉ xe chạy lệch và lệch tăng theo tốc độ (03-cam05: xe đỗ 2,1 px, xe chạy 9,6 px; dốc 2,92 px/(m/s), chặn ≈ 0).

## 3. Bằng chứng

- `ket-qua/qc6.csv`: 15 dòng camera × sequence (gồm holdout 05). 12 Release, 3 Rework: 01-cam03 từ f8 (calib, `SNS`), 03-cam05 xe chạy (đồng bộ, `SNS`), 05-cam01 từ f12 (calib, `SNS`; xe đỗ 2,3 → 13,4 px ≈ 0,75°).
- `ket-qua/decision.md`: quyết định ở đơn vị nhỏ nhất (camera từ frame k, track, đoạn frame), mỗi dòng một con số và điều kiện mở lại. 6 đơn vị track nhãn trước đây Hold (01-t3, 03-t2, 03-t4↔t6, 04-t5, 04-t90, 05-t3↔t8 nhầm ID tại f15, 95 / 91 m/s) đều được xác nhận đúng qua 14 lượt mở ảnh → chuyển Rework.
- `ket-qua/qc_px_static_moving.csv` và `scripts/p4_qc_evidence.py`: bảng px xe đỗ / xe chạy, độ dốc theo tốc độ cho từng camera × sequence.
- `ket-qua/slides_P4_3_5.md`: nội dung slide 3 (calibration hay đồng bộ) và slide 5 (quyết định và điều kiện) cho `present.pdf`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lệch đồng bộ thời gian giữa camera và LiDAR. Nếu là calibration thì xe đỗ cũng phải lệch như xe chạy. Ở đây xe đỗ khớp, chỉ vật thể đang di chuyển bị lệch, và lệch tỷ lệ với tốc độ × độ trễ timestamp. Mã `SNS` (chấp nhận cả `PRC` nếu lỗi do bước xử lý ghép timestamp). Ví dụ của nhóm: 03-cam05, xe đỗ 2,1 px, xe chạy 9,6 px, dốc 2,92 px/(m/s).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Sequence 05 là dữ liệu kiểm tra độc lập. Nếu chỉnh ngưỡng sau khi thấy kết quả seq05 thì ngưỡng bị "học" theo chính dữ liệu đó, và precision/recall trên seq05 không còn ước lượng trung thực cho dữ liệu mới. Tag `lock-d27` là bằng chứng có dấu thời gian rằng ngưỡng không đổi. Với ngưỡng đã khóa, seq05 vẫn bắt được bước nhảy calibration ở cam01 từ f12 (2,3 → 13,4 px), nên ngưỡng tổng quát được.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: (a) Nhầm ID: hai track đổi ID cho nhau nên tâm "nhảy" sang vị trí xe khác (`LBL`). (b) Box của chính xe đó bị đặt sai vị trí ở một frame (gán nhãn sai hoặc tiền gán nhãn sai; `LBL`/`MDL`). Một lượt mở ảnh: xem frame k và k+1 trên CVAT. Nếu ở k+1 box mang ID này nằm đúng trên một xe khác, và xe cũ giờ mang ID kia, thì là nhầm ID. Nếu box nằm chỗ trống không có điểm LiDAR thì là box sai vị trí. Ví dụ của nhóm: 03-t4 và t6 đều là xe đỗ (0,6 / 0,5 m/s) nhưng tại f12 đổi chỗ x 23,1 ↔ 31,5 m, tốc độ ngầm 84 m/s → nhầm ID.
