{
    'name': "nhan_su",
    'summary': "Quản lý nhân sự",
    'description': """
        Module Quản lý nhân sự: nhân viên, phòng ban, chức vụ, hợp đồng,
        lịch sử công tác, chứng chỉ bằng cấp.
    """,
    'author': "FIT-DNU - NhomXX",
    'category': 'Human Resources',
    'version': '1.1',
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'views/chuc_vu.xml',
        'views/don_vi.xml',
        'views/nhan_vien.xml',
        'views/lich_su_cong_tac.xml',
        'views/chung_chi_bang_cap.xml',
        'views/danh_sach_chung_chi_bang_cap.xml',
        'views/phong_ban.xml',
        'views/hop_dong_lao_dong.xml',
        'views/menu_mo_rong.xml',
        'views/menu.xml',
    ],
    'demo': [
        'demo/demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'nhan_su/static/src/css/custom_blue.css',
            'nhan_su/static/src/css/muk_blue_theme.css',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
