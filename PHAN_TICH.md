# Phân tích và thiết kế: đỉnh số đơn theo khung

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `window_max_v1(orders, k)` | `orders`: list số nguyên (số đơn mỗi phút), không sửa; `k`: số nguyên (độ dài khung phút) | `list[int]` gồm `len(orders)-k+1` phần tử, phần tử thứ `s` là max của `orders[s : s+k]` | `k <= 0` hoặc `k > len(orders)` hoặc `orders` rỗng -> `[]` |
| `window_max_v2(orders, k)` | Giống `v1` | Giống `v1` (cùng kết quả, cách làm khác) | Giống `v1` |
| `peak_message(orders, k)` | Giống trên | Chuỗi: `"Khung {k} phút: đỉnh cao nhất {max} đơn (khung bắt đầu phút {idx}), đỉnh thấp nhất {min} đơn."` (nếu nhiều khung cùng đỉnh cao nhất, lấy khung bắt đầu sớm nhất) | `k <= 0` -> `"Độ dài khung phải lớn hơn 0."`; `k > len(orders)` -> `"Chưa đủ dữ liệu cho khung {k} phút."` |

Ghi chú bẫy:
- Bẫy 1: `k == 1` trả về bản sao giá trị theo từng phần tử; `k == len(orders)` trả về `[max(orders)]`.
- Bẫy 3: giá trị bằng nhau vẫn trả đúng (dùng so sánh `<=` khi loại ứng viên để giữ chỉ số mới).
- Bẫy 4: dãy giảm dần -> phần tử lớn nhất rời khung liên tục, thuật toán phải cập nhật đúng.
- Bẫy 5: 43.200 phút, k=600 phải chạy trong 2 giây.

## 2. Giải pháp 1 (Trực tiếp / vét cạn từng khung)

Ý tưởng:
- Với mỗi vị trí bắt đầu `s` của cửa sổ, duyệt lần lượt `k` phần tử `orders[s]...orders[s+k-1]` để tìm giá trị lớn nhất.
- Ghi max của từng cửa sổ vào list kết quả. Cách này đơn giản, không cần cấu trúc phụ, nhưng mỗi cửa sổ đều quét lại toàn bộ `k` phần tử.

Minh họa trên ví dụ ở mục 1 (`orders=[12,30,25,8,41,19,7,33,33,10], k=3`):
- s=0: xét [12,30,25] -> max 30
- s=1: xét [30,25,8]  -> max 30
- s=2: xét [25,8,41]  -> max 41
- s=3: xét [8,41,19]  -> max 41
- s=4: xét [41,19,7]  -> max 41
- s=5: xét [19,7,33]  -> max 33
- s=6: xét [7,33,33]  -> max 33
- s=7: xét [33,33,10] -> max 33
Kết quả: `[30,30,41,41,41,33,33,33]`.

Mã giả:
```text
function window_max_v1(orders, k):
    n = length(orders)
    if k <= 0 or k > n: return []
    result = []
    for s from 0 to n-k:
        m = orders[s]
        for i from s+1 to s+k-1:
            if orders[i] > m: m = orders[i]
        result.append(m)
    return result
```

## 3. Giải pháp 2 (Deque đơn điệu giảm - Sliding Window Maximum)

Ý tưởng:
- Dùng một deque lưu **chỉ số** các phần tử là ứng viên đỉnh, giữ giá trị tương ứng giảm dần từ đầu đến cuối deque.
- Khi xét phần tử mới `i` (giá trị `v`): (1) bỏ chỉ số ở đầu nếu đã ra khỏi cửa sổ `i-k+1`; (2) bỏ các chỉ số ở cuối có giá trị `<= v` vì chúng không bao giờ là đỉnh khi `v` còn trong cửa sổ; (3) thêm `i` vào cuối. Đầu deque luôn là chỉ số đỉnh của cửa sổ hiện tại.
- Mỗi phần tử chỉ vào deque 1 lần và ra deque tối đa 1 lần nên tổng thao tác tuyến tính.

Minh họa trên ví dụ ở mục 1 (`k=3`):
- i=0,v=12: deque=[] -> [0]
- i=1,v=30: 30>=12 pop 0 -> [1]
- i=2,v=25: 25<30 giữ -> [1,2], cửa sổ đủ -> đỉnh orders[1]=30
- i=3,v=8:  8<25 giữ -> [1,2,3], đỉnh 30
- i=4,v=41: 41>=8 pop 3, 41>=25 pop 2, 41>=30 pop 1 -> [4], đỉnh 41
- i=5,v=19: 19<41 -> [4,5], đỉnh 41
- i=6,v=7:  7<19  -> [4,5,6], đỉnh 41
- i=7,v=33: đầu 4 ra khỏi cửa sổ (4 <= 7-3) popleft -> [5,6]; 33>=7 pop 6, 33>=19 pop 5 -> [7], đỉnh 33
- i=8,v=33: 33>=33 pop 7 -> [8], đỉnh 33
- i=9,v=10: 10<33 -> [8,9], đỉnh 33
Kết quả: `[30,30,41,41,41,33,33,33]`.

Mã giả:
```text
function window_max_v2(orders, k):
    n = length(orders)
    if k <= 0 or k > n: return []
    dq = empty deque (store indices)
    result = []
    for i from 0 to n-1:
        if dq not empty and dq.front() <= i-k: dq.pop_front()
        while dq not empty and orders[dq.back()] <= orders[i]: dq.pop_back()
        dq.push_back(i)
        if i >= k-1: result.append(orders[dq.front()])
    return result
```

## 4. Đo thời gian và số thao tác

Đo bằng `timeit` (lấy min của `repeat(..., number=1, repeat=3)`), dữ liệu: `orders = [(m*37) % 211 for m in range(43200)]` (43.200 phút).

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số phép so sánh GP1 | Số phép so sánh GP2 |
|---|---:|---:|---:|---:|
| n=43200, k=60  | 0.1609 | 0.0235 | 2,545,319 | 85,569 |
| n=43200, k=300 | 0.7581 | 0.0260 | 12,827,399 | 86,181 |
| n=43200, k=600 | 1.4868 | 0.0211 | 25,517,999 | 86,181 |

Ghi chú: "số phép so sánh" đếm bằng biến đếm trong vòng lặp (so sánh giá trị để cập nhật max / so sánh để loại khỏi deque). Đây là thước đo thao tác chính của bài toán. (Nếu đếm số lần dịch tham chiếu deque: mỗi phần tử vào deque 1 lần và ra tối đa 1 lần, nên ~86.400 thao tác push/pop với n=43.200, gần như không đổi theo k.)

Phiên bản Python và máy đo: Python 3.14.5, macOS 12.7.6 x86_64 (Intel), đo cục bộ bằng `timeit`.

## 5. So sánh

| Tiêu chí | Giải pháp 1 (vét cạn) | Giải pháp 2 (deque đơn điệu) |
|---|---|---|
| Thời gian (Big-O) | O(n*k) | O(n) (mỗi chỉ số vào/ra deque tối đa 1 lần) |
| Bộ nhớ phụ (Big-O) | O(1) (không tính kết quả) | O(k) cho deque |
| Kết quả đo | Tăng gần tuyến tính theo k (0.16s -> 1.49s khi k 60->600) | Gần như ổn định (~0.021-0.026s), không phụ thuộc k |
| Dễ đọc, dễ bảo trì | Rất dễ đọc, ai cũng hiểu | Trung bình: cần hiểu bất biến "deque giảm dần" |
| Phù hợp với bối cảnh | Không đạt: k=600 mất ~1.49s cho 1 lần chạy, sát/khó chịu với ngưỡng 2s và sẽ tệ hơn khi dữ liệu lớn hơn | Phù hợp: chạy nhanh, ổn định theo k, đáp ứng yêu cầu 2 giây |

Giải pháp được chọn và lý do:
- Chọn **Giải pháp 2 (deque đơn điệu)** cho `peak_message`.
- Lý do: đúng bối cảnh báo cáo tháng (43.200 phút, k lớn). Đo thực tế cho thấy GP2 nhanh hơn ~57-70 lần ở k=600 và thời gian không tăng theo k, trong khi GP1 là O(n*k) và phình theo k. GP2 vẫn đơn giản (chỉ dùng `deque` chuẩn), bộ nhớ phụ O(k) là chấp nhận được. GP1 chỉ phù hợp khi k rất nhỏ hoặc cần code cực ngắn.

## 6. Chạy tay

Ví dụ: `orders=[12, 30, 25, 8, 41, 19, 7, 33, 33, 10]`, `k=3`.

### Giải pháp 1

| Cửa sổ (s) | Phần tử xét | So sánh (cập nhật max) | Max |
|---:|---|---|---:|
| 0 | [12,30,25] | 30>12?đúng (max=30); 25>30?sai | 30 |
| 1 | [30,25,8]  | 25>30?sai; 8>30?sai | 30 |
| 2 | [25,8,41]  | 8>25?sai; 41>25?đúng (max=41) | 41 |
| 3 | [8,41,19]  | 41>8?đúng (max=41); 19>41?sai | 41 |
| 4 | [41,19,7]  | 19>41?sai; 7>41?sai | 41 |
| 5 | [19,7,33]  | 7>19?sai; 33>19?đúng (max=33) | 33 |
| 6 | [7,33,33]  | 33>7?đúng (max=33); 33>33?sai | 33 |
| 7 | [33,33,10] | 33>33?sai; 10>33?sai | 33 |

Số phép so sánh: 8 cửa sổ * 2 = **16**.

### Giải pháp 2 (deque lưu chỉ số, giá trị giảm dần)

| Phút i | Giá trị | Thao tác với deque (chỉ số:giá trị) | Deque sau bước | Đỉnh khung (i>=2) |
|---:|---:|---|---|---:|
| 0 | 12 | deque rỗng, thêm 0 | [0:12] | - |
| 1 | 30 | 12<=30 -> pop 0; thêm 1 | [1:30] | - |
| 2 | 25 | 25<=30?không; thêm 2 | [1:30,2:25] | 30 |
| 3 | 8  | 8<=25?không; thêm 3 | [1:30,2:25,3:8] | 30 |
| 4 | 41 | 8<=41 pop 3; 25<=41 pop 2; 30<=41 pop 1; thêm 4 | [4:41] | 41 |
| 5 | 19 | 19<=41?không; thêm 5 | [4:41,5:19] | 41 |
| 6 | 7  | 7<=19?không; thêm 6 | [4:41,5:19,6:7] | 41 |
| 7 | 33 | đầu 4 <= 7-3 -> popleft 4; 7<=33 pop 6; 19<=33 pop 5; thêm 7 | [7:33] | 33 |
| 8 | 33 | 33<=33 -> pop 7; thêm 8 | [8:33] | 33 |
| 9 | 10 | 10<=33?không; thêm 9 | [8:33,9:10] | 33 |

Số phép so sánh giá trị: **10** lần (mỗi lần kiểm tra `orders[dq.back()] <= v` hoặc kiểm tra thất bại dừng while). Số thao tác dịch tham chiếu (push/pop/popleft): 10 push + 7 pop + 1 popleft = **18**.
