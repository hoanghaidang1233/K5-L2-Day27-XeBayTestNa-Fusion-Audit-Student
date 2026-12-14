# Báo cáo cá nhân — NguyenThienPhuc-2A202603339

## 1. Thông tin thành viên

- Họ tên: Nguyễn Thiên Phúc
- MSSV: 2A202603339
- Email: -
- Bí danh & vai trò trong nhóm: P5 · Điều phối (giữ giờ theo các mốc 15/40/80/95/135, quản lý `TEAM.md`, gom slide `present.pdf`, báo cáo nhóm `group_report.md`, kiểm repo public & chống lọt dữ liệu; máy CVAT `seq05` holdout)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Hoàn thiện [TEAM.md](../../TEAM.md) với đủ thông tin nhóm `XeBayTestNa`, nhánh thực hiện `A`, bảng 5 thành viên kèm MSSV/bí danh/vai trò và ghi nhận T1 (xe đỗ track 1–6, xe chạy track 7–10, frame 0 `sequence_01` chưa thấy bất đồng rõ).
- Canh giờ và điều phối chuyển giao giữa các chặng T1–T5, rà soát cấu trúc repo bằng `python -m labkit --checkpoint` (xác minh không commit `data/`, `.zip`, ảnh chụp CVAT hay mật khẩu; kiểm tra repo fork để chế độ `public`).
- Phối hợp hoàn thiện báo cáo nhóm [group_report.md](group_report.md) và rà soát 5 slide trong `ket-qua/present.pdf` đảm bảo mỗi kết luận gắn với một con số và không dán ảnh dữ liệu.
- Ngưỡng đã đề xuất và con số làm căn cứ: thống nhất giữ `calib_min_frames: 3` và `no_support_frames: 3` cùng các ngưỡng mặc định đã kiểm trên 41 track của seq 01–04 — các lỗi thật thuộc hai nhóm luật này kéo dài liên tục 8–12 frame (calibration `01-cam03` f8–19 kéo dài 12 frame, đồng bộ `03-cam05` f0–9 kéo dài 10 frame, `no_support` `04` track 90 kéo dài 8 frame) nên ngưỡng 3 lọc được nhiễu 1–2 frame mà vẫn bắt trọn lỗi kéo dài; đồng thời giữ nguyên `calib_deg: 0.5` theo tiêu chí lô.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): `sequence_05`, `cam01`, frame 12, `track_id=1` (`calib_step` 0,75°, lượt 12 trong `ket-qua/audit_log.csv`): đối chiếu f11 với f12 thấy ở f11 hộp các xe đỗ `t3, t5` ôm khít thân xe, sang f12 các hộp này cùng dời sang trái khỏi thân xe một khoảng như nhau; kết hợp `ket-qua/qc_px_seq05.csv` (xe chạy cũng lệch tương đương 2,1 → 12,4 px) → cờ **đúng**, lỗi calibration (`SNS`). Ngoài ra, lượt 13–14 (frame 15, `cam05`, `track_id=3` và `8`): đối chiếu với f14 thấy ID 3 và 8 đổi xe cho nhau → hai cờ `implied_speed` (95 / 91 m/s) cũng **đúng** (nhầm ID, `LBL`).
- Một lần đổi ý khi thấy số liệu mới: khi thấy `sequence_05` chỉ báo 3 cờ trong `flags_holdout.csv` (trong đó `cam01` báo `calib_step` 0,75° từ f12 còn `cam03`/`cam05` không báo cờ), ban đầu tôi nghĩ cần Hold toàn bộ `sequence_05` để kiểm lại cả 3 camera. Sau khi đối chiếu `ket-qua/qc_px_seq05.csv` thấy `cam01` chỉ nhảy từ f12 (xe đỗ 2,3 → 13,4 px, xe chạy 2,1 → 12,4 px) còn `cam03` (2,3 / 2,6 px) và `cam05` (2,2 / 2,1 px) khớp ổn định cả 20 frame, tôi đồng ý thu hẹp quyết định về đúng đơn vị nhỏ nhất: Rework `cam01` từ f12–19, Hold → Rework riêng cặp track 3 ↔ 8 (f15–19), còn `cam03`, `cam05` và `cam01` f0–11 Release.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so sánh độ lệch hình chiếu trung vị (px) giữa nhóm xe đỗ và nhóm xe chạy trên cùng một camera, kết hợp độ dốc theo tốc độ. Nếu xe đỗ và xe chạy lệch gần như nhau và xuất hiện bước nhảy tại một frame (như `01-cam03` f8–19: xe đỗ 18,7 px, xe chạy 20,5 px; hay `05-cam01` f12–19: xe đỗ 13,4 px, xe chạy 12,4 px) thì là lỗi **calibration** (`SNS`). Nếu xe đỗ vẫn khớp nhỏ còn xe chạy lệch mạnh và tăng theo tốc độ (như `03-cam05`: xe đỗ 2,1 px, xe chạy 9,6 px, độ dốc 2,92 px/(m/s)) thì là lỗi **đồng bộ thời gian** (`SNS`/`PRC`).

## 3. Bằng chứng

- `TEAM.md` — thông tin nhóm, bảng 5 thành viên kèm MSSV/vai trò, ghi nhận T1.
- `report/team/group_report.md` — tổng hợp ngưỡng khóa `lock-d27`, kết quả kiểm định seq 01–04, holdout `sequence_05` và bảng quyết định bàn giao theo đơn vị nhỏ nhất.
- `ket-qua/present.pdf` và `scripts/make_present.py` — 5 slide trình bày (không dán ảnh dữ liệu), đối chiếu số liệu với `ket-qua/thresholds.yaml`, `ket-qua/check_report.md`, `ket-qua/flags_holdout.csv`, `ket-qua/qc6.csv` và `ket-qua/decision.md`.
- `ket-qua/audit_log.csv` — lượt 12–14 (reviewer `P5`, máy CVAT `sequence_05` holdout): xác nhận `calib_step` `cam01` f12 và 2 cờ `implied_speed` track 3 & 8 `cam05` f15.
- Tự kiểm cấu trúc hồ sơ bằng `python -m labkit --checkpoint` và rà soát `git status --short` tránh lọt tệp dữ liệu.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Khả năng cao nhất là **lệch đồng bộ thời gian (time sync)** giữa camera và LiDAR/cuboid. Vì xe đỗ đứng yên nên dù thời điểm chụp ảnh và quét LiDAR lệch nhau, vị trí xe không đổi và hộp chiếu lên ảnh vẫn khớp; còn xe đang chạy đã di chuyển một quãng đường tỷ lệ thuận với vận tốc trong khoảng trễ đó nên cuboid trượt khỏi thân xe (lệch 10 px). Nếu sai calibration thì mọi vật thể kể cả xe đỗ cũng phải lệch cùng một khoảng. Mã nguyên nhân gốc: **`SNS`** (lệch timestamp ở tầng cảm biến), chấp nhận cả **`PRC`** (lỗi ở bước ghép/đồng bộ khung dữ liệu trong quy trình xử lý).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: `sequence_05` đóng vai trò tập kiểm tra độc lập (holdout) để đo khả năng tổng quát hóa của bộ ngưỡng trên lô dữ liệu chưa từng nhìn thấy. Nếu chạy `sequence_05` trước rồi mới chỉnh ngưỡng thì ngưỡng bị rò rỉ thông tin và khớp ép theo chính tập kiểm tra, làm chỉ số bắt lỗi và tỷ lệ cờ sai mất tính khách quan. Khóa ngưỡng bằng tag `lock-d27` trước khi mở `sequence_05` đảm bảo kết quả `flags_holdout.csv` phản ánh trung thực hiệu quả bộ kiểm tra khi áp dụng cho lô mới.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là: (1) **Nhầm ID (ID swap)** — hai xe gần nhau bị hoán đổi `track_id` giữa hai frame liên tiếp nên cùng một ID bị dịch chuyển đột ngột một quãng xa trong 0,1 s; (2) **Cuboid bị đặt sai vị trí đột biến ở một frame (nhảy box / lỗi gán nhãn hoặc tracking)** trong khi chiếc xe thật không hề chạy 80 m/s. Cách dùng **1 lượt mở ảnh** để phân biệt: mở ảnh camera nhìn rõ cả khu vực ở **frame ngay tại/sau bước nhảy** (kết hợp đối chiếu vị trí `track_id` cũ ở frame trước từ dữ liệu): nếu hộp mang `track_id` đó đang ôm khít một chiếc xe khác (còn xe cũ đang mang ID của xe kia) thì là **nhầm ID** (như `seq03` track 4 và 6 ở frame 12 trên `cam03`); ngược lại nếu hộp nằm lệch hẳn ra khoảng trống hoặc không khớp thân xe nào trong ảnh thì là **box đặt sai vị trí**.
