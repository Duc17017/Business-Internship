# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class VanBanDi(models.Model):
    _name = 'van_ban_di'
    _description = 'Bảng chứa thông tin văn bản đi'
    _rec_name = 'ten_van_ban'
    _order = 'ngay_di desc, id desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    so_van_ban_di = fields.Char(
        "Số văn bản đi", required=True, copy=False,
        default='New', readonly=True)
    ten_van_ban = fields.Char("Tên văn bản", required=True, tracking=True)
    so_hieu_van_ban = fields.Char("Số hiệu văn bản", required=True, tracking=True)
    noi_nhan = fields.Char("Nơi nhận", tracking=True)
    ngay_di = fields.Date("Ngày gửi", default=fields.Date.context_today,
                          tracking=True)
    do_mat = fields.Selection([
        ('thuong', 'Thường'),
        ('mat', 'Mật'),
        ('toi_mat', 'Tối mật'),
    ], string="Độ mật", default='thuong')
    trang_thai = fields.Selection([
        ('nhap', 'Đang soạn thảo'),
        ('cho_duyet', 'Chờ duyệt'),
        ('da_duyet', 'Đã duyệt'),
        ('da_gui', 'Đã gửi đi'),
        ('huy', 'Hủy'),
    ], string="Trạng thái", default='nhap', tracking=True,
        group_expand='_group_expand_state')
    noi_dung = fields.Text("Nội dung / Trích yếu")
    tep_dinh_kem = fields.Binary("Tệp đính kèm")
    ghi_chu = fields.Text("Ghi chú")

    # Liên kết HRM
    don_vi_soan_thao_id = fields.Many2one(
        'don_vi', string="Đơn vị soạn thảo", tracking=True)
    nguoi_soan_thao_id = fields.Many2one(
        'nhan_vien', string="Người soạn thảo", tracking=True)
    nguoi_ky_id = fields.Many2one(
        'nhan_vien', string="Người ký duyệt", tracking=True)
    loai_van_ban_id = fields.Many2one(
        'loai_van_ban', string="Loại văn bản", tracking=True)

    # Mức 3
    tom_tat_ai = fields.Text("Tóm tắt AI", readonly=True)

    _sql_constraints = [
        ('so_van_ban_di_unique', 'unique(so_van_ban_di)',
         'Số văn bản đi phải là duy nhất'),
    ]

    def _group_expand_state(self, states, domain, order=None):
        return [key for key, val in self._fields['trang_thai'].selection]

    @api.model
    def create(self, vals):
        if vals.get('so_van_ban_di', 'New') == 'New':
            vals['so_van_ban_di'] = self.env['ir.sequence'].next_by_code(
                'van_ban_di') or 'New'
        return super(VanBanDi, self).create(vals)

    def action_gui_duyet(self):
        for rec in self:
            rec.trang_thai = 'cho_duyet'

    def action_duyet(self):
        """MỨC 2: khi duyệt xong -> chuyển 'Đã duyệt'."""
        for rec in self:
            rec.trang_thai = 'da_duyet'

    def action_da_gui(self):
        """MỨC 2: khi nhấn 'Đã gửi' -> chuyển trạng thái cuối."""
        for rec in self:
            rec.trang_thai = 'da_gui'

    def action_huy(self):
        for rec in self:
            rec.trang_thai = 'huy'

    def action_tom_tat_ai(self):
        self.ensure_one()
        noi_dung = (self.noi_dung or '').strip()
        if not noi_dung:
            self.tom_tat_ai = "Không có nội dung để tóm tắt."
            return True
        sentences = [s.strip() for s in
                     noi_dung.replace('\n', '. ').split('.') if s.strip()]
        first3 = '. '.join(sentences[:3])
        if len(first3) > 600:
            first3 = first3[:600].rsplit(' ', 1)[0] + '...'
        self.tom_tat_ai = (
            "[Rule-based] VB đi '%s' (số hiệu %s) gửi %s. Tóm tắt: %s" % (
                self.ten_van_ban or '',
                self.so_hieu_van_ban or '',
                self.noi_nhan or '',
                first3))
        return True

    @api.constrains('so_hieu_van_ban')
    def _check_so_hieu(self):
        for rec in self:
            if not rec.so_hieu_van_ban.strip():
                raise ValidationError("Số hiệu văn bản không được để trống")