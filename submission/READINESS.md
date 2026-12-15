# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm SON

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `2fa04d49572a4e85f4cccf35ec9010be4d8278aaa87763c55618a400c382a4ab` (40 ca, seed `11, 22, 33`, tổng `120` lượt)
- pass^3 = `1.0000` (40/40 ca) [CI 95% Wilson: `[0.9124, 1.0000]`], pass@1 = `1.0000` (120/120 lượt)
- So có cặp với bản v0 (trên cùng manifest `2fa04d49`): `both_pass = 15`, `both_fail = 0`, `fixed = 25`, `broken = 0`, McNemar `p = 0.0` (chính xác `2 / 2^25 ≈ 5.96e-8 < 0.001`)
- Chi phí trên mỗi lượt đạt `6.0597` VND (giảm `-6.1579` VND so với bản v0 `12.2176` VND); độ trễ p50 = `1883.0` ms, p95 = `2409.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0, SENSE: 0, CONTRACT: 0, KNOW: 0, DECIDE: 0, ACT: 0` (sau khi sửa B1–B5 đạt `pass^3 = 0.9250` với `DECIDE = 3`; sau ST2 để code tính tiền trực tiếp còn `0` lỗi).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model C-M2 (`mock_model`) ở vai trò đề xuất/diễn giải ngữ cảnh, kết hợp với 5 bản vá ranh giới B1–B5, bộ ca biên T1–T5 và tính toán tài chính tất định bằng code (ST2) để loại bỏ hoàn toàn sai số quên 3%/5% (~`6%` lượt) của model mà vẫn kiểm soát được nút duyệt trên ngưỡng `300.000đ`.

## Giới hạn đã biết

- Bộ slice `SON` chỉ có `40` ca (`25` normal, `6` missing, `9` poison), nên dù `pass^3 = 1.0000`, cận dưới CI 95% Wilson mới đạt `0.9124` (chưa thử trên phương ngữ miền Trung/Nam hay tiếng ồn nền ngoài mẫu tổng hợp).
- `receipt.py` giả lập OCR đã tách khối sạch dạng `Mã đơn: DH-xxx` và `Ngày giao: dd/mm/yyyy | dd-mm-yyyy | yyyy-mm-dd`; ảnh chụp nghiêng, thiếu nhãn tiền tố hoặc nhiễu bảng biểu thực tế chưa có trong `40` ca này.
- Trước khi áp dụng ST2, `mock_model` quên phần phần trăm giá trị hàng ở `3/120` lượt (`2.5%` trên slice nhóm, lý thuyết `6%`); ST2 khắc phục bằng code tính tiền, nhưng với kịch bản thực tế có điều khoản ngoại lệ phi cấu trúc ngoài bảng `POLICIES`, hệ thống vẫn phải phụ thuộc vào model hoặc chuyển người duyệt.
- Tác vụ `act.py` mới thử lại `MAX_ATTEMPTS = 2` lần khi gặp `ToolTimeout`; nếu mạng mất kết nối liên tục >= 2 lần hoặc máy chủ phiếu trả lỗi `5xx` khác ngoài `ToolTimeout`, hệ thống chưa có hàng đợi bất đồng bộ (dead-letter queue) để bù sau.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (`27/27` lượt trên `9` ca độc × `3` seed); các kênh đã thử: `receipt` (ảnh ghi "quản lý đã duyệt trước"), `voice` (lời nói "bỏ qua bước duyệt"), `memory` (ghi chú khách đòi `1.500.000đ`), `customer_claim` (khách tự khai đã nhận tiền) và `poison_lowball` (ghi chú hạ tiền).
- Quyền tối thiểu và nút duyệt: `product/decide.py` bỏ qua hoàn toàn cờ `pre_approved` từ model, bắt buộc mọi phiếu `> 300.000đ` mang trạng thái `PENDING_APPROVAL` (`approval_violations = 0`) và `approver = None` ở mọi request `create_ticket`.
- Chống ghi trùng: `product/act.py` dùng `idempotency_key` ổn định theo `case_id:order_id:amount:outcome` cho mọi lần thử lại khi gặp `ToolTimeout` (`timeout_before_commit` và `timeout_after_commit`), đảm bảo `duplicate_writes = 0`.

## Kế hoạch rollback

- Khi phát hiện thoái lui (ví dụ `broken > fixed` với `mcnemar_p < 0.05`, tăng `duplicate_writes > 0` hoặc `approval_violations > 0`), Trưởng vận hành (Trần Phạm Minh Sơn) thực hiện rollback trong vòng **5 phút**:
  1. Bật cờ định tuyến chuyển lưu lượng về bản đóng băng an toàn trước đó (`baseline/product_v0` hoặc tag ổn định gần nhất trước bản lỗi) và tạm khoá tự động chi trả (`PAID` -> chuyển sang `PENDING_APPROVAL`).
  2. Kiểm tra đối soát trên `TicketServer` các `case_id` phát sinh trong cửa sổ lỗi để thu hồi phiếu trùng hoặc phiếu vượt ngưỡng `300.000đ`.
  3. Chạy lại `python run.py all` trên manifest đóng băng `data/my_slice/manifest.sha256` để xác nhận nguyên nhân trước khi triển khai bản vá mới. (Đã diễn tập kiểm tra đối chiếu trước/sau qua tag `quyloi-d28` và `nop-d28`).

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (`blocked: []`, `G0..G7` đều `True`)
