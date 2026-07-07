# -*- coding: utf-8 -*-
from datetime import date, timedelta
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class VanBanDen(models.Model):
    _name = 'van_ban_den'
    _description = 'Bảng chứa thông tin văn bản đến'
    _rec_name = 'ten_van_ban'
    _order = 'ngay_den desc, id desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    so_van_ban_den = fields.Char(
        "Số văn bản đến", required=True, copy=False,
        default='New', readonly=True)
    ten_van_ban = fields.Char("Tên văn bản", required=True, tracking=True)
    so_hieu_van_ban = fields.Char("Số hiệu văn bản", required=True, tracking=True)
    noi_gui_den = fields.Char("Nơi gửi đến", tracking=True)

    ngay_phat_hanh = fields.Date("Ngày phát hành", tracking=True)
    ngay_den = fields.Date("Ngày đến", default=fields.Date.context_today,
                           tracking=True)
    ngay_het_han_xu_ly = fields.Date("Hạn xử lý cuối cùng", tracking=True)
    so_ngay_con_lai = fields.Integer(
        "Số ngày còn lại", compute='_compute_so_ngay_con_lai')
    trang_thai = fields.Selection([
        ('cho_xu_ly', 'Chờ xử lý'),
        ('dang_xu_ly', 'Đang xử lý'),
        ('da_xu_ly', 'Đã xử lý'),
        ('qua_han', 'Quá hạn'),
        ('luu_tru', 'Lưu trữ'),
    ], string="Trạng thái", default='cho_xu_ly', tracking=True,
        group_expand='_group_expand_state')
    do_mat = fields.Selection([
        ('thuong', 'Thường'),
        ('mat', 'Mật'),
        ('toi_mat', 'Tối mật'),
    ], string="Độ mật", default='thuong')
    noi_dung = fields.Text("Nội dung / Trích yếu")
    ghi_chu = fields.Text("Ghi chú")
    tep_dinh_kem = fields.Binary("Tệp đính kèm")

    # Liên kết với HRM
    don_vi_nhan_id = fields.Many2one(
        'don_vi', string="Đơn vị nhận xử lý", tracking=True)
    nhan_vien_xu_ly_id = fields.Many2one(
        'nhan_vien', string="Người xử lý chính", tracking=True)
    nguoi_giao_viec_id = fields.Many2one(
        'nhan_vien', string="Người giao việc",
        help="Lãnh đạo giao việc xử lý văn bản")
    loai_van_ban_id = fields.Many2one(
        'loai_van_ban', string="Loại văn bản", tracking=True)

    # Mức 2: công việc xử lý văn bản (liên kết ngược sang HRM/QLKH nếu có)
    cong_viec_xu_ly_id = fields.Many2one(
        'qlkh.task', string="Công việc xử lý (QLKH)",
        readonly=True)
    # Mức 3: AI tóm tắt
    tom_tat_ai = fields.Text("Tóm tắt AI", readonly=True,
                             help="Tự sinh bằng rule-based / OpenAI khi bấm nút")

    _sql_constraints = [
        ('so_van_ban_den_unique', 'unique(so_van_ban_den)',
         'Số văn bản đến phải là duy nhất'),
    ]

    def _group_expand_state(self, states, domain, order=None):
        return [key for key, val in self._fields['trang_thai'].selection]

    @api.model
    def create(self, vals):
        if vals.get('so_van_ban_den', 'New') == 'New':
            vals['so_van_ban_den'] = self.env['ir.sequence'].next_by_code(
                'van_ban_den') or 'New'
        record = super(VanBanDen, self).create(vals)
        # MỨC 2: tự động tạo công việc xử lý khi có người xử lý chính
        try:
            record._auto_create_task()
        except Exception:
            pass
        return record

    def write(self, vals):
        res = super(VanBanDen, self).write(vals)
        # MỨC 2: nếu gán người xử lý lần đầu -> tạo task
        if 'nhan_vien_xu_ly_id' in vals or 'ngay_het_han_xu_ly' in vals:
            for rec in self:
                if rec.nhan_vien_xu_ly_id and not rec.cong_viec_xu_ly_id:
                    try:
                        rec._auto_create_task()
                    except Exception:
                        pass
        return res

    def _auto_create_task(self):
        """MỨC 2: tạo QLKH task để nhân viên theo dõi việc xử lý văn bản."""
        self.ensure_one()
        if not self.nhan_vien_xu_ly_id:
            return False
        if 'qlkh.task' not in self.env:
            return False
        if self.cong_viec_xu_ly_id:
            return False
        task_name = 'Xử lý văn bản đến: ' + (self.ten_van_ban or '')
        deadline = self.ngay_het_han_xu_ly or (
            fields.Date.today() + timedelta(days=3))
        task = self.env['qlkh.task'].sudo().create({
            'name': task_name,
            'employee_id': self.nhan_vien_xu_ly_id.id,
            'deadline': deadline,
            'priority': 'high' if self.do_mat != 'thuong' else 'medium',
            'nguon_cong_viec': 'auto',
            'description': ('Xử lý văn bản đến [%s] từ %s. '
                             'Hạn xử lý: %s.') % (
                self.so_hieu_van_ban or '',
                self.noi_gui_den or '',
                self.ngay_het_han_xu_ly or 'Chưa có'),
        })
        self.cong_viec_xu_ly_id = task.id
        return task

    @api.depends('ngay_het_han_xu_ly')
    def _compute_so_ngay_con_lai(self):
        for rec in self:
            if rec.ngay_het_han_xu_ly:
                rec.so_ngay_con_lai = (
                    rec.ngay_het_han_xu_ly - date.today()).days
            else:
                rec.so_ngay_con_lai = 0

    def action_set_dang_xu_ly(self):
        for rec in self:
            rec.trang_thai = 'dang_xu_ly'

    def action_set_da_xu_ly(self):
        for rec in self:
            rec.trang_thai = 'da_xu_ly'

    def action_set_luu_tru(self):
        for rec in self:
            rec.trang_thai = 'luu_tru'

    def action_tao_cong_viec_xu_ly(self):
        """Button: tạo task xử lý văn bản (gọi lại _auto_create_task)."""
        for rec in self:
            if not rec.nhan_vien_xu_ly_id:
                raise ValidationError(
                    "Cần chọn Người xử lý chính trước khi tạo công việc.")
            rec._auto_create_task()
            rec.trang_thai = 'dang_xu_ly'

    def action_tom_tat_ai(self):
        """MỨC 3: gọi AI service (rule-based + OpenAI nếu có) tóm tắt nội dung."""
        self.ensure_one()
        ICP = self.env['ir.config_parameter'].sudo()
        # Cho phép dùng AI service của module QLKH (đã viết sẵn)
        if 'qlkh.ai' in self.env:
            question = (
                "Tóm tắt văn bản đến '%s' từ %s. Nội dung: %s" % (
                    self.ten_van_ban or '',
                    self.noi_gui_den or '',
                    (self.noi_dung or '')[:1500]))
            summary = self.env['qlkh.ai'].sudo().ask(question)
        else:
            summary = self._rule_based_summary()
        self.tom_tat_ai = summary
        return True

    def _rule_based_summary(self):
        """Tóm tắt văn bản bằng rule-based khi không có AI/LLM."""
        self.ensure_one()
        noi_dung = (self.noi_dung or '').strip()
        if not noi_dung:
            return ("Không có nội dung để tóm tắt. "
                    "Hãy nhập trích yếu văn bản vào trường Nội dung.")
        sentences = [s.strip() for s in
                     noi_dung.replace('\n', '. ').split('.') if s.strip()]
        first3 = '. '.join(sentences[:3])
        if len(first3) > 600:
            first3 = first3[:600].rsplit(' ', 1)[0] + '...'
        return ("[Rule-based] Văn bản '%s' (số hiệu %s) từ %s. "
                "Tóm tắt: %s" % (
                    self.ten_van_ban or '',
                    self.so_hieu_van_ban or '',
                    self.noi_gui_den or '',
                    first3))

    @api.model
    def cron_check_overdue_van_ban_den(self):
        """MỨC 2: cron mỗi ngày quét VB đến quá hạn, chuyển state='qua_han'
        và gửi Telegram nhắc việc (nếu có cấu hình)."""
        today = date.today()
        vbs = self.search([
            ('ngay_het_han_xu_ly', '<', today),
            ('trang_thai', 'not in', ['da_xu_ly', 'qua_han', 'luu_tru']),
        ])
        for vb in vbs:
            vb.trang_thai = 'qua_han'
            try:
                vb._send_telegram_reminder_overdue()
            except Exception:
                pass
        return True

    def _send_telegram_reminder_overdue(self):
        """Gửi Telegram cho nhân viên xử lý nếu có chat_id."""
        self.ensure_one()
        ICP = self.env['ir.config_parameter'].sudo()
        bot_token = ICP.get_param('qlkh.telegram_bot_token')
        if not bot_token or not self.nhan_vien_xu_ly_id:
            return False
        chat_id = self.nhan_vien_xu_ly_id.telegram_chat_id
        if not chat_id:
            return False
        msg = ("[VĂN BẢN ĐẾN QUÁ HẠN] '%s' (Số hiệu: %s) "
               "từ %s. Hạn: %s." % (
                   self.ten_van_ban or '',
                   self.so_hieu_van_ban or '',
                   self.noi_gui_den or '',
                   self.ngay_het_han_xu_ly or ''))
        return self.env['qlkh.telegram'].sudo().send_message(
            bot_token, chat_id, msg)

    @api.constrains('ngay_den', 'ngay_het_han_xu_ly')
    def _check_ngay(self):
        for rec in self:
            if rec.ngay_den and rec.ngay_phat_hanh \
                    and rec.ngay_den < rec.ngay_phat_hanh:
                raise ValidationError(
                    "Ngày đến không thể trước ngày phát hành")