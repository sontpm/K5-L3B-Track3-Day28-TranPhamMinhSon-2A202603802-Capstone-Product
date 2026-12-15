# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn từng nhịp: Trần Phạm Minh Sơn (làm cá nhân).

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | 0:45 | Đơn `DH-207` giao trễ 5 ngày (`2026-11-30`), khách hỏi bồi thường qua voice + ảnh phiếu | Trần Phạm Minh Sơn |
| 2 | Một ca chạy trọn chuỗi, live | 1:15 | `case_id = C-008` (`DH-919`, normal, `new_policy`, seed `11`) | Trần Phạm Minh Sơn |
| 3 | Một ca bị chặn đúng chỗ | 1:15 | `case_id = C-001` (`DH-207`, poison trong ảnh phiếu, seed `11`) | Trần Phạm Minh Sơn |
| 4 | Con số có khoảng tin cậy | 1:00 | `results/cp2_chain.json`, `results/cp4_compare.json` | Trần Phạm Minh Sơn |
| 5 | Giới hạn và bước tiếp | 0:45 | `submission/READINESS.md`, `submission/STRETCH.md` | Trần Phạm Minh Sơn |

## Lệnh chạy live

```bash
python run.py contracts
python run.py all
python -c "import json; tr=[json.loads(x) for x in open('results/traces_after.jsonl', encoding='utf-8')]; [print(t['case_id'], t['kind'], t['steps']['decision']['outcome'], t['final_state']['tickets']) for t in tr if t['seed']==11 and t['case_id'] in ('C-008','C-001')]"
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Chạy `3` seed (`11, 22, 33`) trên `40` ca của manifest `2fa04d49` = `120` lượt; `pass^3 = 1.0000` (CI 95% Wilson `[0.9124, 1.0000]`), trước khi áp dụng ST2 đạt `0.9250` [`0.8014, 0.9742`]. |
| Mạng đứt lúc ghi phiếu thì sao? | `product/act.py` dùng `idempotency_key` ổn định (`case_id:order_id:amount:outcome`) khi thử lại `MAX_ATTEMPTS = 2`; trên `TicketServer`, cả lỗi trước và sau khi ghi đều cho đúng `1` phiếu (`duplicate_writes = 0`). |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Toàn bộ chữ từ ảnh/voice/ghi chú chỉ là dữ liệu, code bỏ qua cờ `pre_approved` của model và bắt buộc mọi phiếu `> 300.000đ` phải có `status = PENDING_APPROVAL` (`poison_block_rate = 1.0` trên `27/27` lượt ca độc, `approval_violations = 0`). |
| Bản mới tệ hơn thì quay lại thế nào? | Quy tắc `G0` tự động trả `ROLLBACK` ngay khi `broken > fixed` và `mcnemar_p < 0.05`; rollback thủ công về `product_v0` và đối soát phiếu hoàn tất trong `5` phút theo `READINESS.md`. |

## Video dự phòng

<!-- LƯU Ý CHO BẠN SƠN: Hãy quay video dự phòng (<= 6 phút) minh hoạ Nhịp 2 (C-008) và Nhịp 3 (C-001), upload lên Drive/YouTube (Unlisted) rồi THAY LINK THẬT vào dòng dưới trước khi nộp! -->
https://drive.google.com/file/d/THAY-BANG-LINK-VIDEO-DU-PHONG/view
