# Phân tích và thiết kế: Hàng chờ ưu tiên khách TikiNOW

## 1. Input / Output

| Hàm / phương thức         | Đầu vào                             | Trả về khi hợp lệ                                                        | Trường hợp đặc biệt                                                                                                     |
| ------------------------- | ----------------------------------- | ------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------- |
| `PriorityDesk()`          | Không có                            | Tạo hai hàng `vip`, `normal`; set `waiting_codes`; biến `vip_streak = 0` | Hai hàng ban đầu rỗng                                                                                                   |
| `add(code, is_vip=False)` | `code`: mã khách; `is_vip`: Boolean | `True` nếu thêm thành công                                               | Mã đã có trong một trong hai hàng: `False`, không thay đổi vị trí; khách đổi loại vẫn bị xem là trùng                   |
| `serve()`                 | Không có                            | Trả về mã khách được phục vụ tiếp theo                                   | Hai hàng rỗng: `None`; chỉ có một loại khách thì phục vụ loại đó; khách thường được phục vụ thì đặt lại bộ đếm VIP về 0 |
| `waiting()`               | Không có                            | Tuple `(số VIP, số thường)`                                              | Hai hàng rỗng trả `(0, 0)`                                                                                              |
| `serve_all(desk)`         | `desk`: đối tượng `PriorityDesk`    | List mã khách theo thứ tự phục vụ                                        | Hàng rỗng ngay từ đầu trả `[]`; phục vụ cho tới khi `serve()` trả `None`                                                |

## 2. Thông tin lưu thêm và bảng điều kiện chọn hàng

Ngoài hai hàng `vip` và `normal`, cần lưu thêm:

- `waiting_codes`: kiểu `set`, chứa mã của tất cả khách đang chờ ở cả hai hàng. Dùng để kiểm tra mã trùng nhanh, trung bình O(1).
- `vip_streak`: kiểu `int`, đếm số khách VIP liên tiếp đã được phục vụ.

Hằng số `VIP_STREAK = 3` quy định số khách VIP liên tiếp tối đa trước khi ưu tiên một khách thường.

| VIP đang chờ | Thường đang chờ | Số VIP liên tiếp | Phục vụ    |
| ------------ | --------------- | ---------------- | ---------- |
| Rỗng         | Rỗng            | Bất kỳ           | Trả `None` |
| Có           | Có              | Nhỏ hơn 3        | VIP        |
| Có           | Có              | Từ 3 trở lên     | Thường     |
| Có           | Rỗng            | Bất kỳ           | VIP        |
| Rỗng         | Có              | Bất kỳ           | Thường     |

Quy tắc cập nhật bộ đếm:

- Phục vụ VIP: `vip_streak += 1`.
- Phục vụ khách thường: `vip_streak = 0`.
- Hai hàng rỗng: trả `None`, không tự đặt lại bộ đếm. Điều này bảo đảm nếu đã phục vụ đủ 3 VIP mà khách thường đến muộn thì khách thường được phục vụ ngay lượt kế tiếp.

## 3. Chạy tay ví dụ và bẫy 3

### 3.1. Ví dụ mục 2.4

Ban đầu:

- Hàng thường: T1, T2.
- Hàng VIP: V1, V2, V3, V4, V5.
- `vip_streak = 0`.

| Lượt | Hàng VIP sau phục vụ | Hàng thường sau phục vụ | VIP liên tiếp | Khách được phục vụ |
| ---: | -------------------- | ----------------------- | ------------: | ------------------ |
|    1 | V2, V3, V4, V5       | T1, T2                  |             1 | V1                 |
|    2 | V3, V4, V5           | T1, T2                  |             2 | V2                 |
|    3 | V4, V5               | T1, T2                  |             3 | V3                 |
|    4 | V4, V5               | T2                      |             0 | T1                 |
|    5 | V5                   | T2                      |             1 | V4                 |
|    6 | Rỗng                 | T2                      |             2 | V5                 |
|    7 | Rỗng                 | Rỗng                    |             0 | T2                 |

Kết quả:

`['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']`

### 3.2. Bẫy 3 – Khách thường đến muộn

Ban đầu chỉ có 3 khách VIP: V1, V2, V3. Chưa có khách thường.

| Lượt | Hàng VIP sau phục vụ | Hàng thường sau phục vụ | VIP liên tiếp | Khách được phục vụ |
| ---: | -------------------- | ----------------------- | ------------: | ------------------ |
|    1 | V2, V3               | Rỗng                    |             1 | V1                 |
|    2 | V3                   | Rỗng                    |             2 | V2                 |
|    3 | Rỗng                 | Rỗng                    |             3 | V3                 |

Sau lượt 3, khách T1 mới được thêm vào hàng thường. Bộ đếm vẫn là 3 nên lượt tiếp theo phục vụ T1 ngay và đặt bộ đếm về 0.

Điểm quan trọng: Không đặt lại `vip_streak` khi hai hàng rỗng, vì chưa có khách thường nào được phục vụ để kết thúc chuỗi VIP liên tiếp.

## 4. Vì sao dùng deque?

`deque` phù hợp với hàng đợi vì:

- `append()` thêm khách vào cuối hàng trong O(1).
- `popleft()` lấy khách ở đầu hàng trong O(1).
- Không phải dịch chuyển các phần tử còn lại sau khi lấy khách.

Nếu dùng `list.pop(0)`, các phần tử phía sau phải dịch chuyển vị trí, khiến mỗi lần lấy khách tốn O(n). Khi có nhiều khách, tổng thời gian phục vụ sẽ tăng đáng kể.

Ngoài ra, dùng `set` để lưu mã khách đang chờ giúp kiểm tra trùng trung bình O(1), thay vì duyệt cả hai hàng.

## 5. Bộ dữ liệu thử

| STT | Dữ liệu đầu vào / thao tác                                                          | Kết quả mong đợi                                                                           | Kết quả chạy thật  |
| --: | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ | ------------------ |
|   1 | Thường `[T1]`, VIP `[V1]`                                                           | `['V1', 'T1']`                                                                             | Chưa chạy trên máy |
|   2 | Thường `[T1, T2]`, VIP `[V1, V2, V3, V4, V5]`                                       | `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']`                                               | Chưa chạy trên máy |
|   3 | Chỉ có VIP `[V1, V2, V3, V4]`                                                       | `['V1', 'V2', 'V3', 'V4']`                                                                 | Chưa chạy trên máy |
|   4 | Chỉ có thường `[T1, T2]`                                                            | `['T1', 'T2']`                                                                             | Chưa chạy trên máy |
|   5 | Phục vụ V1, V2, V3 khi chưa có khách thường; sau đó thêm T1                         | Lượt tiếp theo phải phục vụ T1                                                             | Chưa chạy trên máy |
|   6 | Thường `[T1]`, VIP `[V1]`; thêm lại T1 ở hàng thường, thêm T1 ở hàng VIP và thêm V1 | Cả ba lần thêm đều trả `False`; `waiting()` là `(1, 1)`                                    | Chưa chạy trên máy |
|   7 | Hai hàng rỗng; gọi `serve()`, sau đó thêm T9 vào hàng thường                        | `serve()` trả `None`; lần phục vụ sau trả `T9`                                             | Chưa chạy trên máy |
|   8 | Thường 2.000 khách, VIP 6.000 khách                                                 | Phục vụ đủ 8.000 khách trong dưới 1 giây; 5 khách đầu: V0, V1, V2, T0, V3; cuối cùng T1999 | Chưa chạy trên máy |

Lưu ý: Cột kết quả chạy thật cần được xác nhận bằng cách chạy chương trình và bộ kiểm thử trên máy trước khi nộp bài.

## 6. Độ phức tạp

Gọi:

- `v`: số khách VIP đang chờ.
- `t`: số khách thường đang chờ.
- `n = v + t`: tổng số khách đang chờ.

| Hàm / phương thức | Độ phức tạp     | Giải thích                                                                                    |
| ----------------- | --------------- | --------------------------------------------------------------------------------------------- |
| `add()`           | O(1) trung bình | Kiểm tra trùng bằng set O(1) trung bình; thêm vào deque O(1); thêm mã vào set O(1) trung bình |
| `serve()`         | O(1)            | Kiểm tra hàng, so sánh bộ đếm, `popleft()` và xóa mã khỏi set đều O(1)                        |
| `waiting()`       | O(1)            | Lấy độ dài hai deque bằng `len()`                                                             |
| `serve_all()`     | O(v + t)        | Mỗi khách được lấy ra đúng một lần; tổng cộng phục vụ n khách                                 |

Lưu ý: Kiểm tra thành viên của `set` có độ phức tạp O(1) trung bình; trong trường hợp xấu do va chạm băm có thể cao hơn.

## 7. Nếu đổi quy tắc thành 5 VIP rồi 2 khách thường

Cần thay đổi cách xử lý số khách thường được phục vụ sau mỗi chuỗi VIP.

Có thể dùng hai hằng số:

- `VIP_STREAK = 5`: số VIP liên tiếp tối đa.
- `NORMAL_BATCH = 2`: số khách thường cần phục vụ sau chuỗi VIP.

Để hỗ trợ thay đổi quy tắc mà không phải viết lại thuật toán, có thể bổ sung biến `normal_remaining` để đếm số khách thường còn phải phục vụ trong lượt ưu tiên.

Khi đã đủ 5 VIP liên tiếp và hàng thường không rỗng, đặt `normal_remaining = 2`. Mỗi lần phục vụ khách thường thì giảm biến này đi 1. Khi hết lượt ưu tiên, đặt lại bộ đếm VIP và tiếp tục phục vụ VIP nếu còn khách.

Như vậy, số lượng VIP và số lượng khách thường được điều chỉnh bằng hằng số, không cần viết lại toàn bộ logic chọn hàng.
