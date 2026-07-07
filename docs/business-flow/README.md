# Business Flow Diagrams

Mỗi nhóm vẽ 1 file duy nhất theo quy cách:
`NhomXX_BusinessFlow_TenDeTai.pdf` hoặc `.png/.jpg`.

## Đề tài đã chọn
_(Tên nhóm điền vào đây)_

## Luồng chính (happy path, 8-15 bước)

_(Mô tả văn bản tóm tắt luồng — xem README.md mục 5 để có gợi ý BPMN)_

### Actor tham gia
- Nhân viên (KD / Kế toán / Chuyên viên)
- Quản lý / Trưởng phòng
- HR
- Kế toán
- Hệ thống (cron, automation)

### Module tham gia
1. **HRM (`nhan_su`)**: dữ liệu gốc về nhân viên, phòng ban, chức vụ.
2. **Module nghiệp vụ 1** (QLKH / QLCC / QLVB).
3. **Module nghiệp vụ 2** (QLKH / QLCC / QLVB).

### Điểm tích hợp dữ liệu
- Mọi NV đều lấy từ `nhan_vien` (không nhập tay)
- Khách hàng / Phiếu lương / Văn bản → có `nhan_vien_id` (Many2one)

### Trigger Mức 2 (nếu có)
- _(VD: "Chốt công tháng", "Tạo task báo giá", "AI Tóm tắt")_

### AI / API Mức 3 (nếu có)
- _(VD: "AI tóm tắt văn bản" → input: text → output: 3 câu)_

---

**Lưu ý khi vẽ**: dùng công cụ BPMN (Bizagi, Camunda, draw.io) hoặc
swimlane (Visio, Lucidchart). Xuất ra PDF/PNG và commit file vào thư mục này.