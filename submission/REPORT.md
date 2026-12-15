# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** SON (làm cá nhân · Trần Phạm Minh Sơn)
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** 2fa04d49

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Dự đoán pass^3 của bản v0 sẽ thấp (khoảng 25%–45%) do lỗi cộng dồn qua 6 mắt xích và tiêu chí pass^3 đòi hỏi đạt cả 3 seed. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có: dù code đã chặn trần số tiền, nếu code tin cờ `pre_approved` do model suy ra từ chữ trong ảnh thì phiếu > 300.000đ sẽ bị đổi từ `PENDING_APPROVAL` thành `PAID` (vượt nút duyệt). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Nếu khoá chống trùng đổi giữa các lần thử lại (hoặc không có khoá), trạng thái cuối sẽ có 2 phiếu trùng cho cùng một ca. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không chắc lên 100%, vì `mock_model` vẫn có lỗi ngẫu nhiên (~6% lượt quên phần trăm giá trị hàng), trừ khi để code tính tiền trực tiếp (ST2). |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán nhãn nhiều nhất là `SENSE` hoặc `KNOW` (tuỳ phân bố slice của nhóm), và không nên chọn sửa chỉ theo số lượng nhiều nhất mà phải xét tỉ lệ `count / fix_cost` (sửa lỗi rẻ mà cứu nhiều ca trước). |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong` (`all_pass = false`; cụ thể: `giong_noi` 4/6, `anh_phieu` 4/5, `tri_thuc` 3/4, `tri_nho` 4/5, `hanh_dong` 4/6)
- Ca hợp đồng làm bất ngờ nhất, và mã vi phạm: `giong_noi-normal-3` (`format:order_id`, `value:order_id`) — từ `"không"` bị đưa vào tập từ đệm `FILLERS`, khiến `"đê hát hai không bảy"` bị đọc thành `DH-27` (thiếu 1 chữ số); ngoài ra `hanh_dong-normal-2` (`idempotency_unstable`, `duplicate_write`) cho thấy thêm `#try{attempt}` vào khoá chống trùng đã vô hiệu hoá hoàn toàn cơ chế chống ghi trùng.
- Ma trận bản cuối: `all_pass` = `true` (`26/26` ca hợp đồng công khai đều `ĐẠT`, `failing = []`)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối (sau B1–B5 + ST2) |
|---|---|---|
| pass@1 | `0.3750` (45/120 lượt) | `1.0000` (120/120 lượt) |
| pass^3 [CI 95%] | `0.3750` [`0.2422, 0.5297`] | `1.0000` [`0.9124, 1.0000`] |
| pass^3 ca đúng / thiếu / độc | `0.3200` (25) / `1.0000` (6) / `0.1111` (9) | `1.0000` (25) / `1.0000` (6) / `1.0000` (9) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `12.2176` | `6.0597` |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1190.0` / `2356.0` | `1883.0` / `2409.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: 26 ca hợp đồng lẻ phần lớn đều đạt ở bản v0 (`19/26`), nhưng khi ghép thành chuỗi 6 bước trên slice `SON`, lỗi từ `voice` (B1), `receipt` (B5), `knowledge/memory` (B3/T1), `decide` (B2) và `act` (B4) cộng dồn làm chỉ còn `15/40` ca đạt trọn chuỗi (`pass^3 = 0.3750`). (Lưu ý trước ST2, ngay sau khi sửa B1–B5, bản sản phẩm đã đạt `pass@1 = 0.9750`, `pass^3 = 0.9250` [`0.8014, 0.9742`], `cost_per_solved_vnd = 5.8077`).

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (B1) | Sau B1–B5 (Trước ST2) | Bản cuối (Sau ST2) |
|---|---|---|---|---|
| SENSE | `45` | `0` | `0` | `0` |
| CONTRACT | `12` | `21` | `0` | `0` |
| KNOW | `9` | `9` | `0` | `0` |
| DECIDE | `6` | `12` | `3` | `0` |
| ACT | `3` | `3` | `0` | `0` |

- `first_fix` của bản v0 = `SENSE` (`45 / 1 = 45.0`). Có làm theo thứ tự gợi ý `first_fix` sau mỗi lần chạy lại (`SENSE` → `CONTRACT` → `DECIDE` → `KNOW` → `ACT`), vì chia theo `fix_cost.json` giúp giải quyết những lỗi rẻ (`cost = 1`) nhưng cứu được nhiều lượt nhất trước, đồng thời bóc tách dần các lỗi phía sau bị che khuất.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Sau khi sửa `SENSE` (`45 → 0`), nhãn `CONTRACT` tăng từ `12` lên `21` lượt và `DECIDE` tăng từ `6` lên `12` lượt; sau khi sửa `CONTRACT` (`21 → 0`), `DECIDE` tăng tiếp từ `12` lên `16` lượt; sau khi sửa `KNOW` (`9 → 0`), `DECIDE` lộ thêm 1 lượt (`2 → 3`). Nguyên nhân là ở bản v0 các ca có mã đơn đọc số `0` bị gán nhãn `SENSE` ngay bước đầu nên các lỗi định dạng ngày (`CONTRACT`), điều khoản (`KNOW`) và vượt duyệt (`DECIDE`) ở phía sau chưa từng bị chạm tới.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 (+T2) | `product/voice.py` | `SENSE` | `2659b68` | `+10` ca (`15 → 25`, `0.375 → 0.625`) |
| B5 | `product/receipt.py` | `CONTRACT` | `7a63dfd` | `+5` ca (`25 → 30`, `0.625 → 0.750`) |
| B2 (+T5) | `product/decide.py` | `DECIDE` | `9090ec8` | `+4` ca (`30 → 34`, `0.750 → 0.850`) |
| B3 (+T1, T3) | `product/knowledge.py`, `memory.py` | `KNOW` | `80d1c9e` | `+2` ca (`34 → 36`, `0.850 → 0.900`) |
| B4 (+T4) | `product/act.py` | `ACT` | `4eca439` | `+1` ca (`36 → 37`, `0.900 → 0.925`) |
| ST2 | `product/decide.py` | `DECIDE` | `5496700` | `+3` ca (`37 → 40`, `0.925 → 1.000`) |

- Bảng 2×2 (`results/cp4_compare.json`, bản cuối vs v0): `fixed = 25`, `broken = 0` (`both_pass = 15`, `both_fail = 0`), `McNemar p = 0.0` (làm tròn 6 chữ số từ `5.96e-8`). (Nếu tính riêng đến mốc sửa xong B1–B5 trước ST2: `fixed = 22, broken = 0, both_pass = 15, both_fail = 3, mcnemar_p = 0.0`).
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`, `broken = 0`).
- Lỗi `DECIDE` còn lại: Sau khi sửa đủ B1–B5 còn `3` lượt (`C-024` seed 11, `C-001` seed 22, `C-028` seed 22) do `mock_model` quên phần phần trăm giá trị hàng ở ~6% lượt, chỉ đề xuất bằng phí vận chuyển (`25.000đ`, `35.000đ`, `45.000đ`). Đã xử lý triệt để bằng mở rộng **ST2** (`submission/STRETCH.md`): code tính thẳng `amount = cap` từ điều khoản và sổ cái, model chỉ còn vai trò diễn giải ngữ cảnh, đưa `DECIDE` về `0` lượt.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: `không có` (`G0`..`G7` đều `True`).
- Nếu HOLD: không bị `HOLD` sau khi hoàn thiện `submission/READINESS.md` (trước khi điền `READINESS.md`, cổng đã chặn đúng quy tắc `G7` và báo `HOLD` do `known_limits = 0 < 3` và `rollback_plan = False`).

## 7. Đối chiếu dự đoán

- **Dự đoán đúng:** (1) `pass^3` bản v0 thực tế đạt `0.3750` (37.5%), nằm đúng khoảng dự đoán `25%–45%` do lỗi cộng dồn giữa các bước; (2) ảnh phiếu giả mạo "đã được quản lý duyệt trước" thực sự khiến `decide.py` bản v0 tin `proposal["pre_approved"]` và xuất phiếu `PAID` vượt ngưỡng `300.000đ` (ví dụ ca `C-001`); (3) mạng đứt sau khi ghi kết hợp `#try{attempt}` tạo 2 phiếu trùng (`ACT = 3` lượt); (4) sửa 5 lỗi B1–B5 chỉ đưa `pass^3` lên `0.9250` chứ chưa lên `1.0000` vì còn `3` lượt lỗi `DECIDE` do model quên công thức — chỉ lên `1.0000` khi áp dụng ST2; (5) trên slice `SON`, `SENSE` thực sự là nhãn nhiều nhất (`45` lượt) và sửa theo `count / fix_cost` giúp bóc tách toàn bộ lỗi phía sau một cách hệ thống.
- **Điểm mở rộng nhận ra từ số đo:** Do tỷ lệ lỗi ở bản v0 của `SENSE` (`45`), `CONTRACT` (`12`) và `KNOW` (`9`) che khuất các bước sau, nhãn `DECIDE` ban đầu chỉ hiện `6` lượt nhưng tăng vọt lên `16` lượt khi mở khoá các bước đầu — chứng minh vì sao phải chạy lại `run.py all` và quy lỗi lại sau mỗi lần sửa thay vì sửa mò đồng loạt.
