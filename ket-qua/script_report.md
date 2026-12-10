# Báo cáo sprint script · Day 24 · T3

Chạy sáu luật trên sáu snapshot hiện có của L1, L3, L4, đối chiếu từng cờ với starter và kiểm đường chạy chính thức của `script_eval.py` bằng ca tổng hợp. Code chạy với NumPy và đọc LiDAR từ Data-VF cục bộ.

## Luật kiểm

| Luật | Mã | Khi nào gắn cờ | Cần xác nhận |
| --- | --- | --- | --- |
| `R_DAY` | E2 | Khoảng cách từ đáy đến nền ước lượng lớn hơn 0,30 m. | Dùng điểm nền cạnh vật ở Side, nhất là nơi có dốc hoặc vỉa. |
| `R_SIZE` | E3 | Ít nhất một chiều ngoài khoảng tham chiếu của starter, có dung sai ±15%. | So với cụm điểm, lớp và Bảng 4.3. |
| `R_PTS` | E6 | Hộp có dưới 5 điểm LiDAR. | Quan sát vật ở camera. Vật thật có thể thưa điểm hoặc bị che. |
| `R_DUPLICATE` | E6 | Hai hộp cùng lớp và cùng frame có IoU BEV từ 0,65, phần giao dọc ít nhất 70% chiều cao hộp thấp hơn. | Luật đánh dấu cả hai ID để K1 xác định hộp dư. |
| `R_HEADING` | E1 | Trục dài của cụm LiDAR lệch quá 30° so với trục hộp Car, Truck hoặc Bus. Cần ít nhất 35 điểm, tỷ số phương sai trục dài/ngắn từ 4 và độ trải phù hợp với kích thước hộp. | Đối chiếu camera để xác định đầu, đuôi và yaw. Góc trục 180° trùng nhau trong phép đo này. |
| `R_CENTER` | E7 | Có ít nhất 50 điểm của xe. Sau khi bỏ 5% đuôi mỗi phía, độ trải đạt 75–115% cả chiều dài và chiều rộng hộp. Tâm biên điểm lệch quá 0,30 m theo một trục và vượt mặt hộp quá 0,15 m ở trục đó. | Dùng Top và camera kiểm phần thân bị khuất hoặc điểm nền lẫn vào. |

Hai luật hình học mới bỏ qua hộp đánh dấu `occluded` và cụm có hộp lân cận sát vùng đo. Cả sáu luật xử lý các hộp có tâm trong 50 m theo snapshot và xuất cờ để người kiểm xem lại.

## Chạy trên snapshot hiện có

| Snapshot | Frame | Hộp trong 50 m | R_DAY | R_SIZE | R_PTS | R_DUPLICATE | R_HEADING | R_CENTER | Cờ duy nhất |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `r0_L1.csv` | 6 | 148 | 34 | 1 | 8 | 0 | 6 | 2 | 51 |
| `r1_L1_T.csv` | 6 | 142 | 0 | 0 | 6 | 0 | 6 | 1 | 13 |
| `r0_L3.csv` | 6 | 250 | 93 | 3 | 1 | 0 | 2 | 5 | 104 |
| `r1_L3_T.csv` | 6 | 251 | 91 | 0 | 1 | 0 | 2 | 5 | 99 |
| `r0_L4.csv` | 6 | 230 | 91 | 2 | 6 | 0 | 1 | 0 | 100 |
| `r1_L4_T.csv` | 6 | 37 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Tổng cộng 18 frame khác nhau, 1.058 lượt hộp qua hai phiên bản và 367 cờ duy nhất theo snapshot, frame, ID và mã lỗi. Ba bản tác giả vòng 1 có 430 hộp và 112 cờ, trong đó 14 cờ thuộc luật mới. Cả ba luật gốc cho đúng tập cờ của starter ở cả sáu lần chạy. L4 có 37 hộp ở bản tác giả so với 230 hộp ở r0, nên số cờ giảm cần đọc cùng chênh lệch số hộp giữa hai bản.

Nguồn snapshot là L1 tại `36b515c`, L3 tại `1243e16` và L4 tại `e9bef7c`. L2 và bản K1 của các phần việc chưa có trên những nhánh đã kiểm tra. [L1](https://github.com/maawong-design/K5-L2-DAY24-999DoaHong-CuboidChain/commit/36b515c0322739c4f3dbfac54b1a3fb055eb4db4) · [L3](https://github.com/maawong-design/K5-L2-DAY24-999DoaHong-CuboidChain/commit/1243e16f4b44c919e8d081a7b473cd386f3d883b) · [L4](https://github.com/maawong-design/K5-L2-DAY24-999DoaHong-CuboidChain/commit/e9bef7c82e1ae5d4b79baeb4512afad0530d208e)

| Mã ở ba snapshot tác giả | Cờ duy nhất | Khớp audit | Recall | Precision tối thiểu |
| --- | ---: | --- | --- | --- |
| E1 | 8 | Chưa đo | `null` | `null` |
| E2 | 91 | Chưa đo | `null` | `null` |
| E6 | 7 | Chưa đo | `null` | `null` |
| E7 | 6 | Chưa đo | `null` | `null` |
| **Tổng** | **112** | **Chưa đo** | `null` | `null` |

E3, E4, E5 và E8 có 0 cờ ở ba bản tác giả. Precision theo từng luật cũng là `null` vì chưa có `audit_log_r1.csv` đã kiểm để xác định tử số khớp audit. Recall cần thêm mẫu số lỗi thật có đối chiếu được. Luật theo hộp hiện chưa quét vật thiếu hộp E5.

### Ca đối chiếu

- Ở `r0_L3.csv`, `R_DAY` gắn cờ `s01f45 #128` và `s01f47 #213`. Đo lại theo nền sát xe cho thấy đáy lệch lần lượt 0,35 m và 0,49 m. T3 đã chỉnh hai hộp trong `r1_L3_T.csv` và cờ của chúng đã hết. Đây là hai ca T3 đối chiếu khi gán nhãn. Chưa có nhãn xác nhận độc lập của K1/K2.
- `s01f44 #85` được `R_HEADING` gắn cờ vì trục chính lệch 35,0° trên 55 điểm. `s01f42 #32` được `R_CENTER` gắn cờ vì tâm biên điểm lệch 0,65 m dọc thân trên 600 điểm. Cả hai chờ T4 xem trong CVAT.
- `s01f46 #201` còn cờ `R_PTS` với 1 điểm. Đây là ca cần kiểm bằng camera trước khi quyết định xóa hộp. Chưa xác nhận được cờ nhầm trên snapshot thật.

## Kiểm thử có đáp án tổng hợp

Bộ test repo đạt **22 test và 12 subtest**. Ba luật mới đều có ca dương và ca đối chứng. Đường chạy `script_eval.py` trên cảnh tự tạo bắt đúng **3/3 lỗi audit** từ **4 cờ**, recall **100%**, precision tối thiểu **75%**.

| Luật | Ca tổng hợp | Khớp audit / cờ |
| --- | --- | ---: |
| `R_DUPLICATE` | Hai hộp trùng footprint và cao độ. Audit ghi hộp dư, luật cờ cả cặp. | 1/2 |
| `R_HEADING` | Trục hộp lệch 50°. Các góc 0°, 29°, 180° và 359° qua ca đối chứng. | 1/1 |
| `R_CENTER` | Tâm lệch 0,55 m. Ca 0,29 m và điểm chỉ còn một phía qua ca đối chứng. | 1/1 |

Hai luật hình học cũng qua đối chứng ít điểm, có hộp kề và có cờ che khuất. Dữ liệu tổng hợp chỉ dùng để kiểm hành vi của code.

## Chạy lại

```sh
python ket-qua/checks.py ket-qua/snapshots/r1_L3_T.csv --data-vf /path/to/Data-VF
python -m pytest -q
```

Khi T2 gom đủ audit và snapshot, chạy hai bản đầu vào cho từng phần việc theo lịch. Audit lượt 2 đối chiếu với `_T`, audit lượt 3 đối chiếu với `_K1`.

```sh
python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv \
  --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --round 1 \
  --data-vf /path/to/Data-VF --out script_eval_r1.json --flags-out flags_eval_r1.csv
```
