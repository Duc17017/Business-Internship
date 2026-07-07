from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date


class HopDongLaoDong(models.Model):
    _name = 'hop_dong_lao_dong'
    _description = 'Hợp đồng lao động'
    _rec_name = 'so_hop_dong'
    _order = 'ngay_ky desc, id desc'

    so_hop_dong = fields.Char(
        "Số hợp đồng", required=True, copy=False,
        default=lambda self: self.env['ir.sequence'].next_by_code('hop_dong_lao_dong') or '/')

    nhan_vien_id = fields.Many2one(
        'nhan_vien', string="Nhân viên", required=True, ondelete='cascade')

    loai_hop_dong = fields.Selection([
        ('thu_viec', 'Hợp đồng thử việc'),
        ('co_thoi_han', 'Hợp đồng có thời hạn'),
        ('khong_thoi_han', 'Hợp đồng không xác định thời hạn'),
        ('ctv', 'Hợp đồng cộng tác viên'),
    ], string="Loại hợp đồng", required=True, default='co_thoi_han')

    trang_thai = fields.Selection([
        ('nhap', 'Bản nháp'),
        ('hieu_luc', 'Đang có hiệu lực'),
        ('het_han', 'Hết hạn'),
        ('thanh_ly', 'Đã thanh lý'),
    ], string="Trạng thái", default='nhap')

    ngay_ky = fields.Date("Ngày ký", required=True, default=fields.Date.today)
    ngay_hieu_luc = fields.Date("Ngày có hiệu lực", required=True)
    ngay_het_han = fields.Date("Ngày hết hạn")

    muc_luong = fields.Float("Mức lương (VNĐ)", required=True)
    phu_cap = fields.Float("Phụ cấp (VNĐ)", default=0.0)
    tong_luong = fields.Float(
        "Tổng lương", compute="_compute_tong_luong", store=True)

    thoi_han_thang = fields.Integer("Thời hạn (tháng)", help="Để trống nếu không xác định")

    cong_viec = fields.Char("Công việc / Vị trí")
    dia_diem_lam_viec = fields.Char("Địa điểm làm việc")

    ghi_chu = fields.Text("Ghi chú")

    so_ngay_con_lai = fields.Integer(
        "Số ngày còn lại", compute="_compute_so_ngay_con_lai")
    sap_het_han = fields.Boolean(
        "Sắp hết hạn (<30 ngày)", compute="_compute_so_ngay_con_lai")

    _sql_constraints = [
        ('so_hop_dong_unique', 'unique(so_hop_dong)', 'Số hợp đồng phải là duy nhất'),
    ]

    @api.depends('muc_luong', 'phu_cap')
    def _compute_tong_luong(self):
        for r in self:
            r.tong_luong = (r.muc_luong or 0) + (r.phu_cap or 0)

    @api.depends('ngay_het_han', 'trang_thai')
    def _compute_so_ngay_con_lai(self):
        for r in self:
            r.sap_het_han = False
            r.so_ngay_con_lai = 0
            if r.ngay_het_han and r.trang_thai == 'hieu_luc':
                delta = (r.ngay_het_han - date.today()).days
                r.so_ngay_con_lai = max(delta, 0)
                r.sap_het_han = 0 < delta <= 30

    @api.onchange('loai_hop_dong')
    def _onchange_loai_hop_dong(self):
        for r in self:
            if r.loai_hop_dong == 'khong_thoi_han':
                r.thoi_han_thang = 0
                r.ngay_het_han = False

    @api.onchange('thoi_han_thang', 'ngay_hieu_luc')
    def _onchange_thoi_han(self):
        for r in self:
            if r.thoi_han_thang and r.ngay_hieu_luc:
                month = r.ngay_hieu_luc.month - 1 + r.thoi_han_thang
                year = r.ngay_hieu_luc.year + month // 12
                month = month % 12 + 1
                day = min(r.ngay_hieu_luc.day, 28)
                r.ngay_het_han = date(year, month, day)

    @api.constrains('ngay_het_han', 'ngay_hieu_luc', 'muc_luong')
    def _check_dates_salary(self):
        for r in self:
            if r.ngay_het_han and r.ngay_hieu_luc and r.ngay_het_han < r.ngay_hieu_luc:
                raise ValidationError("Ngày hết hạn phải sau ngày có hiệu lực.")
            if r.muc_luong < 0:
                raise ValidationError("Mức lương không được âm.")

    def action_set_hieu_luc(self):
        for r in self:
            r.trang_thai = 'hieu_luc'

    def action_thanh_ly(self):
        for r in self:
            r.trang_thai = 'thanh_ly'
