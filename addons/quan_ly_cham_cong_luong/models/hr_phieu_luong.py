from datetime import date
import calendar
import logging

from odoo import models, fields, api
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)


class HRPhieuLuong(models.Model):
    _name = 'hr_phieu_luong'
    _description = 'Phiếu lương tháng'
    _rec_name = 'display_name'
    _order = 'nam desc, thang desc, nhan_vien_id asc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    ma_phieu_luong = fields.Char(
        "Mã phiếu lương", readonly=True, copy=False, default='New')
    nhan_vien_id = fields.Many2one(
        'nhan_vien', string="Nhân viên", required=True, tracking=True)
    thang = fields.Integer("Tháng", required=True, tracking=True)
    nam = fields.Integer("Năm", required=True, tracking=True)

    # don_vi_id = fields.Many2one(
    #     'don_vi', string="Phòng ban",
    #     related='nhan_vien_id.don_vi_id', store=True)

    so_ngay_di_lam = fields.Float(
        "Số ngày đi làm thực tế",
        compute="_compute_thuc_linh", store=True)
    so_ngay_cong_chuan = fields.Integer(
        "Số ngày công chuẩn của tháng",
        compute="_compute_thuc_linh", store=True)

    luong_co_ban = fields.Float(
        "Lương cơ bản", compute="_compute_thuc_linh", store=True)
    luong_ngay = fields.Float(
        "Lương ngày", compute="_compute_thuc_linh", store=True)

    tong_phu_cap = fields.Float(
        "Tổng phụ cấp", compute="_compute_thuc_linh", store=True)
    tong_khen_thuong = fields.Float(
        "Tổng khen thưởng", compute="_compute_thuc_linh", store=True)
    tong_ky_luat = fields.Float(
        "Tổng kỷ luật", compute="_compute_thuc_linh", store=True)
    tong_ot = fields.Float(
        "Tổng tiền OT", compute="_compute_thuc_linh", store=True)

    thuc_linh = fields.Float(
        "Thực lĩnh", compute="_compute_thuc_linh", store=True)

    trang_thai = fields.Selection([
        ('nhap', 'Nháp'),
        ('da_chot', 'Đã chốt'),
        ('phat_hanh', 'Phát hành'),
    ], string="Trạng thái", default='nhap', tracking=True,
        group_expand='_group_expand_state')

    phuong_thuc_nhan = fields.Selection([
        ('tien_mat', 'Tiền mặt'),
        ('chuyen_khoan', 'Chuyển khoản'),
    ], string="Phương thức nhận", default='chuyen_khoan')
    so_tai_khoan = fields.Char("Số tài khoản")
    ngan_hang = fields.Char("Ngân hàng")

    ghi_chu = fields.Text("Ghi chú")

    # AI Mức 3
    ai_comment = fields.Text("Nhận xét AI (Mức 3)", readonly=True)

    display_name = fields.Char(
        "Tên hiển thị", compute='_compute_display_name', store=True)

    def _group_expand_state(self, states, domain, order=None):
        return [key for key, val in self._fields['trang_thai'].selection]

    _sql_constraints = [
        ('unique_phieu_luong_thang',
         'unique(nhan_vien_id, thang, nam)',
         'Phiếu lương của nhân viên/tháng/năm đã tồn tại!'),
    ]

    @api.depends('nhan_vien_id.ho_ten', 'thang', 'nam')
    def _compute_display_name(self):
        for rec in self:
            nv = rec.nhan_vien_id.ho_ten or rec.nhan_vien_id.ten or 'NV'
            rec.display_name = '%s - T%02d/%d' % (nv, rec.thang or 0, rec.nam or 0)

    @api.model
    def create(self, vals):
        if vals.get('ma_phieu_luong', 'New') == 'New':
            vals['ma_phieu_luong'] = self.env['ir.sequence'].next_by_code(
                'hr_phieu_luong') or 'New'
        return super(HRPhieuLuong, self).create(vals)

    @api.depends('nhan_vien_id', 'thang', 'nam')
    def _compute_thuc_linh(self):
        for rec in self:
            rec.so_ngay_di_lam = 0
            rec.so_ngay_cong_chuan = 0
            rec.luong_co_ban = 0
            rec.luong_ngay = 0
            rec.tong_phu_cap = 0
            rec.tong_khen_thuong = 0
            rec.tong_ky_luat = 0
            rec.tong_ot = 0
            rec.thuc_linh = 0

            if not rec.nhan_vien_id or not rec.thang or not rec.nam:
                continue
            if rec.thang < 1 or rec.thang > 12:
                continue
            if rec.nam < 1900 or rec.nam > 2999:
                continue

            try:
                ngay_dau = date(rec.nam, rec.thang, 1)
                _, so_ngay = calendar.monthrange(rec.nam, rec.thang)
                ngay_cuoi = date(rec.nam, rec.thang, so_ngay)
                rec.so_ngay_cong_chuan = so_ngay
            except Exception:
                continue

            cau_hinh_luong = self.env['hr_luong_co_ban'].search([
                ('nhan_vien_id', '=', rec.nhan_vien_id.id)
            ], limit=1)

            if cau_hinh_luong:
                rec.luong_co_ban = cau_hinh_luong.luong_co_ban
                rec.tong_phu_cap = (cau_hinh_luong.phu_cap_an_trua
                                    + cau_hinh_luong.phu_cap_trach_nhiem)
                rec.luong_ngay = cau_hinh_luong.luong_co_ban / 26.0

            ChamCong = self.env['hr_cham_cong']
            so_ngay_di_lam = ChamCong.search_count([
                ('nhan_vien_id', '=', rec.nhan_vien_id.id),
                ('trang_thai', '=', 'di_lam'),
                ('ngay_cham_cong', '>=', ngay_dau),
                ('ngay_cham_cong', '<=', ngay_cuoi),
            ])
            so_ngay_nua_ngay = ChamCong.search_count([
                ('nhan_vien_id', '=', rec.nhan_vien_id.id),
                ('trang_thai', '=', 'nua_ngay'),
                ('ngay_cham_cong', '>=', ngay_dau),
                ('ngay_cham_cong', '<=', ngay_cuoi),
            ])
            rec.so_ngay_di_lam = so_ngay_di_lam + (so_ngay_nua_ngay * 0.5)

            # Tổng giờ OT * 1.5 * lương giờ
            ot_records = ChamCong.search([
                ('nhan_vien_id', '=', rec.nhan_vien_id.id),
                ('ngay_cham_cong', '>=', ngay_dau),
                ('ngay_cham_cong', '<=', ngay_cuoi),
            ])
            tong_gio_ot = sum(ot_records.mapped('so_gio_tang_ca'))
            if tong_gio_ot and rec.luong_ngay:
                rec.tong_ot = (rec.luong_ngay / 8.0) * tong_gio_ot * 1.5

            danh_sach_quyet_dinh = self.env['hr_khen_thuong_ky_luat'].search([
                ('nhan_vien_id', '=', rec.nhan_vien_id.id),
                ('ngay_ap_dung', '>=', ngay_dau),
                ('ngay_ap_dung', '<=', ngay_cuoi),
            ])
            for qd in danh_sach_quyet_dinh:
                if qd.loai_quyet_dinh == 'khen_thuong':
                    rec.tong_khen_thuong += qd.so_tien
                elif qd.loai_quyet_dinh == 'ky_luat':
                    rec.tong_ky_luat += qd.so_tien

            rec.thuc_linh = (
                rec.luong_ngay * rec.so_ngay_di_lam
                + rec.tong_phu_cap
                + rec.tong_khen_thuong
                + rec.tong_ot
                - rec.tong_ky_luat
            )

    # ===== Action buttons =====
    def action_chot_phieu_luong(self):
        """Chuyển trạng thái sang 'Đã chốt' (có thể sửa)."""
        for rec in self:
            if rec.trang_thai == 'phat_hanh':
                raise ValidationError(
                    "Phiếu lương đã phát hành, không thể chốt lại.")
            rec.trang_thai = 'da_chot'

    def action_phat_hanh(self):
        """Phát hành phiếu lương -> gửi Telegram cho nhân viên."""
        for rec in self:
            rec.trang_thai = 'phat_hanh'
            try:
                rec._send_payslip_telegram()
            except Exception as e:
                _logger.warning("Send payslip telegram failed: %s", e)

    def action_ai_comment(self):
        """Mức 3: AI nhận xét phiếu lương (rule-based + OpenAI)."""
        for rec in self:
            if 'qlkh.ai' in self.env:
                question = (
                    "Nhận xét ngắn gọn về phiếu lương tháng %s/%s của nhân viên %s: "
                    "lương cơ bản %s, đi làm %s ngày, phụ cấp %s, "
                    "khen thưởng %s, kỷ luật %s, OT %s, thực lĩnh %s." % (
                        rec.thang, rec.nam,
                        rec.nhan_vien_id.ho_ten or '',
                        rec.luong_co_ban, rec.so_ngay_di_lam,
                        rec.tong_phu_cap, rec.tong_khen_thuong,
                        rec.tong_ky_luat, rec.tong_ot, rec.thuc_linh))
                rec.ai_comment = self.env['qlkh.ai'].sudo().ask(question)
            else:
                rec.ai_comment = rec._rule_based_comment()

    def _rule_based_comment(self):
        self.ensure_one()
        lines = []
        if self.so_ngay_di_lam < self.so_ngay_cong_chuan - 2:
            lines.append(
                "Nhân viên đi làm %s/%s ngày (thấp hơn chuẩn)." % (
                    self.so_ngay_di_lam, self.so_ngay_cong_chuan))
        elif self.so_ngay_di_lam >= self.so_ngay_cong_chuan:
            lines.append(
                "Nhân viên đi làm đủ %s ngày công." % self.so_ngay_di_lam)
        else:
            lines.append(
                "Nhân viên đi làm %s/%s ngày." % (
                    self.so_ngay_di_lam, self.so_ngay_cong_chuan))
        if self.tong_khen_thuong > 0:
            lines.append("Có khen thưởng +%s VNĐ." % int(self.tong_khen_thuong))
        if self.tong_ky_luat > 0:
            lines.append("Bị kỷ luật -%s VNĐ." % int(self.tong_ky_luat))
        if self.tong_ot > 0:
            lines.append("Có làm thêm giờ, OT cộng %s VNĐ." % int(self.tong_ot))
        lines.append("Thực lĩnh: %s VNĐ." % int(self.thuc_linh))
        return " | ".join(lines)

    def _send_payslip_telegram(self):
        """Mức 3: gửi Telegram thông báo phát hành phiếu lương."""
        self.ensure_one()
        ICP = self.env['ir.config_parameter'].sudo()
        bot_token = ICP.get_param('qlkh.telegram_bot_token')
        if not bot_token or not self.nhan_vien_id.telegram_chat_id:
            return False
        msg = ("[PHIẾU LƯƠNG T%02d/%d] NV: %s. Thực lĩnh: %s VNĐ. "
               "Đi làm: %s/%s ngày. Phụ cấp: %s. KT: +%s. KL: -%s. OT: +%s." % (
                   self.thang, self.nam,
                   self.nhan_vien_id.ho_ten or '',
                   int(self.thuc_linh), self.so_ngay_di_lam,
                   self.so_ngay_cong_chuan, int(self.tong_phu_cap),
                   int(self.tong_khen_thuong), int(self.tong_ky_luat),
                   int(self.tong_ot)))
        return self.env['qlkh.telegram'].sudo().send_message(
            bot_token, self.nhan_vien_id.telegram_chat_id, msg)

    # ====== MỨC 2: Wizard chốt công tháng ======
    @api.model
    def action_chot_cong_thang(self, thang=None, nam=None):
        """Tạo phiếu lương cho TẤT CẢ nhân viên có chấm công trong tháng.

        Mức 2: tự động hóa - HR/Kế toán chỉ cần bấm nút 'Chốt công tháng',
        hệ thống tự tạo phiếu lương cho mọi nhân viên.
        """
        today = date.today()
        thang = thang or today.month
        nam = nam or today.year
        employees = self.env['nhan_vien'].search([
            ('trang_thai', 'in', ['dang_lam', 'thu_viec'])])
        created = 0
        skipped = 0
        for nv in employees:
            existing = self.search([
                ('nhan_vien_id', '=', nv.id),
                ('thang', '=', thang),
                ('nam', '=', nam),
            ], limit=1)
            if existing:
                skipped += 1
                continue
            self.create({
                'nhan_vien_id': nv.id,
                'thang': thang,
                'nam': nam,
                'trang_thai': 'nhap',
            })
            created += 1
        return {
            'created': created,
            'skipped': skipped,
            'thang': thang,
            'nam': nam,
        }