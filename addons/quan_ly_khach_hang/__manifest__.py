# -*- coding: utf-8 -*-
{
    'name': 'Quản lý Khách hàng',
    'version': '1.1',
    'category': 'Business',
    'summary': 'Quản lý khách hàng, công việc và tương tác',
    'description': '''
        Module Quản lý Khách hàng gồm:
        - Quản lý thông tin khách hàng (cá nhân / doanh nghiệp / tổ chức)
        - Quản lý công việc liên quan đến khách hàng (tư vấn, chăm sóc, khiếu nại,...)
        - Lịch sử tương tác với khách hàng (gọi điện, gặp mặt, email,...)
        - Tích hợp với module HRM (nhan_su) để gán nhân viên phụ trách
    ''',
    'author': 'FIT-DNU - NhomXX',
    'depends': ['base', 'mail', 'nhan_su'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'views/qlkh_views.xml',
        # 'views/customer_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
