# Bàn giao L3 · Vòng 1 · T3

Task Day 24 ở [CVAT local](http://localhost:8094/tasks/1/jobs/1). Rà cả sáu frame theo guideline v0 do T3 chỉ định. Phương pháp gồm đo hình học LiDAR, chạy đối chiếu camera bằng mô hình trên máy, kiểm lại các ca đủ bằng chứng rồi cập nhật CVAT. Camera và BIN ở máy local.

| Frame | r0 | Vòng 1 sau T3 | Thao tác |
| --- | ---: | ---: | --- |
| s01f42 | 42 | 42 | Giữ snapshot sau lượt rà tự động |
| s01f43 | 35 | 35 | Giữ snapshot sau lượt rà tự động |
| s01f44 | 43 | 44 | E3 #101, E5 thêm #251 |
| s01f45 | 44 | 44 | E2 #128, E3 #158 |
| s01f46 | 43 | 43 | E3 #192 |
| s01f47 | 43 | 43 | E2 #213 |

## Căn cứ chỉnh sửa

- s01f44 #101 · E3 · R-999-06. Chiều dài 1.14 → 0,90 m, giữ 46/46 điểm trong thân. Hai góc camera có phát hiện person.
- s01f45 #128 · E2 · R-999-04. Đáy -1.42 → -1.77 m. Mặt nền khớp 46 ô LiDAR, RMS 0.04 m. IoU camera cùng lớp 0.71 → 0.80.
- s01f45 #158 · E3 · R-999-06. Chiều dài 1.10 → 0,90 m, giữ 26/26 điểm trong thân. Một góc camera có phát hiện person.
- s01f46 #192 · E3 · R-999-06. Chiều dài 1.35 → 0,90 m, giữ 33/33 điểm trong thân. Camera thiếu xác nhận lớp, giữ lớp hiện tại để K1 đối chiếu.
- s01f47 #213 · E2 · R-999-04. Đáy -1.28 → -1.77 m. Mặt nền khớp 64 ô LiDAR, RMS 0.03 m. IoU camera cùng lớp 0.73 → 0.84.
- s01f44 #251 · E5 · R-999-02. Thêm Cyclist ở 9.3 m. 473 điểm trên vật. Phát hiện xe đạp và người ở hai camera. Pose cam08 cho thấy hông ngay trên xe, gối gập và hai cổ chân cao hơn mặt đường.

## Trạng thái bàn giao

- 245 hộp giữ nguyên, 5 hộp sửa, 1 hộp thêm, 0 hộp xóa. Đã xuất từ CVAT và đối chiếu bằng ID theo từng frame.
- Starter còn 92 cờ (91 E2, 1 E6). Đây là cờ cần đọc trong ngữ cảnh, nhất là khi nền cục bộ gần vỉa hoặc điểm thưa. Ba cờ E3 ban đầu đã hết.
- Ưu tiên kiểm các ca đáy còn chờ trong danh sách bên dưới. Với #192, chiều dài đã chỉnh theo LiDAR, lớp cần xác nhận bằng mắt. Với #201, chỉ có 1 điểm trong hộp và bằng chứng camera yếu, nên giữ để kiểm tiếp.
- Rà tự động không xác nhận được hướng đầu–đuôi và thuộc tính che khuất của mọi hộp. K1 cần xem 4 view và camera trong CVAT, ưu tiên E1, E5 và E8 ở những vật bị che hoặc mép ảnh.
- Các lượt có bàn giao T1/T2 để chờ.

## Ca cần đối chiếu thêm

| Frame | Hộp | Điểm LiDAR trong hộp | Căn cứ cần kiểm |
| --- | ---: | ---: | --- |
| s01f42 | 14 | 99 | E2: chờ đối chiếu nền/đỉnh |
| s01f42 | 19 | 318 | E2: chờ đối chiếu nền/đỉnh |
| s01f42 | 28 | 163 | E2: chờ đối chiếu nền/đỉnh |
| s01f42 | 35 | 107 | E2: chờ đối chiếu nền/đỉnh |
| s01f42 | 39 | 118 | E2: chờ đối chiếu nền/đỉnh |
| s01f42 | 41 | 152 | E2: chờ đối chiếu nền/đỉnh |
| s01f42 | 42 | 15 | E4: lớp 2D và 3D lệch, cần đối chiếu |
| s01f43 | 58 | 84 | E2: chờ đối chiếu nền/đỉnh |
| s01f43 | 59 | 100 | E2: chờ đối chiếu nền/đỉnh |
| s01f43 | 73 | 111 | E2: chờ đối chiếu nền/đỉnh |
| s01f43 | 77 | 67 | E2: chờ đối chiếu nền/đỉnh |
| s01f44 | 114 | 359 | E2: chờ đối chiếu nền/đỉnh |
| s01f44 | 116 | 92 | E2: chờ đối chiếu nền/đỉnh |
| s01f44 | 117 | 61 | E2: chờ đối chiếu nền/đỉnh |
| s01f45 | 143 | 131 | E2: chờ đối chiếu nền/đỉnh |
| s01f45 | 144 | 72 | E2: chờ đối chiếu nền/đỉnh |
| s01f45 | 150 | 773 | E2: chờ đối chiếu nền/đỉnh |
| s01f45 | 155 | 315 | E2: chờ đối chiếu nền/đỉnh |
| s01f45 | 156 | 5 | E6: thưa điểm; cần xác nhận vật |
| s01f45 | 160 | 56 | E2: chờ đối chiếu nền/đỉnh |
| s01f45 | 162 | 368 | E2: chờ đối chiếu nền/đỉnh |
| s01f46 | 191 | 121 | E2: chờ đối chiếu nền/đỉnh |
| s01f46 | 198 | 84 | E2: chờ đối chiếu nền/đỉnh |
| s01f46 | 201 | 1 | E6: thưa điểm; cần xác nhận vật |
| s01f46 | 204 | 107 | E2: chờ đối chiếu nền/đỉnh |
| s01f46 | 207 | 316 | E2: chờ đối chiếu nền/đỉnh |
| s01f47 | 229 | 82 | E2: chờ đối chiếu nền/đỉnh |
| s01f47 | 233 | 354 | E2: chờ đối chiếu nền/đỉnh |
| s01f47 | 238 | 91 | E2: chờ đối chiếu nền/đỉnh |
| s01f47 | 242 | 28 | E2: chờ đối chiếu nền/đỉnh |
| s01f47 | 246 | 230 | E2: chờ đối chiếu nền/đỉnh |
| s01f47 | 248 | 580 | E2: chờ đối chiếu nền/đỉnh |
