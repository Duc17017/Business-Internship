# -*- coding: utf-8 -*-
{
    'name': "Quản lý Văn bản",
    'version': '1.1',
    'category': 'Business',
    'summary': "Quản lý văn bản đến/đi tích hợp HRM + AI tóm tắt + Telegram nhắc hạn xử lý",
    'description': """
        Module Quản lý Văn bản: lưu trữ văn bản đến và văn bản đi, liên kết
        với nhân viên/phòng ban từ module HRM (nhan_su).

        Cấp độ triển khai:
        - Mức 1: 3 module HRM + Văn bản đến + Văn bản đi có liên kết dữ liệu.
        - Mức 2: Văn bản đến quá hạn -> tự động tạo công việc xử lý;
          văn bản đi sau khi duyệt -> tự động cập nhật trạng thái gửi.
        - Mức 3: AI tóm tắt nội dung văn bản; Telegram nhắc việc khi văn bản
          đến sắp hết hạn xử lý.
    """,
    'author': 'FIT-DNU - NhomXX',
    'website': 'https://ttdn1501.aiotlabdnu.xyz/web',
    'depends': ['base', 'mail', 'nhan_su', 'quan_ly_khach_hang', 'web'],
    'data': [
        'security/ir.model.access.csv',
        'data/cron_data.xml',
        'views/loai_van_ban.xml',
        'views/van_ban_den.xml',
        'views/van_ban_di.xml',
        'views/menu.xml',
        'views/ai_summary_template.xml',
    ],
    'demo': [
        'demo/demo.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}