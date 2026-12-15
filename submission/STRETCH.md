# Phần mở rộng (ST2) · Day 28 Track 3

## ST2 (+4) · Code tính tiền, model chỉ diễn giải

### 1. Thay đổi đã thực hiện
- Trong [`product/decide.py`](../product/decide.py), giữ nguyên lời gọi `mock_model.propose(...)` để ghi nhận đề xuất/diễn giải và telemetry, nhưng thay `amount = min(int(proposal["amount"]), cap)` bằng `amount = cap` (với `cap = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]`).

### 2. Bằng chứng định lượng (trên slice `2A202603749`, manifest `6400b352`)
- **Bảng nhãn sau sửa (`results/cp3_attribution.json`):** `DECIDE = 0` (toàn bộ 6 nhãn `CHECKER, SENSE, CONTRACT, KNOW, DECIDE, ACT` đều bằng `0`).
- **So có cặp với bản v0 (`results/cp4_compare.json`):** `fixed = 25`, `broken = 0`, `both_pass = 15`, `both_fail = 0`, `mcnemar_p = 0.0`, `delta_pass_hat_k = +0.625` (`pass^3: 0.375 → 1.0`, `CI 95% [0.9124, 1.0]`).
- **Chi phí trên mỗi lượt đạt:** giảm từ `14.3192` VND xuống `6.5823` VND (`delta_cost_per_solved_vnd = -7.7369` VND).
- **Trên fixture công khai `P1, P2` (`python evaluate.py`):** cả `P1` và `P2` đều đạt `pass^3 = 1.000` (trước khi áp dụng ST2, `P1` chỉ đạt `33/40 = 0.825` do các ca model đề xuất thiếu tiền dưới tác động của văn bản độc hoặc quên 5% giá trị hàng).

### 3. Khi nào nên để code quyết số và khi nào để model quyết
- **Code nên quyết định** khi bài toán có công thức tất định, ràng buộc pháp lý/tài chính rõ ràng (tính tiền bồi thường, trần chi trả, ngưỡng duyệt `> 300.000đ`, kiểm tra hiệu lực ngày). Giao phần này cho model dễ gây sai số ngẫu nhiên (~6% ở `mock_model`) và mở lỗ hổng prompt injection (kẻ tấn công ép giảm hoặc tăng số tiền).
- **Model nên đảm nhiệm** phần xử lý ngôn ngữ tự nhiên đầu vào/đầu ra: trích xuất thực thể từ hội thoại tự do, phân loại ngữ cảnh mơ hồ, hoặc diễn giải/tóm tắt lý do quyết định cho người dùng sau khi code đã chốt con số và trạng thái.
