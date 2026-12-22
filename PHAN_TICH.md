# Phân tích – Bài 12: Hợp nhất nhật ký giao dịch vé FUTA

## 1. Input / Output

### `merge_logs(log_a, log_b)`

- Đầu vào: hai list đã tăng dần theo thời điểm; mỗi phần tử là tuple `(thời_điểm: str, mã_giao_dịch: str, loại: str, mã_vé: str)`.
- Đầu ra: tuple `(merged, duplicate_count)`, trong đó `merged` là list mới theo thời điểm, cùng thời điểm lấy A trước, mỗi mã giao dịch chỉ xuất hiện một lần; `duplicate_count` là số bản ghi bị bỏ.
- Trường hợp rỗng: hai list rỗng trả `([], 0)`; một list rỗng vẫn chép và kiểm tra trùng toàn bộ list còn lại.
- Trường hợp trùng: giữ lần gặp đầu tiên trong thứ tự trộn, bỏ các lần sau. Cùng thời điểm khác mã vẫn giữ cả hai, A đứng trước B.
- Hàm không sửa dữ liệu hai nguồn.

### `valid_tickets(log)`

- Đầu vào: list nhật ký đã hợp nhất, mỗi bản ghi có cấu trúc như trên.
- Đầu ra: `(active_tickets, warnings)`. Vé còn hiệu lực theo thứ tự bán; cảnh báo theo thứ tự giao dịch.
- Bán vé chưa có hiệu lực: thêm vé. Bán lại vé đang hiệu lực: không đổi danh sách, thêm cảnh báo `thời_điểm mã: vé mã_vé đã bán`.
- Hủy vé đang hiệu lực: bỏ vé khỏi danh sách. Hủy vé chưa bán: giữ nguyên, thêm cảnh báo `thời_điểm mã: hủy vé mã_vé chưa bán`.
- Loại giao dịch khác `bán`/`hủy`: giữ nguyên, thêm cảnh báo `thời_điểm mã: loại giao dịch lạ loại`.

### `report(log_a, log_b)`

Nhận hai nhật ký như `merge_logs`, trả list dòng văn bản: dòng tổng `Giao dịch: n | Bỏ trùng: d | Vé còn hiệu lực: k`, sau đó mỗi cảnh báo có tiền tố `Cảnh báo `. Hai đầu vào rỗng trả `['Giao dịch: 0 | Bỏ trùng: 0 | Vé còn hiệu lực: 0']`.

## 2. Giải thuật merge_logs

1. Khởi tạo list kết quả, set mã giao dịch đã gặp, số trùng bằng 0 và hai chỉ số `i`, `j` bằng 0.
2. Khi cả hai chỉ số còn hợp lệ, so thời điểm. Nếu bằng nhau chọn A trước; nếu không chọn bản ghi có thời điểm nhỏ hơn.
3. Nếu mã giao dịch đã nằm trong set, tăng số trùng; nếu chưa, thêm bản ghi vào kết quả và mã vào set.
4. Tăng chỉ số của nguồn vừa lấy.
5. Khi một nguồn hết, duyệt phần còn lại của cả A và B, vẫn kiểm tra set trước khi thêm.
6. Trả list kết quả và số bản ghi bị bỏ.

Không thể chỉ so bản ghi vừa lấy với bản ghi đứng ngay trước: hai bản sao có thể cách nhau bởi các giao dịch khác, thậm chí nằm ở hai nguồn và không liền kề trong kết quả. Set theo mã giao dịch ghi nhớ toàn bộ mã đã gặp nên phát hiện được bản trùng ở bất kỳ vị trí nào.

```mermaid
flowchart TD
    A[Khởi tạo i, j, result, seen, dropped] --> B{Cả A và B còn bản ghi?}
    B -- Có --> C{Thời điểm A <= thời điểm B?}
    C -- Có --> D[Lấy bản ghi A; tăng i]
    C -- Không --> E[Lấy bản ghi B; tăng j]
    D --> F{Mã đã có trong seen?}
    E --> F
    F -- Có --> G[Tăng dropped]
    F -- Không --> H[Thêm bản ghi và mã vào seen]
    G --> B
    H --> B
    B -- Không --> I[Duyệt phần còn lại của A và B, vẫn kiểm tra seen]
    I --> J[Trả result, dropped]
```

## 3. Chạy tay kịch bản mẫu

| Bước | i trước | j trước | Bản ghi lấy | Xử lý | i,j sau |
|---|---:|---:|---|---|---|
| 1 | 0 | 0 | A:G01 07:00:00 | Giữ | 1,0 |
| 2 | 1 | 0 | B:G01 07:00:00 | Bỏ trùng | 1,1 |
| 3 | 1 | 1 | A:G02 07:00:09 | Giữ | 2,1 |
| 4 | 2 | 1 | B:G03 07:00:09 | Giữ (A đã được ưu tiên ở cùng thời điểm) | 2,2 |
| 5 | 2 | 2 | A:G04 07:02:00 | Giữ | 3,2 |
| 6 | 3 | 2 | B:G04 07:02:00 | Bỏ trùng | 3,3 |
| 7 | 3 | 3 | A:G05 07:03:10 | Giữ | 4,3 |
| 8 | 4 | 3 | A:G06 07:05:30 | Giữ | 5,3 |
| 9 | 5 | 3 | A:G07 07:07:00 | Giữ | 6,3 |

Kết quả giữ G01,G02,G03,G04,G05,G06,G07; bỏ 2 bản ghi. Sau khi B hết, các bản ghi còn lại của A vẫn được đưa qua bước kiểm tra set.

## 4. Xử lý vé hiệu lực

Dùng cả list và set: set kiểm tra tồn tại trung bình O(1), list giữ thứ tự bán. Bán lại hoặc hủy không tồn tại chỉ thêm cảnh báo. Hủy vé hợp lệ cần xóa khỏi list nên tốn O(v) trong trường hợp xấu với v vé đang hiệu lực. Nếu cần tối ưu khi có rất nhiều thao tác hủy, có thể dùng dict ánh xạ mã vé tới trạng thái/vị trí hoặc cấu trúc có thứ tự phù hợp; với yêu cầu trả list theo thứ tự bán, cách list + set đơn giản và dễ kiểm tra.

## 5. Độ phức tạp

Với n bản ghi ở A và m bản ghi ở B:

- `merge_logs`: O(n+m) thời gian kỳ vọng (mỗi bản ghi lấy một lần, thao tác set trung bình O(1)); bộ nhớ phụ O(n+m) cho list kết quả và set mã đã gặp.
- Nối rồi `sorted`: O((n+m) log(n+m)) thời gian và thường cần O(n+m) bộ nhớ cho dữ liệu hợp nhất; còn phải tự loại trùng. Trộn tận dụng thứ tự có sẵn nên nhanh hơn.
- `valid_tickets`: thao tác set trung bình O(1), nhưng xóa khỏi list O(v); tổng thể xấu nhất O(t·v), với t là số giao dịch và v là số vé hiệu lực tối đa. Có thể cải thiện bằng cấu trúc dữ liệu hỗ trợ xóa và giữ thứ tự (ví dụ dict có thứ tự), kết hợp tập mã hiệu lực.

## 6. Bộ dữ liệu kiểm thử và kết quả chạy

| # | Dữ liệu | Kết quả mong đợi tính tay | Kết quả chạy thật |
|---|---|---|---|
| 1 | Cả hai log rỗng | `([],0)` | PASS |
| 2 | A có G1@07:00; B có G1@07:00 và G2@07:01 | G1,G2; bỏ 1 | PASS |
| 3 | A:G2@07:00, B:G3@07:00 | G2,G3; bỏ 0 (A trước) | PASS |
| 4 | A rỗng; B có B1,B2 | B1,B2; bỏ 0 | PASS |
| 5 | A có A1,A2; B rỗng | A1,A2; bỏ 0 | PASS |
| 6 | Hai log 48.000 bản ghi riêng biệt mỗi bên | 96.000 bản ghi; bỏ 0; đầu vào giữ nguyên | PASS |

Kết quả kiểm thử tự động: `pytest -q` – **5 passed**. Kịch bản chính in đúng thứ tự G01 đến G07, bỏ 2, tổng 7 giao dịch, 2 vé còn hiệu lực và đúng ba cảnh báo theo đề.
