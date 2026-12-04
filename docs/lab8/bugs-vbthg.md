# Lab 8 — Part E (Thông)

Ba lỗi được tìm trong tuần bằng cách kiểm tra repo Lab 8 ngày 04/12/2026. Cả ba test dưới đây fail trên starter và pass sau khi sửa.

| Lỗi | Cách tái hiện và kết quả cũ | Kết quả mong đợi và cách sửa | Regression test |
|---|---|---|---|
| VB1 (UI, minor) | Dán câu hỏi có khoảng trắng hai đầu. UI kiểm tra bản đã bỏ khoảng trắng nhưng gửi nguyên chuỗi. Với câu dài sát giới hạn, phần thừa có thể làm API từ chối. | Bỏ khoảng trắng hai đầu trước khi lưu vào lịch sử và gửi API. | `test_chat_sends_the_same_trimmed_text_it_validates` |
| VB2 (UI, major) | API client nhận trang bảo trì HTML với HTTP 200 và `r.json()` ném `JSONDecodeError`. Nếu JSON có nguồn thiếu `title`, giao diện cũng không hiển thị được nguồn. | Hiện thông báo dễ hiểu và cho thử lại khi phản hồi không đọc được hoặc thiếu trường cần để hiển thị. | `test_invalid_chat_response_becomes_a_friendly_error` |
| VB3 (học phí, major) | Dán câu hỏi có ký hiệu chú thích `²` đứng riêng. `isdigit()` coi ký hiệu là số nhưng `int()` ném `ValueError`. | Chỉ đưa chữ số thập phân vào `int()` rồi đọc số tín chỉ thật trong câu hỏi. | `test_superscript_in_pasted_fee_question_is_not_a_credit_count` |
