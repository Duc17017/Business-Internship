# Bài tập lớn - Đề tài 1: Quản lý Khách hàng + Công việc + HRM

> **Môn học:** Thực tập doanh nghiệp (HTTT)
> **Hệ thống:** Odoo 15 + Python + PostgreSQL
> **Mức độ hoàn thiện:** Mức 1 + Mức 2 + Mức 3 (đầy đủ)

## 📋 1. Giới thiệu đề tài

Đề tài 1: **Quản trị hoạt động bán hàng - Mọi tương tác với khách hàng (gọi điện, gửi báo giá, lịch hẹn) được chuyển hóa thành các đầu việc cụ thể**.

Hệ thống gồm **3 module**:
- **HRM** (`nhan_su`): Quản lý nhân viên, phòng ban, chức vụ - dữ liệu gốc.
- **Quản lý khách hàng** (`qlkh.customer`): Lưu thông tin khách hàng, lịch sử tương tác.
- **Quản lý công việc** (`qlkh.task`): Công việc chăm sóc khách hàng, tự động tạo từ tương tác.

## 🎯 2. Cấp độ triển khai (theo file PDF hướng dẫn)

### Mức 1 - Cơ bản (Đạt yêu cầu)

- ✅ Đủ 3 module: HRM + Khách hàng + Công việc
- ✅ Quan hệ dữ liệu Many2one: KH → NV (HRM), Task → KH, Task → NV
- ✅ HRM là dữ liệu gốc; KH chọn NV từ HRM, không nhập thủ công
- ✅ Form/Tree/Kanban view + Search + Filter + Group by
- ✅ Sequence mã KH (KH00001), mã CV (CV00001)
- ✅ Dữ liệu mẫu: 7 NV + 4 phòng ban + 5 chức vụ, 8 KH, 11 task, 6 tương tác

### Mức 2 - Nâng cao (Điểm khá - Tự động hóa quy trình)

- ✅ **Trigger 1**: Tạo tương tác KH với `need_follow_up=True` → tự động tạo `qlkh.task` với deadline +2 ngày + chuyển KH → `care`
- ✅ **Trigger 2**: Tạo task mới → nếu KH ở state `new` thì tự chuyển → `care`
- ✅ **Trigger 3**: Task `done` → nếu tất cả task của KH done → tự cập nhật KH → `contracted`
- ✅ **Cron hằng ngày** (`check_overdue_tasks`): quét task quá hạn, cập nhật state=`overdue`
- ✅ **Cron hằng ngày** (`send_soon_due_reminders`): nhắc task sắp đến hạn (1-2 ngày)
- ✅ **Button trên form**: "Đang chăm sóc", "Tiềm năng", "Đã ký HĐ", "Ngừng CS"
- ✅ **Luồng HRM → QLKH → Task**: HR tạo NV trong `nhan_su` → NV kinh doanh tạo KH chọn NV từ HRM → tạo tương tác → tự sinh task → hoàn thành task → KH chuyển trạng thái

### Mức 3 - Xuất sắc (Điểm giỏi - AI / External API)

#### 🤖 AI service - "AI hiểu toàn bộ hệ thống"

- ✅ **Endpoint `GET /qlkh/ai/summary`**: trả về JSON tổng quan (tổng NV, KH, task, overdue, top NV, task quá hạn)
- ✅ **Endpoint `POST /qlkh/ai/ask`**: nhận câu hỏi tiếng Việt, trả lời dựa trên dữ liệu thực tế
- ✅ **Endpoint `GET /qlkh/ai/dashboard`**: trang HTML dashboard đẹp với biểu đồ + form hỏi AI
- ✅ **Rule-based fallback** cho các intent: tóm tắt, task quá hạn, nhân viên, khách hàng, công việc
- ✅ **OpenAI tích hợp tùy chọn**: nếu cấu hình `qlkh.openai_api_key` trong System Parameters, AI sẽ gọi GPT-3.5/4 để trả lời thông minh hơn với context từ DB

#### 📱 Telegram Bot - External API

- ✅ **Service `qlkh.telegram`**: gọi `https://api.telegram.org/bot<TOKEN>/sendMessage`
- ✅ **Cron gửi nhắc việc** cho task quá hạn/sắp đến hạn tới NV qua Telegram
- ✅ **Trường `telegram_chat_id` trên NV** (HRM): mỗi NV có thể đăng ký nhận thông báo
- ✅ **Endpoint test `POST /qlkh/telegram/test`**: test gửi tin nhắn bất kỳ
- ✅ **Endpoint status `GET /qlkh/telegram/status`**: kiểm tra cấu hình bot

## 🛠 3. Cấu trúc module

```
addons/
├── nhan_su/                          # Module 1: HRM (dữ liệu gốc)
│   ├── __manifest__.py
│   ├── models/
│   │   ├── nhan_vien.py              # Nhân viên + chức vụ + đơn vị + trạng thái
│   │   ├── don_vi.py                 # Phòng ban
│   │   ├── chuc_vu.py                # Chức vụ
│   │   └── lich_su_cong_tac.py       # Lịch sử công tác
│   ├── views/
│   ├── security/ir.model.access.csv
│   └── demo/demo.xml                 # 7 NV, 4 PB, 5 CV
│
└── quan_ly_khach_hang_cong_viec/      # Module 2: QL Khách hàng + Công việc
    ├── __manifest__.py
    ├── models/
    │   ├── customer.py                # qlkh.customer
    │   ├── interaction.py             # qlkh.interaction (Mức 2 trigger)
    │   ├── task.py                    # qlkh.task (cron, Mức 2, Mức 3)
    │   ├── telegram_service.py        # qlkh.telegram (abstract, Mức 3)
    │   └── ai_service.py              # qlkh.ai (abstract, Mức 3)
    ├── controllers/
    │   ├── ai_controller.py           # /qlkh/ai/* endpoints
    │   └── telegram_controller.py     # /qlkh/telegram/* endpoints
    ├── views/
    │   ├── customer_views.xml
    │   ├── interaction_views.xml
    │   ├── task_views.xml
    │   ├── menu_views.xml
    │   └── ai_dashboard_template.xml
    ├── data/cron_data.xml             # 2 cron jobs
    ├── security/ir.model.access.csv
    └── demo/demo.xml                  # 8 KH, 11 task, 6 tương tác

docs/
└── business-flow/
    ├── NhomXX_BusinessFlow_DeTai1.md  # Mô tả luồng nghiệp vụ
    ├── NhomXX_BusinessFlow_DeTai1.pdf # File PDF
    └── DeTai1_BPMN.plantuml           # Source PlantUML
```

## 🚀 4. Hướng dẫn cài đặt

### 4.1. Cài đặt Odoo 15 (tham khảo `README.md` ở root)

```bash
git clone https://github.com/FIT-DNU/Business-Internship.git
cd Business-Internship
sudo apt-get install libxml2-dev libxslt-dev libldap2-dev libsasl2-dev libssl-dev python3.10-distutils python3.10-dev libpq-dev
python3.10 -m venv ./venv
source venv/bin/activate
pip3 install -r requirements.txt
sudo docker-compose up -d
```

### 4.2. Cấu hình `odoo.conf`

```ini
[options]
addons_path = addons
db_host = localhost
db_password = odoo
db_user = odoo
db_port = 5431
xmlrpc_port = 8069
```

### 4.3. Cài đặt các module

Khởi động Odoo và cài đặt các module theo thứ tự:

```bash
python3 odoo-bin -c odoo.conf -d <tên_db> -i nhan_su,quan_ly_khach_hang_cong_viec
```

Hoặc qua giao diện web `http://localhost:8069/`:

1. Đăng nhập với tài khoản admin
2. Vào **Apps** → bỏ filter "Apps" → tìm "nhan_su" → **Install**
3. Tương tự cài "Quản lý khách hàng và công việc"
4. (Tùy chọn) Load dữ liệu mẫu bằng cách thêm `--load-demo` hoặc cài qua UI có tick "Load demonstration data"

### 4.4. Cấu hình Telegram Bot (Mức 3)

1. Tạo bot với [@BotFather](https://t.me/BotFather) trên Telegram, lấy **bot_token**
2. Mỗi nhân viên start bot và lấy **chat_id** của họ (dùng [@userinfobot](https://t.me/userinfobot))
3. Cập nhật `telegram_chat_id` cho từng nhân viên trong module **HRM → Nhân viên**
4. Trong Odoo: **Settings → Technical → System Parameters**, tạo:
   - Key: `qlkh.telegram_bot_token`, Value: `<bot_token của bạn>`
5. Cron job sẽ tự động gửi thông báo khi có task quá hạn/sắp đến hạn

### 4.5. Cấu hình OpenAI (Mức 3, tùy chọn)

Nếu muốn AI thông minh hơn (dùng GPT-3.5/4):

1. Lấy API key từ [OpenAI](https://platform.openai.com/api-keys)
2. **Settings → Technical → System Parameters**:
   - Key: `qlkh.openai_api_key`, Value: `<api_key của bạn>`
3. Khi không có key, AI sẽ dùng rule-based trả lời dựa trên DB

## 🧪 5. Kiểm thử luồng end-to-end

### 5.1. Mức 1: Tạo dữ liệu

1. **HRM → Nhân viên → Tạo**: nhập họ tên, ngày sinh, phòng ban, chức vụ
2. **QL Khách hàng → Khách hàng → Tạo**: nhập tên KH, **chọn NV phụ trách từ HRM**
3. **QL Khách hàng → Tương tác khách hàng → Tạo**: ghi nhận cuộc gọi/email
4. **QL Khách hàng → Tất cả công việc → Tạo**: tạo task cho KH

### 5.2. Mức 2: Tự động hóa

1. Tạo **tương tác KH** với `need_follow_up=True` → **kiểm tra task mới được tự tạo**
2. **Hoàn thành tất cả task** của 1 KH → **kiểm tra KH tự chuyển sang `contracted`**
3. Đợi cron chạy (hoặc chạy thủ công từ **Settings → Technical → Scheduled Actions**):
   - `QLKH: Cập nhật task quá hạn` → task quá hạn chuyển `overdue`
   - `QLKH: Gửi Telegram nhắc task sắp đến hạn` → nhận tin nhắn Telegram

### 5.3. Mức 3: AI + Telegram

1. Truy cập `http://localhost:8069/qlkh/ai/dashboard` → xem dashboard tổng quan
2. Đặt câu hỏi: "Tóm tắt hệ thống", "Task quá hạn", "Số nhân viên"...
3. Test Telegram: gọi `POST /qlkh/telegram/test` với `chat_id` + `text`
4. Cron tự động gửi tin nhắn khi task quá hạn

## 📊 6. API Endpoints

| Method | Endpoint | Mô tả |
|---|---|---|
| GET | `/qlkh/ai/summary` | Trả về JSON tổng quan hệ thống |
| GET | `/qlkh/ai/dashboard` | Trang HTML dashboard AI |
| POST | `/qlkh/ai/ask` (json) | Hỏi đáp AI (cần `question`) |
| POST | `/qlkh/ai/ask_form` (form) | Hỏi đáp AI từ form HTML |
| GET | `/qlkh/telegram/status` | Kiểm tra cấu hình Telegram |
| POST | `/qlkh/telegram/test` (json) | Test gửi tin nhắn (cần `chat_id`, `text`) |
| POST | `/qlkh/telegram/webhook` (json) | Webhook nhận tin từ Telegram |

## 👥 7. Thành viên nhóm

| STT | MSSV | Họ tên | Phần việc |
|---|---|---|---|
| 1 | 17710xxxxx | Nguyễn Văn A | Module HRM, model `nhan_vien`, view, demo |
| 2 | 17710xxxxx | Trần Thị B | Module QLKH, model `customer`, view |
| 3 | 17710xxxxx | Lê Văn C | Model `task`, `interaction`, Mức 2 trigger |
| 4 | 17710xxxxx | Phạm Thị D | Mức 3 AI service, controller, dashboard |
| 5 | 17710xxxxx | Hoàng Văn E | Mức 3 Telegram service, cron, demo data |
| 6 | 17710xxxxx | Võ Thị F | BPMN, README, test, thuyết trình |

> *Cập nhật danh sách thành viên thực tế của nhóm trước khi nộp.*

## 📝 8. Tài liệu tham khảo

- File PDF hướng dẫn: `Hướng dẫn đề tài BTL - HTTT.pdf`
- Sơ đồ BPMN: `docs/business-flow/DeTai1_BPMN.plantuml`
- Mô tả luồng: `docs/business-flow/NhomXX_BusinessFlow_DeTai1.md`
- Tài liệu Odoo 15: https://www.odoo.com/documentation/15.0/
- Telegram Bot API: https://core.telegram.org/bots/api
- OpenAI API: https://platform.openai.com/docs/api-reference

## 📜 9. License

LGPL-3 — Phát triển bởi nhóm sinh viên Đại học Đại Nam, Khoa CNTT, dựa trên Platform ERP của AIoTLab.
