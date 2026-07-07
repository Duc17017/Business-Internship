from odoo import models, fields, api
from odoo.exceptions import ValidationError


class HRChamCong(models.Model):
    _name = 'hr_cham_cong'
    _description = 'Bảng dữ liệu chấm công hằng ngày'
    _order = 'ngay_cham_cong desc'
    _rec_name = 'display_name'

    nhan_vien_id = fields.Many2one(
        'nhan_vien', string="Nhân viên", required=True, tracking=True)

    ngay_cham_cong = fields.Date(
        "Ngày chấm công",
        required=True,
        default=fields.Date.context_today,
        tracking=True)

    trang_thai = fields.Selection([
        ('di_lam', 'Đi làm đủ ngày'),
        ('nua_ngay', 'Làm nửa ngày'),
        ('nghi_co_phep', 'Nghỉ có phép'),
        ('nghi_khong_phep', 'Nghỉ không phép'),
    ], string="Trạng thái công", default='di_lam', required=True, tracking=True)

    so_gio_tang_ca = fields.Float("Số giờ tăng ca (OT)", default=0.0)
    gio_vao = fields.Float("Giờ vào (0-24)", default=8.0)
    gio_ra = fields.Float("Giờ ra (0-24)", default=17.0)
    nguoi_xac_nhan = fields.Char("Người kiểm tra xác nhận")
    ghi_chu = fields.Text("Ghi chú")

    # don_vi_id = fields.Many2one(
    #     'don_vi', string="Phòng ban",
    #     related='nhan_vien_id.don_vi_id', store=True)

    display_name = fields.Char(
        "Tên hiển thị", compute='_compute_display_name', store=True)

    _sql_constraints = [
        ('unique_cham_cong_ngay',
         'unique(nhan_vien_id, ngay_cham_cong)',
         'Mỗi nhân viên chỉ có 1 bản ghi chấm công cho 1 ngày!'),
    ]

    @api.depends('nhan_vien_id.ho_ten', 'ngay_cham_cong')
    def _compute_display_name(self):
        for rec in self:
            nv = rec.nhan_vien_id.ho_ten or rec.nhan_vien_id.ten or ''
            rec.display_name = '%s - %s' % (nv, rec.ngay_cham_cong or '')

    @api.constrains('so_gio_tang_ca', 'trang_thai')
    def _check_ot(self):
        for rec in self:
            if rec.so_gio_tang_ca < 0:
                raise ValidationError("Số giờ OT không được âm")
            if rec.so_gio_tang_ca > 0 and rec.trang_thai in (
                    'nghi_co_phep', 'nghi_khong_phep'):
                raise ValidationError(
                    "Nghỉ phép/không phép không thể có OT")
            if rec.gio_vao < 0 or rec.gio_vao > 24:
                raise ValidationError("Giờ vào không hợp lệ (0-24)")
            if rec.gio_ra < 0 or rec.gio_ra > 24:
                raise ValidationError("Giờ ra không hợp lệ (0-24)")