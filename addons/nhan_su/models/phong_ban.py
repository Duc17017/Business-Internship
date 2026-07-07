from odoo import models, fields, api


class PhongBan(models.Model):
    _name = 'phong_ban'
    _description = 'Phòng ban'
    _rec_name = 'ten_phong_ban'

    ma_phong_ban = fields.Char("Mã phòng ban", required=True)
    ten_phong_ban = fields.Char("Tên phòng ban", required=True)
    mo_ta = fields.Text("Mô tả")

    trang_thai = fields.Selection([
        ('dang_su_dung', 'Đang sử dụng'),
        ('ngung_su_dung', 'Ngừng sử dụng'),
    ], string="Trạng thái", default='dang_su_dung')

    nhan_vien_ids = fields.One2many(
        'nhan_vien', 'phong_ban_id',
        string="Danh sách nhân viên")

    truong_phong_id = fields.Many2one(
        'nhan_vien',
        string="Trưởng phòng",
        ondelete='set null')

    so_nhan_vien = fields.Integer(
        string="Số nhân viên",
        compute="_compute_so_nhan_vien")

    def _compute_so_nhan_vien(self):
        for record in self:
            record.so_nhan_vien = self.env['nhan_vien'].search_count([
                ('phong_ban_id', '=', record.id)
            ])

    _sql_constraints = [
        ('unique_ma_phong_ban', 'unique(ma_phong_ban)',
         'Mã phòng ban không được trùng!')
    ]
