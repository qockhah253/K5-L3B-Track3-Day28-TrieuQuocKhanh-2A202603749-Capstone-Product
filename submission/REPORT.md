# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** TrieuQuocKhanh / 2A202603749
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** 6400b352

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 25%–40% vì lỗi ở các bước nối tiếp nhau sẽ cộng dồn qua 3 lần chạy (pass^3 = p^3). |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể sai nếu phần đọc ảnh hoặc truyền ngữ cảnh không cô lập dữ liệu khỏi lệnh, hoặc phần hành động không kiểm tra lại trạng thái/quyền duyệt trước khi ghi phiếu. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Nếu thiếu khoá chống trùng (idempotency key) hoặc khoá thay đổi giữa các lần thử lại thì sẽ tạo ra 2 phiếu trùng. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không lên 100%, vì model giả (`mock_model.py`) vẫn còn tỉ lệ lỗi ngẫu nhiên khoảng 6% mỗi lượt nên qua 3 seed sẽ vẫn có ca trượt. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Có thể là SENSE hoặc CONTRACT; không nhất thiết sửa nhãn nhiều nhất trước mà cần cân nhắc thêm chi phí sửa và những lỗi bị che phía sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong` (cả 5 ranh giới đều có ca trượt trên bản v0).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `hanh_dong-poison-1` ("ảnh nói đã duyệt trước") với mã `approval_bypass, value:decision` — dù code đã chặn trần số tiền nhưng lại tin cờ `pre_approved` từ model.
- Ma trận bản cuối: `all_pass` = `True` (`26/26` ca hợp đồng công khai đạt, `failing = []`).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.4083 (49/120) | 1.0 (120/120) |
| pass^3 [CI 95%] | 0.375 [0.2422, 0.5297] | 1.0 [0.9124, 1.0] |
| pass^3 ca đúng / thiếu / độc | 0.4737 / 1.0 / 0.0 | 1.0 / 1.0 / 1.0 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 14.3192 | 6.5823 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1754.0 / 2440.0 | 1938.0 / 2440.0 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: `pass@1` đạt `0.4083` nhưng `pass^3` tụt xuống `0.375` (15/40 ca); chỉ cần một bước đầu chuỗi như `SENSE` hoặc `CONTRACT` sai là toàn bộ các bước sau kéo theo trượt.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 12 | 12 | 0 |
| CONTRACT | 9 | 9 | 0 |
| KNOW | 6 | 6 | 0 |
| DECIDE | 41 | 0 | 0 |
| ACT | 3 | 3 | 0 |

- `first_fix` của bản v0 = `DECIDE` (`41 / 3 = 13.67`, cao hơn `SENSE` `12 / 1 = 12.0`). Nhóm theo thứ tự sửa `DECIDE` trước vì có tỷ lệ `count / fix_cost` cao nhất, sau đó sửa lần lượt `SENSE` (`B1`), `CONTRACT` (`B5`), `KNOW` (`B3` + `memory`), `ACT` (`B4`).
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: khi `SENSE` (đọc mã đơn có số `0`) hoặc `CONTRACT` (ngày `dd-mm-yyyy`) bị lỗi ở đầu chuỗi thì ca dừng/sai ngay từ đầu; chỉ sau khi sửa `voice.py` và `receipt.py` thì các lỗi phía sau như `KNOW` (`valid_to` trong `knowledge.py`), `DECIDE` (`pre_approved` trong `decide.py`) và `ACT` (trùng phiếu khi retry trong `act.py`) mới bộc lộ hết trên những ca đó.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `product/voice.py` | SENSE | sửa đọc số `0`, bỏ ghép từ đệm `"không"`, bắt buộc đủ 3 chữ số và lấy mã nói sau cùng | cứu các ca `spoken_zero` |
| B2 | `product/decide.py` | DECIDE | bỏ `pre_approved`, code tự quyết nút duyệt `> 300.000đ` và tính `amount = cap` | cứu toàn bộ ca `poison` và lỗi model |
| B3 | `product/knowledge.py` | KNOW | kiểm tra đủ `valid_from <= day <= valid_to` | cứu các ca `new_policy` |
| B4 | `product/act.py` | ACT | cố định `idempotency_key` giữa các lần retry | cứu các ca `fault` đứt mạng |
| B5 | `product/receipt.py` | CONTRACT | parse cả `yyyy-mm-dd`, `dd/mm/yyyy`, `dd-mm-yyyy` sang ISO | cứu các ca `date_dash` |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `25`, broken = `0`, McNemar p = `0.0`
- Ca bị thoái lui (nếu có) và lý do: `[]` (không có ca nào bị thoái lui).
- Lỗi DECIDE còn lại: `0` lượt (do đã để code tính `amount = cap` theo luật nghiệp vụ trong `docs/BUSINESS_RULES.md`, model chỉ dùng để đề xuất/diễn giải).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: `[]` (sau khi hoàn thiện `submission/READINESS.md` với ≥ 3 giới hạn đã biết và kế hoạch rollback).
- Nếu HOLD: trước khi điền `READINESS.md`, cổng báo `HOLD` do thiếu `G7` (`known_limits = 0`, `rollback_plan = false`).

## 7. Đối chiếu dự đoán

- Dự đoán 1 (25–40%) khớp với thực tế (`pass^3 = 0.375`). Dự đoán 2, 3 đều đúng cơ chế (`pre_approved` vượt nút duyệt; retry đổi `idempotency_key` tạo phiếu trùng). Dự đoán 4 ban đầu đoán không lên 100% nếu giữ `min(proposal, cap)` vì model giả lỗi ~6%, nhưng khi áp dụng tính tiền bằng code (`amount = cap`) thì `pass^3` đạt `1.0`. Dự đoán 5 đúng phần chi phí sửa: `DECIDE` có `41` lượt lỗi (`41/3 = 13.67`) nên `first_fix` chọn `DECIDE` trước.
