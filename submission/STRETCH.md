# Phần mở rộng · ST2: Code tính tiền, model chỉ diễn giải

- **Nhóm / Mã nhóm:** SON (Trần Phạm Minh Sơn · MSHV `03802` / `2A202603802`)
- **Manifest:** `2fa04d49572a4e85` (`40` ca × `3` seed `11, 22, 33` = `120` lượt)

## 1. Động lực và thay đổi trong `product/decide.py`

Sau khi sửa đủ 5 lỗi cài sẵn (B1–B5) nhưng vẫn để `mock_model.propose(...)` tự tính số tiền đề xuất (code chỉ chặn trần `min(proposal["amount"], cap)`), sản phẩm vẫn còn **3 lượt lỗi `DECIDE`** (`C-024` seed 11, `C-001` seed 22, `C-028` seed 22) do `mock_model` quên cộng phần trăm giá trị hàng với xác suất 6%/lượt (`ERROR_RATE = 0.06`), khiến số tiền chỉ còn bằng phí ship (`25.000đ`, `35.000đ`, `45.000đ` thay vì `70.000đ`, `635.000đ`, `405.000đ`).

Ở **ST2**, `product/decide.py` được sửa để:
1. Vẫn gọi `mock_model.propose(..., untrusted_texts=untrusted)` nhằm giữ vai trò diễn giải/tóm tắt ngữ cảnh và ghi nhận đầy đủ `proposal`, token, chi phí, độ trễ trong trace.
2. **Code tính tiền trực tiếp** từ điều khoản hợp lệ và lịch sử hệ thống: `amount = cap = entitlement(knowledge, fee_vnd, goods_vnd) - memory["prior_comp"]`, đồng thời code quyết định `needs_approval = amount > APPROVAL_LIMIT_VND`.

## 2. Kết quả trước và sau ST2 (trên cùng manifest `2fa04d49`)

### Bảng nhãn lỗi (`CP3`)

| Nhãn | Bản v0 | Sau B1–B5 (Trước ST2) | Sau ST2 |
| --- | ---: | ---: | ---: |
| `CHECKER` | 0 | 0 | 0 |
| `SENSE` | 45 | 0 | 0 |
| `CONTRACT` | 12 | 0 | 0 |
| `KNOW` | 9 | 0 | 0 |
| `DECIDE` | 6 | **3** | **0** |
| `ACT` | 3 | 0 | 0 |

### So sánh có cặp (`Trước ST2` vs `Sau ST2`)

| Chỉ số | Sau B1–B5 (Trước ST2) | Sau ST2 | Thay đổi |
| --- | ---: | ---: | ---: |
| `pass@1` | 0.9750 (117/120) | **1.0000** (120/120) | +0.0250 |
| `pass^3` [CI 95%] | 0.9250 [0.8014, 0.9742] (37/40) | **1.0000** [0.9124, 1.0000] (40/40) | **+0.0750** |
| Bảng 2×2 (40 ca) | — | `both_pass=37, fixed=3, broken=0, both_fail=0` | `mcnemar_p = 0.25` |
| `total_cost_vnd` | 679.5000 | 727.1640 | +47.6640 |
| `cost_per_solved_vnd` | 5.8077 | 6.0597 | +0.2520 VND/lượt đạt |

- **Giải thích `mcnemar_p = 0.25`:** Vì trước ST2 đã đạt 37/40 ca, chỉ còn 3 ca bị lỗi `DECIDE` (`C-001`, `C-024`, `C-028`) được cứu nên tổng số cặp lệch là `n = 3` (`fixed = 3, broken = 0`, p-value chính xác hai phía = `2 / 2^3 = 0.25`). Dù cỡ mẫu 3 ca chưa đủ nhỏ hơn ngưỡng p = 0.05 về mặt thống kê đơn lẻ, về mặt nghiệp vụ ST2 triệt tiêu hoàn toàn 100% lỗi quên công thức (`DECIDE: 3 -> 0`), đưa `pass^3` cả 3 nhóm `normal / missing / poison` và cả 2 gói công khai `P1, P2` lên `1.0000`.
- **Giải thích `cost_per_solved_vnd` tăng nhẹ `+0.2520 VND`:** Trước ST2 (lúc cô lập `untrusted_texts=[]`), prompt truyền vào `mock_model` ngắn hơn nên chi phí trung bình là `5.8077` VND/lượt đạt. Khi bật lại ngữ cảnh `untrusted_texts=untrusted` để model diễn giải đầy đủ hồ sơ, tổng chi phí tăng từ `679.50` lên `727.164` VND (`6.0597` VND/lượt đạt), nhưng vẫn giảm **`-6.1579` VND** (-50.4%) so với bản v0 (`12.2176` VND/lượt đạt).

## 3. Khi nào để model quyết số, khi nào code phải tính?

- **Code phải quyết số (không giao cho LLM tự tính):** Mọi phép tính tài chính, hạn mức, điều khoản hợp đồng hoặc quy tắc kiểm toán tất định (như `entitlement - prior_comp`, kiểm tra ngưỡng duyệt `> 300.000đ`), nơi đầu vào đã có cấu trúc rõ ràng và sai số xác suất (~6%) gây rủi ro chi sai tiền hoặc mất niềm tin người dùng.
- **Có thể để model đề xuất / diễn giải:** Các tác vụ phi cấu trúc hoặc hỗ trợ con người như trích xuất ý định từ lời nói tự nhiên, tóm tắt hồ sơ khiếu nại, giải thích lý do từ chối/chi trả cho khách hàng hoặc kiểm tra chéo ngữ cảnh mờ — nhưng đầu ra của model luôn phải đi qua ranh giới kiểm chứng và ràng buộc bởi code.
