{
    'name': 'Quản lý Chấm công & Tính lương',
    'version': '1.1',
    'category': 'Human Resources',
    'summary': 'Chấm công, lương cơ bản, khen thưởng/kỷ luật, phiếu lương + AI + Telegram',
    'description': '''
        Module Quản lý Chấm công & Tính lương tích hợp với module Quản lý nhân sự (nhan_su).

        Cấp độ triển khai:
        - Mức 1: 3 module HRM + Chấm công + Tính lương có liên kết dữ liệu:
          NV từ HRM, lương cơ bản HRM, chấm công theo ngày, phiếu lương theo tháng.
        - Mức 2: Tự động hóa chốt công tháng -> tạo phiếu lương tự động;
          tự cập nhật trạng thái khen thưởng/kỷ luật vào phiếu lương.
        - Mức 3: AI phân tích bảng lương (rule-based + OpenAI), Telegram nhắc
          nhân viên khi phiếu lương được phát hành.
    ''',
    'author': 'FIT-DNU - NhomXX',
    'depends': ['base', 'mail', 'nhan_su', 'quan_ly_khach_hang'],
    'data': [
        'security/ir.model.access.csv',
        'data/cron_data.xml',
        'data/sequence_data.xml',
        'views/hr_luong_co_ban_views.xml',
        'views/hr_cham_cong_views.xml',
        'views/hr_khen_thuong_ky_luat_views.xml',
        'views/hr_phieu_luong_views.xml',
        'views/menu.xml',
    ],
    'demo': [
        'demo/demo.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}