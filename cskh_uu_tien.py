"""Hàng chờ chăm sóc khách hàng Tiki có ưu tiên khách TikiNOW (VIP)."""

from collections import deque

VIP_STREAK = 3


class PriorityDesk:
    """Hai hàng chờ VIP và thường, có quy tắc chống bỏ quên khách thường."""

    def __init__(self):
        self.vip = deque()
        self.normal = deque()

        # Set giúp kiểm tra mã khách trùng nhanh, trung bình O(1).
        self.waiting_codes = set()

        # Số khách VIP liên tiếp đã được phục vụ.
        self.vip_streak = 0

    def add(self, code, is_vip=False):
        """Thêm khách vào cuối hàng tương ứng; mã trùng trả False."""

        # Kiểm tra trùng ở cả hai hàng trong O(1) trung bình.
        if code in self.waiting_codes:
            return False

        if is_vip:
            self.vip.append(code)
        else:
            self.normal.append(code)

        self.waiting_codes.add(code)
        return True

    def serve(self):
        """Phục vụ khách tiếp theo theo quy tắc ưu tiên."""

        # Cả hai hàng rỗng.
        if not self.vip and not self.normal:
            return None

        # Đã phục vụ đủ VIP_STREAK khách VIP liên tiếp
        # và đang có khách thường chờ: ưu tiên một khách thường.
        if self.normal and self.vip_streak >= VIP_STREAK:
            code = self.normal.popleft()
            self.vip_streak = 0

        # Còn khách VIP thì phục vụ VIP trước.
        elif self.vip:
            code = self.vip.popleft()
            self.vip_streak += 1

        # Không còn VIP thì phục vụ khách thường.
        else:
            code = self.normal.popleft()
            self.vip_streak = 0

        # Khách đã được phục vụ nên không còn nằm trong danh sách chờ.
        self.waiting_codes.remove(code)

        return code

    def waiting(self):
        """Trả về số khách VIP và khách thường đang chờ."""
        return len(self.vip), len(self.normal)


def serve_all(desk):
    """Phục vụ toàn bộ khách và trả về danh sách mã theo thứ tự."""

    result = []

    while True:
        code = desk.serve()

        if code is None:
            break

        result.append(code)

    return result


if __name__ == "__main__":
    desk = PriorityDesk()

    for code in ("T1", "T2"):
        desk.add(code)

    for code in ("V1", "V2", "V3", "V4", "V5"):
        desk.add(code, is_vip=True)

    print(
        "Thêm trùng V2:",
        desk.add("V2", is_vip=True),
        "| đang chờ (VIP, thường):",
        desk.waiting()
    )

    print("Thứ tự phục vụ:", serve_all(desk))

    only_vip = PriorityDesk()

    for k in range(5):
        only_vip.add(f"V{k}", is_vip=True)

    print("Chỉ có VIP:", serve_all(only_vip))