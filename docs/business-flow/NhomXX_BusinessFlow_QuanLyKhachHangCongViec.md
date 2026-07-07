# Luồng nghiệp vụ End-to-End
## Đề tài 1: Quản lý khách hàng + Quản lý công việc

### 1. Actor tham gia
- HR/Nhân sự
- Nhân viên kinh doanh
- Trưởng phòng kinh doanh
- Hệ thống Odoo

### 2. Module tham gia
- Quản lý nhân sự
- Quản lý khách hàng
- Quản lý công việc

### 3. Luồng nghiệp vụ chính

1. HR tạo hồ sơ nhân viên trong module Quản lý nhân sự.
2. Nhân viên kinh doanh đăng nhập hệ thống.
3. Nhân viên tạo thông tin khách hàng mới.
4. Hệ thống gán nhân viên phụ trách khách hàng dựa trên dữ liệu nhân sự.
5. Nhân viên ghi nhận tương tác với khách hàng như gọi điện, gửi email, gửi báo giá hoặc đặt lịch hẹn.
6. Nếu tương tác cần xử lý tiếp, hệ thống tự động tạo công việc mới.
7. Công việc được giao cho nhân viên phụ trách.
8. Nhân viên cập nhật trạng thái công việc: mới tạo, đang xử lý, hoàn thành, hủy.
9. Trưởng phòng theo dõi tiến độ xử lý công việc.
10. Khi công việc hoàn thành, hệ thống lưu kết quả vào lịch sử chăm sóc khách hàng.

### 4. Điểm tích hợp với HRM
Dữ liệu nhân viên trong module Quản lý nhân sự là dữ liệu gốc. Module khách hàng và module công việc không nhập lại nhân viên thủ công mà lấy nhân viên từ module nhân sự để gán người phụ trách khách hàng và người xử lý công việc.

### 5. Trigger tự động hóa
Khi nhân viên tạo tương tác khách hàng và tích chọn "Cần tạo công việc tiếp theo", hệ thống tự động sinh một công việc mới.

Ví dụ:
- Gửi báo giá → tự động tạo công việc "Theo dõi phản hồi báo giá".
- Lịch hẹn → tự động tạo công việc "Chuẩn bị gặp khách hàng".
- Gọi điện → tự động tạo công việc "Gọi lại cho khách hàng".

### 6. Ghi chú
Luồng này mô tả happy path chính của đề tài Quản lý khách hàng + Quản lý công việc tích hợp với Quản lý nhân sự.
