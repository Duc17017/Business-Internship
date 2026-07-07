# Sơ đồ BPMN/Swimlane - Đề tài 1: Quản lý khách hàng + Công việc + HRM

File này chứa mô tả luồng nghiệp vụ end-to-end bằng PlantUML (BPMN-style + Swimlane).

## Sơ đồ tổng quan (text)

```
+----------------+   +-----------------+   +-----------------+   +----------------+
|  HR (Nhân sự)  |   | NV Kinh doanh   |   |  Hệ thống Odoo  |   |  Khách hàng    |
+----------------+   +-----------------+   +-----------------+   +----------------+
        |                     |                     |                     |
        | Tạo NV mới          |                     |                     |
        |-------------------->|                     |                     |
        |                     | Gán NV vào PB       |                     |
        |                     | (Phòng KD)          |                     |
        |                     |-------------------->|                     |
        |                     |                     | Lưu HRM             |
        |                     |                     | (don_vi, chuc_vu)   |
        |                     |                     |-----+               |
        |                     |                     |     |               |
        |                     |                     |<----+               |
        |                     |                     |                     |
        |                     | Thêm KH mới         |                     |
        |                     |-------------------->|                     |
        |                     |                     | Chọn NV từ HRM     |
        |                     |                     | (employee_id)       |
        |                     |                     |-----+               |
        |                     |                     |     |               |
        |                     |                     |<----+               |
        |                     |                     | State KH = "new"    |
        |                     |                     |-----+               |
        |                     |                     |     |               |
        |                     |                     |<----+               |
        |                     |                     |                     |
        |                     | Ghi tương tác       |                     |
        |                     | (gọi/email/báo giá) |                     |
        |                     |-------------------->|                     |
        |                     |                     | [MỨC 2 - Trigger 1]|
        |                     |                     | Nếu cần theo dõi:   |
        |                     |                     | TỰ ĐỘNG tạo task   |
        |                     |                     | (Mức ưu tiên, NV,   |
        |                     |                     | deadline = +2 ngày) |
        |                     |                     | KH state->"care"    |
        |                     |                     |-----+               |
        |                     |                     |     |               |
        |                     |                     |<----+               |
        |                     |                     |                     |
        |                     |                     | [MỨC 3 - Cron]     |
        |                     |                     | Mỗi ngày:          |
        |                     |                     | - Quét task overdue |
        |                     |                     | - Gửi Telegram nhắc |
        |                     |                     |-----+               |
        |                     |                     |     |               |
        |                     |                     |<----+               |
        |                     |                     |                     |
        |                     | Bắt đầu xử lý task  |                     |
        |                     |-------------------->|                     |
        |                     |                     | State -> "doing"    |
        |                     |                     |-----+               |
        |                     |                     |     |               |
        |                     |                     |<----+               |
        |                     |                     |                     |
        |                     |                     |                     |
        |                     | Hoàn thành task     |                     |
        |                     |-------------------->|                     |
        |                     |                     | [MỨC 2 - Trigger 2]|
        |                     |                     | Nếu tất cả task    |
        |                     |                     | done -> KH state    |
        |                     |                     | = "contracted"      |
        |                     |                     |-----+               |
        |                     |                     |     |               |
        |                     |                     |<----+               |
        |                     |                     |                     |
        |                     |                     | [MỨC 3 - AI]       |
        |                     | Hỏi AI dashboard    |                     |
        |                     |-------------------->|                     |
        |                     |                     | Trả lời dựa trên   |
        |                     |                     | dữ liệu thực tế DB |
        |                     |                     | (rule-based hoặc    |
        |                     |                     |  OpenAI nếu cấu hình)|
        |                     |                     |-----+               |
        |                     |                     |     |               |
        |                     |                     |<----+               |
        |                     |                     |                     |
```

## Source PlantUML (file `DeTai1_BPMN.plantuml`)

```plantuml
@startuml DeTai1_BPMN
title Đề tài 1: Quản lý Khách hàng + Công việc + HRM
|HR (Nhân sự)|
start
:Tạo nhân viên mới;
:Gán phòng ban, chức vụ;
:Lưu HRM (nhan_vien, don_vi, chuc_vu);
|NV Kinh doanh|
:Thêm khách hàng mới;
:Chọn nhân viên phụ trách từ HRM;
|Hệ thống Odoo|
:Lưu qlkh.customer (state=new);
:NV ghi tương tác (gọi/email/báo giá/hẹn);
if (Cần tạo task theo dõi?) then (Có)
  :**[MỨC 2 - Trigger 1]**\nTự động tạo qlkh.task;
  :Deadline = today + 2 ngày;
  :Cập nhật KH state = care;
else (Không)
endif
:NV xử lý công việc;
:Bấm "Bắt đầu" (state=doing);
if (Hoàn thành?) then (Done)
  :**[MỨC 2 - Trigger 2]**\nKiểm tra các task còn lại của KH;
  if (Tất cả task done?) then (Có)
    :KH state = contracted;
  else (Không)
  endif
elseif (Quá hạn?) then (Có)
  :**[MỨC 3 - Cron mỗi ngày]**\nstate = overdue;
  :Gửi Telegram nhắc quá hạn;
elseif (Hủy?) then (Có)
  :state = cancel;
endif
:NV mở AI Dashboard;
:Đặt câu hỏi cho AI;
|Hệ thống Odoo|
:Thu thập dữ liệu HRM + QLKH;
:Rule-based hoặc gọi OpenAI;
:Trả lời dựa trên dữ liệu thực tế;
|NV Kinh doanh|
:Đưa ra quyết định tiếp theo;
stop
@enduml
```

## Các bước chính (8-15 bước theo PDF yêu cầu)

1. HR tạo nhân viên mới trong module `nhan_su` (gán phòng ban, chức vụ, trạng thái)
2. NV Kinh doanh tạo khách hàng mới trong `qlkh.customer` (chọn NV phụ trách từ HRM)
3. Hệ thống lưu KH ở trạng thái "Mới"
4. NV ghi nhận tương tác với KH (gọi/email/báo giá/lịch hẹn) trong `qlkh.interaction`
5. **[MỨC 2 - Trigger 1]**: Nếu tương tác đánh dấu "Cần theo dõi", hệ thống tự động tạo `qlkh.task` (deadline +2 ngày) và chuyển KH sang "Đang chăm sóc"
6. NV bắt đầu xử lý task (Bấm "Bắt đầu" → state=doing)
7. **[MỨC 3 - Cron]**: Mỗi ngày hệ thống quét task quá hạn, cập nhật state=overdue, gửi Telegram nhắc việc
8. NV hoàn thành task (Bấm "Hoàn thành")
9. **[MỨC 2 - Trigger 2]**: Nếu tất cả task của KH đã done, tự động cập nhật KH sang trạng thái "Đã ký hợp đồng"
10. **[MỨC 3 - AI]**: NV mở AI Dashboard, đặt câu hỏi: "Có bao nhiêu task quá hạn?", "Tóm tắt hệ thống"...
11. AI service thu thập dữ liệu từ HRM + QLKH, trả lời dựa trên dữ liệu thực tế
12. NV ra quyết định tiếp theo dựa trên câu trả lời của AI

## Trigger tự động hóa (Mức 2)

| Trigger | Điều kiện | Hành động |
|---|---|---|
| Tạo tương tác KH | `need_follow_up=True` | Tự tạo task, deadline +2 ngày, chuyển KH → care |
| Tạo task mới | KH state=new | Chuyển KH → care |
| Task state=done | Tất cả task của KH done | KH state → contracted |
| Cron hằng ngày | `deadline < today AND state in (new,doing)` | state=overdue, gửi Telegram |
| Cron hằng ngày | `deadline in (today+1, today+2) AND state in (new,doing)` | Gửi Telegram nhắc trước |

## Tích hợp AI/API (Mức 3)

| Tích hợp | Endpoint/Trigger | Input | Output |
|---|---|---|---|
| AI service | `GET /qlkh/ai/summary` | (không) | JSON tổng quan |
| AI service | `POST /qlkh/ai/ask` | Câu hỏi tiếng Việt | Câu trả lời dựa trên DB |
| Telegram Bot | `POST /qlkh/telegram/test` | chat_id, text | Trạng thái gửi |
| Telegram API | Cron hằng ngày | task overdue/sắp deadline | Tin nhắn tới NV |
| OpenAI (tùy chọn) | `qlkh.openai_api_key` ICP | Câu hỏi + context DB | Câu trả lời LLM |
