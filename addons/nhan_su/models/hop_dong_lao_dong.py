from odoo import models, fields, api


class HopDongLaoDong(models.Model):
    _name = 'hop_dong_lao_dong'
    _description = 'Hợp đồng lao động'
    _rec_name = 'so_hop_dong'
    _order = 'ngay_bat_dau desc, id desc'

    so_hop_dong = fields.Char(
        string="Số hợp đồng",
        required=True,
        copy=False)

    nhan_vien_id = fields.Many2one(
        'nhan_vien',
        string="Nhân viên",
        required=True,
        ondelete='cascade')

    phong_ban_id = fields.Many2one(
        'phong_ban',
        string="Phòng ban")

    chuc_vu_id = fields.Many2one(
        'chuc_vu',
        string="Chức vụ")

    ngay_ky = fields.Date(
        string="Ngày ký hợp đồng",
        default=fields.Date.today)

    ngay_bat_dau = fields.Date(
        string="Ngày bắt đầu")

    ngay_ket_thuc = fields.Date(
        string="Ngày kết thúc")

    loai_hop_dong = fields.Selection([
        ('thu_viec', 'Thử việc'),
        ('co_thoi_han', 'Có thời hạn'),
        ('khong_thoi_han', 'Không thời hạn'),
        ('cong_tac_vien', 'Cộng tác viên'),
    ], string="Loại hợp đồng", default='co_thoi_han')

    luong_co_ban = fields.Float(
        string="Lương cơ bản")

    muc_luong = fields.Float(
        string="Mức lương")

    phu_cap = fields.Float(
        string="Phụ cấp")

    tong_thu_nhap = fields.Float(
        string="Tổng thu nhập",
        compute="_compute_tong_thu_nhap")

    trang_thai = fields.Selection([
        # Key EN (giữ cho dữ liệu cũ)
        ('draft', 'Dự thảo'),
        ('running', 'Đang hiệu lực'),
        ('expired', 'Hết hạn'),
        ('cancel', 'Đã hủy'),
        # Key VN (thêm mới — dùng cùng label)
        ('hieu_luc', 'Đang hiệu lực'),
        ('het_han', 'Hết hạn'),
        ('tam_dung', 'Tạm dừng'),
        ('da_huy', 'Đã hủy'),
    ], string="Trạng thái", default='draft')

    ghi_chu = fields.Text(
        string="Ghi chú")

    noi_dung_cong_viec = fields.Text(
        string="Nội dung công việc")

    quyen_loi = fields.Text(
        string="Quyền lợi")

    nghia_vu = fields.Text(
        string="Nghĩa vụ")

    @api.depends('muc_luong', 'phu_cap')
    def _compute_tong_thu_nhap(self):
        for record in self:
            record.tong_thu_nhap = (record.muc_luong or 0) + (record.phu_cap or 0)

    @api.onchange('nhan_vien_id')
    def _onchange_nhan_vien_id(self):
        for record in self:
            if not record.nhan_vien_id:
                continue
            nv = record.nhan_vien_id
            if hasattr(nv, 'phong_ban_id'):
                record.phong_ban_id = nv.phong_ban_id.id if nv.phong_ban_id else False
            if hasattr(nv, 'chuc_vu_id'):
                record.chuc_vu_id = nv.chuc_vu_id.id if nv.chuc_vu_id else False
            if hasattr(nv, 'ngay_vao_lam'):
                record.ngay_bat_dau = nv.ngay_vao_lam
                record.ngay_ky = nv.ngay_vao_lam
            if hasattr(nv, 'luong_co_ban'):
                val = nv.luong_co_ban or 0
                record.luong_co_ban = val
                record.muc_luong = val
            if hasattr(nv, 'phu_cap_thang'):
                record.phu_cap = nv.phu_cap_thang or 0
            elif hasattr(nv, 'phu_cap'):
                record.phu_cap = nv.phu_cap or 0

    _sql_constraints = [
        ('unique_so_hop_dong', 'unique(so_hop_dong)',
         'Số hợp đồng không được trùng!')
    ]
