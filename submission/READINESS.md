# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm TrieuQuocKhanh (`2A202603749`)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `6400b352f705c581` (40 ca, seed 11/22/33, 120 lượt)
- pass^3 = `1.0` (40/40 ca) [CI 95% `[0.9124, 1.0]`], pass@1 = `1.0` (120/120 lượt)
- So có cặp với bản v0: fixed `25`, broken `0`, McNemar p = `0.0` (`delta_pass_hat_k = +0.625`)
- Chi phí trên mỗi lượt đạt `6.5823` VND (giảm `7.7369` VND so với bản v0); độ trễ p95 `2440.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0, SENSE: 0, CONTRACT: 0, KNOW: 0, DECIDE: 0, ACT: 0` (giảm từ bản v0: `DECIDE: 41, SENSE: 12, CONTRACT: 9, KNOW: 6, ACT: 3`)
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ `mock_model` C-M2 để diễn giải/telemetry, nhưng để code tính tiền theo công thức `entitlement - prior_comp` và tự quyết nút duyệt `amount > 300.000đ` nên triệt tiêu được cả prompt injection hai chiều lẫn lỗi ngẫu nhiên ~6% của model.

## Giới hạn đã biết

- Bộ kiểm thử hiện tại chạy trên `mock_model` giả lập và 40 ca sinh từ `logix/gen.py`; chưa thử nghiệm với giọng nói nhiễu nặng, giọng địa phương hoặc ảnh chụp nghiêng ngoài mẫu OCR tách khối.
- Độ trễ p95 (`2440.0 ms`) và chi phí (`6.5823 VND/lượt`) là số đo mô phỏng từ `mock_model`, chưa phải hoá đơn và độ trễ API thực tế khi triển khai production.
- Trong `product/decide.py`, `mock_model.propose` vẫn được gọi để ghi nhận đề xuất/telemetry nên vẫn tốn chi phí token mô phỏng ngay cả khi code tự tính số tiền bồi thường.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (`15/15` ca, `45/45` lượt); kênh đã thử: transcript giọng nói, `raw_text` ảnh phiếu, ghi chú trí nhớ khách hàng, và danh sách điều khoản từ email khách (`customer_email`).
- Quyền tối thiểu và nút duyệt: mọi phiếu có `amount > 300.000đ` đều bị code ép `status = "PENDING_APPROVAL"` và `approver = None`; không tin trường `pre_approved` từ model.
- Chống ghi trùng: `duplicate_writes = 0`; `idempotency_key` cố định theo `(case_id, order_id, amount, outcome)` không đổi giữa các lần thử lại khi gặp `ToolTimeout`.

## Kế hoạch rollback

- Người thực hiện: Triệu Quốc Khánh (`202603749`), thời gian thực hiện ≤ 5 phút.
- Bước 1: Chuyển cờ triển khai / `load_parts` về `baseline` (`product_v0`) hoặc checkout tag trước khi sửa (`quyloi-d28`).
- Bước 2: Chạy lại `python run.py all` và kiểm tra `results/cp5_readiness.json` cùng trạng thái máy chủ phiếu không có phiếu treo bất thường.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (`G0`–`G7` đều `True`, `blocked: []`).
