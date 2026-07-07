from odoo import models, fields, api
from odoo.exceptions import ValidationError


class HRKhenThuongKyLuat(models.Model):
    _name = 'hr_khen_thuong_ky_luat'
    _description = 'Khen thưởng và kỷ luật nhân viên'
    _order = 'ngay_ap_dung desc'
    _rec_name = 'display_name'

    nhan_vien_id = fields.Many2one(
        'nhan_vien', string="Nhân viên", required=True, tracking=True)

    loai_quyet_dinh = fields.Selection([
        ('khen_thuong', 'Khen thưởng'),
        ('ky_luat', 'Kỷ luật phạt'),
    ], string="Loại quyết định", required=True, tracking=True)

    hinh_thuc = fields.Selection([
        ('tien', 'Tiền mặt'),
        ('hien_vat', 'Hiện vật'),
        ('bang_khen', 'Bằng khen'),
        ('canh_cao', 'Cảnh cáo'),
        ('khac', 'Khác'),
    ], string="Hình thức", default='tien')

    ly_do = fields.Char("Lý do", required=True, tracking=True)
    so_tien = fields.Float("Số tiền", required=True, default=0.0)
    so_ngay_ap_dung = fields.Integer("Số ngày áp dụng", default=1)
    ngay_ap_dung = fields.Date(
        "Ngày áp dụng", required=True,
        default=fields.Date.context_today, tracking=True)
    nguoi_quyet_dinh_id = fields.Many2one(
        'nhan_vien', string="Người quyết định",
        help="Lãnh đạo ký quyết định khen thưởng/kỷ luật")
    ghi_chu = fields.Text("Ghi chú")

    display_name = fields.Char(
        "Tên hiển thị", compute='_compute_display_name', store=True)

    @api.depends('nhan_vien_id.ho_ten', 'loai_quyet_dinh', 'ngay_ap_dung')
    def _compute_display_name(self):
        for rec in self:
            nv = rec.nhan_vien_id.ho_ten or rec.nhan_vien_id.ten or ''
            loai = dict(rec._fields['loai_quyet_dinh'].selection).get(
                rec.loai_quyet_dinh, '')
            rec.display_name = '%s - %s - %s' % (
                nv, loai, rec.ngay_ap_dung or '')

    @api.constrains('so_tien')
    def _check_tien(self):
        for rec in self:
            if rec.so_tien < 0:
                raise ValidationError("Số tiền không được âm")
            if rec.hinh_thuc == 'tien' and rec.so_tien == 0:
                raise ValidationError(
                    "Hình thức tiền mặt phải nhập số tiền > 0")