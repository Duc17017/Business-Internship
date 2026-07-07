# -*- coding: utf-8 -*-
{
    'name': 'Quản lý Công việc',
    'version': '1.1',
    'category': 'Business',
    'summary': 'Quản lý công việc liên quan đến khách hàng + Telegram nhắc deadline',
    'description': '''
        Module Quản lý Công việc tách riêng khỏi module Khách hàng.
        Công việc gắn với khách hàng (qlkh.customer) và nhân viên (nhan_vien).

        Cấp độ triển khai:
        - Mức 1: CRUD công việc, deadline, mức ưu tiên, trạng thái.
        - Mức 2: Cron quét task quá hạn, tự cập nhật trạng thái khách hàng
          khi tất cả task đã hoàn thành.
        - Mức 3: Gửi Telegram nhắc nhân viên khi task sắp/quá hạn.
    ''',
    'author': 'FIT-DNU - NhomXX',
    'depends': ['base', 'mail', 'nhan_su', 'quan_ly_khach_hang'],
    'data': [
        'security/ir.model.access.csv',
        'data/cron_data.xml',
        'views/task_views.xml',
        'views/menu_views.xml',
    ],
    'demo': [
        'demo/demo.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}