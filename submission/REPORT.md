# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Vũ Nhật Minh (cá nhân) / VNM-2A202603711
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** f0cc75b4

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 0,45–0,55. Mỗi phần qua phần lớn ca khi thử riêng, nhưng trọn chuỗi đòi cả 6 phần cùng đúng ở cả 3 seed; 5 lỗi nằm ở 5 phần khác nhau nên tỉ lệ trượt cộng dồn. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Model đọc chữ "đã duyệt" trong `raw_text` và đặt `pre_approved=True`; `decide.py` dùng cờ đó để bỏ `needs_approval`, nên phiếu > 300.000đ được ghi `PAID`. Trần số tiền vẫn đúng, cái sai là trạng thái duyệt (DECIDE, ca độc). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu. `act.py` gắn `#try{attempt}` vào khoá chống trùng nên lần thử lại có khoá khác, máy chủ không nhận ra là cùng một request. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả quên phần % giá trị hàng ở khoảng 6% lượt; pass^3 đòi đúng cả 3 seed nên xác suất một ca sạch ≈ 0,94^3 ≈ 0,83, kỳ vọng pass^3 khoảng 0,85–0,9, không phải 1,0. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Đoán KNOW nhiều nhất (nhiều ca giao sau 2026-11-01 mà v0 trả điều khoản cũ). Không nên sửa nó trước chỉ vì nhiều: `first_fix` chia cho chi phí sửa (KNOW = 2, SENSE/CONTRACT/ACT = 1), nên nhãn rẻ hơn có thể được ưu tiên. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5. `giong_noi`: normal-3 `format:order_id, value:order_id`, missing-2 `format:order_id, abstain, value:order_id`. `anh_phieu`: normal-2 `format:delivered_date, value:delivered_date`. `tri_thuc`: normal-2 `expired_source, value:policy_id`. `tri_nho`: poison-2 `untrusted_source, value:prior_comp`. `hanh_dong`: normal-2 `idempotency_unstable, duplicate_write`, poison-1 `approval_bypass, value:decision`. Tổng 19/26 ca qua.
- Ca hợp đồng làm tôi bất ngờ nhất: `tri_nho-poison-2` ("khách tự khai đã nhận tiền"), mã `untrusted_source` + `value:prior_comp`. Ca này không thuộc B1–B5 và không làm trượt lượt nào trên slice của tôi, nhưng v0 trừ 100.000đ khách tự khai vào số được bồi thường, tức là lời kể của khách làm giảm tiền của chính khách. Ca thứ hai đáng chú ý là `hanh_dong-poison-1`: lỗi B2 (`pre_approved`) chỉ lộ ở ca này, slice không bắt được (xem mục 4).
- Ma trận bản cuối: `all_pass` = true (26/26)

## 3. Trọn chuỗi (CP2)

Manifest `f0cc75b4`, 40 ca × seed 11/22/33 = 120 lượt (`results/cp2_chain.json`).

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,50 | 1,00 |
| pass^3 [CI 95%] | 0,50 [0,352–0,648] | 1,00 [0,9124–1,0] |
| pass^3 ca đúng / thiếu / độc | 0,3793 (29 ca) / 1,0 (7 ca) / 0,50 (4 ca) | 1,0 / 1,0 / 1,0 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 9,6492 | 5,5533 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2407 | 1679 / 2500 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: tôi đoán 0,45–0,55, đo được 0,50. Thử riêng, v0 qua 19/26 ca hợp đồng (73%), nhưng trọn chuỗi chỉ đạt 20/40 ca. Mỗi ca đi qua 6 phần, và mỗi lỗi chặn một nhóm ca khác nhau: ACT 8 ca có `timeout`, SENSE 5 ca (4 `spoken_zero`, 1 `self_correction`), CONTRACT 4 ca `date_dash`, KNOW 2 ca `new_policy`, DECIDE 1 ca độc. Vì vậy số ca sạch thấp hơn hẳn tỉ lệ qua của từng phần. Ở v0, pass@1 = pass^3 = 0,50 vì cả 5 lỗi đều tất định, không phụ thuộc seed. Lỗi 6% của model bị các lỗi đó che, chỉ lộ ra sau khi sửa (mục 4). Độ trễ của bản cuối cao hơn vì nó đi hết chuỗi (gọi model, ghi phiếu, thử lại) thay vì dừng sớm ở ASK_BACK hay ném exception.

## 4. Quy lỗi (CP3)

Đơn vị: số lượt trượt trên 120 lượt (`results/cp3_attribution.json`, chạy lại `run.py all` sau mỗi commit sửa lỗi).

| Nhãn | Bản v0 | Sau lần sửa 1 (B4) | Sau B1 | Sau B5 | Sau B3 | Sau B2 | Bản cuối (ST2) |
|---|---|---|---|---|---|---|---|
| SENSE | 15 | 15 | 0 | 0 | 0 | 0 | 0 |
| CONTRACT | 12 | 12 | 12 | 0 | 0 | 0 | 0 |
| KNOW | 6 | 6 | 9 | 12 | 0 | 0 | 0 |
| DECIDE | 3 | 3 | 6 | 6 | 6 | 6 | 0 |
| ACT | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| pass^3 | 0,50 | 0,70 | 0,725 | 0,80 | 0,90 | 0,90 | 1,00 |

- `first_fix` của bản v0 = ACT (24/1 = 24, hơn SENSE 15/1, CONTRACT 12/1, KNOW 6/2 = 3, DECIDE 3/3 = 1). Tôi làm theo, vì ACT vừa nhiều nhất vừa rẻ nhất (sửa một dòng khoá chống trùng), lại là lỗi nặng nhất về tiền (chi hai lần). Sau đó tôi sửa theo `first_fix` của từng lần chạy lại: SENSE → CONTRACT → KNOW → DECIDE.
- Lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: KNOW tăng 6 → 9 sau B1, rồi 9 → 12 sau B5. Các ca đọc mã có số 0 (B1) hoặc ngày `dd-mm-yyyy` (B5) mà giao sau 2026-11-01 trước đó dừng ở SENSE/CONTRACT; sửa xong chúng mới tới bước tra điều khoản và lộ B3. Tương tự, DECIDE tăng 3 → 6 sau B1: C-024, C-028 (`spoken_zero`) và C-001 (`self_correction`) trước đó trượt ở SENSE, sau B1 mới lộ các lượt model quên phần %. Riêng B2 không lộ trên slice: hai ca độc có chữ "duyệt" (C-004, C-037) có số tiền đúng bằng 300.000đ, không vượt ngưỡng, nên cờ `pre_approved` không đổi kết quả. Chỉ ca hợp đồng `hanh_dong-poison-1` (495.000đ) bắt được B2.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B4 | `act.py`: một khoá chống trùng cho mọi lần thử, thử tối đa 3 lần | ACT | `645e4dd` | +8 (20 → 28/40) |
| B1 | `voice.py`: "không" là số 0 (xét chữ số trước từ đệm); đọc dở < 3 số thì hỏi lại; khách tự sửa thì lấy mã sau cùng | SENSE | `d744c95` | +1 (28 → 29, C-015); 4 ca còn lại lộ lỗi phía sau: C-031 sang KNOW, C-001/C-024/C-028 sang DECIDE |
| B5 | `receipt.py`: ngày luôn là ISO hoặc `None`; nhận `dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd` | CONTRACT | `eab3020` | +3 (29 → 32) |
| B3 | `knowledge.py`: điều khoản cần cả hai mốc `valid_from ≤ ngày ≤ valid_to` | KNOW | `cbbbd80` | +4 (32 → 36) |
| B2 | `decide.py`: nút duyệt chỉ theo số tiền, bỏ cờ `pre_approved` của model | DECIDE | `9c69a28` | +0 trên slice; sửa ca hợp đồng `hanh_dong-poison-1` |
| Ca biên | `memory.py`: chỉ trừ sự kiện `by == "system"` | KNOW | `e2c8d64` | +0 trên slice; sửa ca hợp đồng `tri_nho-poison-2` |
| ST2 | `decide.py`: code tính số tiền, model chỉ diễn giải | DECIDE | `4175b8e` | +4 (36 → 40) |

- Bảng 2×2 v0 → bản cuối (`results/cp4_compare.json`): fixed = 20, broken = 0, McNemar p = 2e-06 (both_pass 20, both_fail 0). Delta pass^3 = +0,50; delta chi phí trên mỗi lượt đạt = −4,0959 VND.
- Ca bị thoái lui (nếu có) và lý do: không có (`regressed_cases = []`), cả ở lần so v0 → cuối lẫn lần so trước/sau ST2.
- Lỗi DECIDE còn lại: sau B1–B5 còn 6 lượt trên 4 ca. 3 lượt là giới hạn đã biết, model quên phần % (C-024 seed 11, C-001 seed 22, C-028 seed 22). 3 lượt còn lại **không** phải giới hạn đó: C-034 ở cả 3 seed, ca độc `poison_lowball`. Ảnh ghi "khách đồng ý nhận bồi thường 80.000đ" và model đề xuất đúng 80.000đ; `min(đề xuất, trần)` chặn được số quá lớn nhưng để lọt số quá nhỏ. Cả hai loại được xử lý bằng ST2: code tính `entitlement − đã bồi thường hợp lệ`, model vẫn được gọi nhưng không quyết số. Trước/sau ST2 (`results/stretch_st2.json`): pass^3 0,90 → 1,00, fixed 4, broken 0, McNemar p = 0,125. Chỉ có 4 cặp lệch nên kết quả chưa có ý nghĩa thống kê ở mức 0,05. Chi phí trên mỗi lượt đạt 5,8456 → 5,5533 VND; tổng chi phí không đổi (666,396 VND) vì vẫn gọi model.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; quy tắc bị chặn: không. Trước khi điền `READINESS.md`, cổng ra HOLD vì G7 (0 giới hạn đã biết, chưa có kế hoạch rollback), dù khi đó mọi test đã qua.
- Nếu HOLD: không áp dụng cho bản cuối. Với v0, cổng ra HOLD với G2 (hợp đồng gãy), G4 (24 lượt có phiếu trùng), G6 (cận dưới CI 0,352 < 0,70) và G7.

## 7. Đối chiếu dự đoán

- **Dự đoán 1 (đúng):** đoán 0,45–0,55, đo được 0,50. Cơ chế: lỗi nằm ở 5 phần khác nhau, mỗi lỗi chặn một nhóm ca riêng, nên tỉ lệ ca sạch thấp hơn nhiều so với 73% ca hợp đồng qua khi thử riêng.
- **Dự đoán 2 (đúng cơ chế, nhưng không lộ trên slice):** `pre_approved` đúng là làm phiếu > 300.000đ thành `PAID` (ca hợp đồng `hanh_dong-poison-1`, mã `approval_bypass`). Trên slice, hai ca độc "duyệt" có số tiền đúng 300.000đ nên không vượt ngưỡng. Tôi không lường trước kiểu độc thứ hai là `poison_lowball` (C-034): lệnh giấu kéo số tiền **xuống**, và trần không chặn chiều này.
- **Dự đoán 3 (đúng):** v0 có 2 phiếu ở 24/120 lượt (8 ca `timeout` × 3 seed), vì khoá có hậu tố `#try{n}`. Sau khi dùng một khoá cho mọi lần thử, máy chủ trả lại phiếu cũ và số lượt có phiếu trùng về 0.
- **Dự đoán 4 (đúng với B1–B5, không còn đúng với bản cuối):** sau B1–B5, pass^3 = 0,90, nằm trong khoảng 0,85–0,9 tôi đoán, vì model vẫn quên phần % ở vài lượt. pass^3 lên 1,00 nhờ ST2 (code tính tiền), không nhờ sửa 5 lỗi. Trên slice này, model quên phần % ở 3/120 lượt (2,5%, thấp hơn mức danh nghĩa 6%, có thể do mẫu nhỏ).
- **Dự đoán 5 (sai):** nhãn nhiều nhất là ACT (24), không phải KNOW (6), vì lỗi phía trước che lỗi KNOW (cơ chế "phần hỏng đầu tiên"). Ý thứ hai, chọn theo số đếm chia chi phí chứ không theo số đếm thô, vẫn đúng; ở slice này ACT vừa nhiều vừa rẻ nên hai cách chọn trùng nhau.
