from odoo import models, fields, api
from odoo.exceptions import ValidationError


class HRLuongCoBan(models.Model):
    _name = 'hr_luong_co_ban'
    _description = 'Cấu hình lương cơ bản nhân viên'
    _rec_name = 'nhan_vien_id'
    _order = 'nhan_vien_id asc'

    nhan_vien_id = fields.Many2one(
        'nhan_vien', string="Nhân viên", required=True, ondelete='cascade')

    ma_dinh_danh = fields.Char(
        "Mã định danh",
        related='nhan_vien_id.ma_dinh_danh',
        store=True)

    luong_co_ban = fields.Float(
        "Lương cơ bản (VND/tháng)", required=True, default=0.0,
        help="Lương gross tháng. Hệ thống tự chia 26 ngày công để tính lương ngày.")
    phu_cap_an_trua = fields.Float("Phụ cấp ăn trưa", default=0.0)
    phu_cap_trach_nhiem = fields.Float("Phụ cấp trách nhiệm", default=0.0)
    phu_cap_xang_xe = fields.Float("Phụ cấp xăng xe", default=0.0)
    phu_cap_dien_thoai = fields.Float("Phụ cấp điện thoại", default=0.0)

    hieu_luc_tu = fields.Date("Hiệu lực từ ngày",
                              default=fields.Date.context_today)
    ghi_chu = fields.Text("Ghi chú bổ sung")

    # don_vi_id = fields.Many2one(
    #     'don_vi', string="Phòng ban",
    #     related='nhan_vien_id.don_vi_id', store=True)

    _sql_constraints = [
        ('unique_luong_cb_nv',
         'unique(nhan_vien_id)',
         'Mỗi nhân viên chỉ có 1 cấu hình lương cơ bản!'),
    ]

    @api.constrains('luong_co_ban', 'phu_cap_an_trua',
                    'phu_cap_trach_nhiem', 'phu_cap_xang_xe',
                    'phu_cap_dien_thoai')
    def _check_positive(self):
        for rec in self:
            for fld in ('luong_co_ban', 'phu_cap_an_trua',
                        'phu_cap_trach_nhiem', 'phu_cap_xang_xe',
                        'phu_cap_dien_thoai'):
                val = getattr(rec, fld)
                if val < 0:
                    raise ValidationError(
                        "Giá trị '%s' không được âm" % fld)