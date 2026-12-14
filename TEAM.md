# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): XeBayTestNa
- Lớp / Level: K5 - L2
- Nhánh thực hiện: A / B / C
- Repo nhóm: `K5-L2-Day27-XeBayTestNa-Fusion-Audit-Student`

## Thành viên

Điền đầy đủ thành viên (4–5 người). Dùng cột `Bí danh` (`P1` … `P5`) khi ghi cột `reviewer` trong `ket-qua/audit_log.csv`.

| STT | Họ tên | MSSV | Email | Bí danh | Vai trò |
| --: | ------ | ---- | ----- | ------- | ------- |
|   1 | Trịnh Vinh Khánh | 2A202603220 | - | P1 | Trưởng guideline (chốt ngưỡng `thresholds.yaml`, ghi lý do từ phân bố; máy CVAT: `seq01`) |
|   2 | Hoàng Hải Đăng | 2A202603189 | - | P2 | Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, giữ tên tệp, tag, push; máy CVAT: `seq02`) |
|   3 | Trần Ngọc Quân | 2A202603250 | - | P3 | Trưởng nhật ký (`audit_log.csv`, giữ quỹ 30 lượt, precision; máy CVAT: `seq03`) |
|   4 | Nguyễn Khánh Trình | 2A202603026 | - | P4 | Trưởng QC (`qc6.csv`, `decision.md`, kiểm mỗi nhận định có một con số; máy CVAT: `seq04`) |
|   5 | Nguyễn Thiên Phúc | 2A202603339 | - | P5 | Điều phối (giữ giờ, 5 slide, báo cáo nhóm; máy CVAT: `seq05` holdout) |

Chia sequence 01–04 cho các máy: một sequence chỉ nằm trên một máy CVAT; ai mở ảnh của sequence nào thì sang máy đó. Trưởng nhật ký là người duy nhất ghi `audit_log.csv` để quỹ 30 lượt không bị đếm trùng.

## Ghi nhận T1

- Xe đỗ track: 1, 2, 3, 4, 5, 6
- Xe chạy track: 7, 8, 9, 10
- Nhân chứng đang bất đồng (nếu có): không thấy bất đồng rõ

## Cá nhân

Mỗi thành viên tạo một báo cáo riêng trong `report/team/` theo dạng:

```text
report/team/MSSV_HoTen.md
```

Ví dụ: `report/team/2A20260001_NguyenVanAn.md`.
