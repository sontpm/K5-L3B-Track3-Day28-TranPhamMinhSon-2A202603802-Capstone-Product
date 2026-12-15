# Thành viên và phân công · Day 28 Track 3

- Tên nhóm: SON (làm cá nhân · Trần Phạm Minh Sơn)
- Mã nhóm (ghi giống hệt trong `TEAM.txt`): SON

> **Lưu ý làm cá nhân:** Trần Phạm Minh Sơn (MSHV đầy đủ trên LMS: `2A202603802`, phần chữ số: `03802`, chữ số cuối `2`) thực hiện độc lập toàn bộ các vai P1–P5. Bảng dưới đây tách thành 3 dòng vai trò để đáp ứng kiểm tra tự động của `run.py check CP0` / `submit-check` (`>= 3` dòng vai trò) và ánh xạ về cùng một tệp `submission/INDIVIDUAL/03802.md`.

| Họ và tên | MSHV | Vai | Phần việc |
| --- | --- | --- | --- |
| Trần Phạm Minh Sơn (MSHV đầy đủ: 2A202603802) | 03802 | P1 (kiêm P3) | Hợp đồng (CP1) & Quy lỗi (CP3) |
| Trần Phạm Minh Sơn | 03802 | P2 | Đo trọn chuỗi (CP2) & So có cặp (CP4) |
| Trần Phạm Minh Sơn | 03802 | P4 (kiêm P5) | Sửa sản phẩm B1–B5 (CP4), Cổng & Hồ sơ (CP5–CP6) |

| Mã | Vai | Dẫn chặng | Việc chính |
| --- | --- | --- | --- |
| P1 | Trưởng hợp đồng | CP1 (15–55′) | `starter/contracts.py`; mỗi ranh giới có ca đúng, thiếu, độc |
| P2 | Trưởng đo | CP2, CP4 so cặp | `starter/full_chain.py`, `starter/compare.py`; mọi số có k, n, CI |
| P3 | Trưởng quy lỗi | CP3 (90–125′) | `starter/attribution.py`; bảng nhãn trước/sau, lý do chọn chỗ sửa |
| P4 | Trưởng sửa sản phẩm | CP4 (125–170′) | `product/*.py`; mỗi lỗi một commit, chạy lại `all` sau mỗi lỗi |
| P5 | Trưởng hồ sơ và demo, điều phối | CP0, CP5, CP6 | `starter/readiness.py`, `READINESS.md`, `DEMO_SCRIPT.md`; giữ giờ và tag |

Nhóm 4 người: P2 kiêm P5. Nhóm 3 người: P1 kiêm P3, P2 kiêm P5. Ở CP4, cả nhóm cùng đọc bảng quy lỗi; P4 sửa, một người khác đọc lại diff trước khi commit.

Điền tệp này trước phút 15. Cột MSHV chỉ ghi chữ số: `submit-check` dùng nó để tìm `submission/INDIVIDUAL/<MSHV>.md` của từng người, và chữ số cuối chọn lát cắt phân tích cá nhân.
