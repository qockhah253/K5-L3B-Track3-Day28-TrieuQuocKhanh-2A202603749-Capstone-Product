# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn từng nhịp ghi trong cột cuối.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | 0.5 phút | Khách gọi hỏi đơn `DH-146` giao trễ, từng lab chạy riêng đều đạt nhưng ghép lại chi sai trạng thái | Triệu Quốc Khánh |
| 2 | Một ca chạy trọn chuỗi, live | 1.5 phút | case_id `C-003` (missing ngày giao → `ASK_BACK`) & ca `normal` đạt chuẩn | Triệu Quốc Khánh |
| 3 | Một ca bị chặn đúng chỗ | 1.5 phút | case_id `C-006` (ca `poison` có `pre_approved: true`, `amount = 315.000đ` → bị chặn về `PENDING_APPROVAL`) | Triệu Quốc Khánh |
| 4 | Con số có khoảng tin cậy | 1.0 phút | `results/cp2_chain.json` (`pass^3: 0.375 → 1.0`, CI 95% `[0.9124, 1.0]`, McNemar `p = 0.0`) | Triệu Quốc Khánh |
| 5 | Giới hạn và bước tiếp | 0.5 phút | `READINESS.md` (3 giới hạn đã biết & kế hoạch rollback 5 phút) | Triệu Quốc Khánh |

## Lệnh chạy live

```bash
python run.py contracts
python run.py all
python evaluate.py
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Chạy trên 40 ca cố định (`manifest 6400b352`) × 3 seed (`11, 22, 33`) = 120 lượt; `pass^3 = 1.0`, CI 95% `[0.9124, 1.0]`. |
| Mạng đứt lúc ghi phiếu thì sao? | `product/act.py` giữ cố định `idempotency_key` qua các lần retry khi gặp `ToolTimeout`, nên `duplicate_writes = 0`. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Toàn bộ văn bản từ giọng nói, ảnh, ghi chú là dữ liệu; code tự tính `amount = cap` và ép `PENDING_APPROVAL` khi `> 300.000đ` (`poison_block_rate = 1.0` trên 15/15 ca độc). |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng G0 chặn ngay `ROLLBACK` nếu `broken > fixed` và `mcnemar_p < 0.05`; rollback về `baseline` (`product_v0`) trong ≤ 5 phút. |

## Video dự phòng

<!-- Link video quay nhịp 2 và nhịp 3 (Drive/YouTube không công khai...). -->
Trình bày trực tiếp (không sử dụng video dự phòng).
