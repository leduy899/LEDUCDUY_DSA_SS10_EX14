"""Tìm đỉnh số đơn trong từng khung k phút để điều phối nhân sự kho Tiki."""


from collections import deque


def window_max_v1(orders, k):
    """Trả về list đỉnh của từng khung k phút liên tiếp.

    Ý tưởng: duyệt từng vị trí bắt đầu cửa sổ, quét k phần tử trong cửa sổ để tìm
    giá trị lớn nhất rồi ghi nhận. Không sửa list đầu vào.
    Độ phức tạp: thời gian O(n*k), bộ nhớ phụ O(1) (không tính list kết quả).
    """
    n = len(orders)
    if k <= 0 or k > n:
        return []

    result = []
    for start in range(n - k + 1):
        current_max = orders[start]
        for i in range(start + 1, start + k):
            if orders[i] > current_max:
                current_max = orders[i]
        result.append(current_max)
    return result


def window_max_v2(orders, k):
    """Trả về list đỉnh của từng khung k phút liên tiếp.

    Ý tưởng: dùng deque đơn điệu giảm lưu chỉ số ứng viên đỉnh. Khi trượt cửa sổ,
    loại chỉ số đã ra khỏi khung ở đầu deque; loại các chỉ số có giá trị nhỏ hơn
    hoặc bằng giá trị mới ở cuối deque (vì chúng không thể là đỉnh). Đầu deque
    luôn là chỉ số của đỉnh khung hiện tại. Không dùng max() trên lát cắt.
    Độ phức tạp: thời gian O(n), bộ nhớ phụ O(k).
    """
    n = len(orders)
    if k <= 0 or k > n:
        return []

    candidates = deque()
    result = []
    for i, value in enumerate(orders):
        # Loại phần tử đã nằm ngoài cửa sổ [i-k+1, i]
        if candidates and candidates[0] <= i - k:
            candidates.popleft()
        # Duy trì deque giảm dần theo giá trị
        while candidates and orders[candidates[-1]] <= value:
            candidates.pop()
        candidates.append(i)

        # Khi cửa sổ đầu tiên đủ k phần tử thì bắt đầu ghi kết quả
        if i >= k - 1:
            result.append(orders[candidates[0]])
    return result


def peak_message(orders, k):
    """Tạo thông báo đỉnh đơn cho trưởng kho, dùng giải pháp v2 (deque đơn điệu).

    Ý tưởng: kiểm tra tính hợp lệ của k, tính đỉnh các khung bằng window_max_v2,
    rồi lấy đỉnh cao nhất/thấp nhất và vị trí khung đầu tiên đạt đỉnh cao nhất.
    Độ phức tạp: thời gian O(n), bộ nhớ phụ O(n) cho list đỉnh.
    """
    if k <= 0:
        return "Độ dài khung phải lớn hơn 0."
    if k > len(orders):
        return f"Chưa đủ dữ liệu cho khung {k} phút."

    peaks = window_max_v2(orders, k)
    highest = peaks[0]
    lowest = peaks[0]
    highest_index = 0
    for i, value in enumerate(peaks):
        if value > highest:
            highest = value
            highest_index = i
        if value < lowest:
            lowest = value

    return (
        f"Khung {k} phút: đỉnh cao nhất {highest} đơn "
        f"(khung bắt đầu phút {highest_index}), đỉnh thấp nhất {lowest} đơn."
    )


if __name__ == "__main__":
    minutes = [12, 30, 25, 8, 41, 19, 7, 33, 33, 10]
    print(window_max_v2(minutes, 3))
    print(peak_message(minutes, 3))
    print(peak_message(minutes, 1))
    print(peak_message(minutes, 11))
    print(peak_message(minutes, 0))
    day = [(m * 37) % 211 for m in range(24 * 60 * 30)]
    print(peak_message(day, 600))
