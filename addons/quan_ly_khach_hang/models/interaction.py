from odoo import models, fields, api


class Interaction(models.Model):
    _name = 'qlkh.interaction'
    _description = 'Lịch sử tương tác khách hàng'
    _order = 'ngay_tuong_tac desc, id desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # ---- Liên kết chính ----
    customer_id = fields.Many2one(
        'qlkh.customer', string="Khách hàng",
        required=True, ondelete='cascade')

    task_id = fields.Many2one(
        'qlkh.task', string="Công việc liên quan",
        ondelete='set null')

    contract_id = fields.Many2one(
        'qlkh.contract', string="Hợp đồng liên quan",
        ondelete='set null')

    opportunity_id = fields.Many2one(
        'qlkh.opportunity', string="Cơ hội liên quan",
        ondelete='set null')

    # ---- Nội dung tương tác ----
    # Key tiếng Anh để đồng bộ với alias interaction_type bên dưới
    loai_tuong_tac = fields.Selection([
        ('call', 'Gọi điện'),
        ('email', 'Email'),
        ('meeting', 'Gặp trực tiếp'),
        ('zalo', 'Zalo/Facebook'),
        ('support', 'Hỗ trợ kỹ thuật'),
        ('consulting', 'Tư vấn hợp đồng'),
        ('complaint', 'Khiếu nại'),
        ('payment', 'Nhắc thanh toán'),
        ('other', 'Khác'),
    ], string="Loại tương tác", required=True, default='call')

    ngay_tuong_tac = fields.Datetime(
        string="Ngày tương tác",
        required=True,
        default=fields.Datetime.now)

    noi_dung = fields.Text(
        string="Nội dung trao đổi",
        required=True)

    phan_hoi = fields.Text(
        string="Phản hồi khách hàng")

    nguoi_tham_gia = fields.Char("Người tham gia")

    ket_qua = fields.Selection([
        ('tich_cuc', 'Tích cực'),
        ('binh_thuong', 'Bình thường'),
        ('tieu_cuc', 'Tiêu cực'),
    ], string="Kết quả", default='tich_cuc')

    hanh_dong_tiep_theo = fields.Text("Hành động tiếp theo")
    thoi_gian_hen = fields.Datetime("Thời gian hẹn tiếp")

    # ---- Nhân viên thực hiện ----
    nhan_vien_id = fields.Many2one(
        'nhan_vien', string="Nhân viên thực hiện")

    # ---- Alias tiếng Anh (tương thích view / search / group_by) ----
    # related + store=True để có cột thật trong DB,
    # readonly=False để ghi được, đồng bộ 2 chiều với field gốc.
    employee_id = fields.Many2one(
        'nhan_vien',
        string="Nhân viên thực hiện (alias)",
        related='nhan_vien_id',
        store=True,
        readonly=False)

    interaction_type = fields.Selection(
        related='loai_tuong_tac',
        string="Loại tương tác (alias)",
        store=True,
        readonly=False)

    # Alias viết tắt mà một số view đang dùng ('date', 'type')
    date = fields.Datetime(
        related='ngay_tuong_tac',
        string="Date (alias)",
        store=True,
        readonly=False)

    type = fields.Selection(
        related='loai_tuong_tac',
        string="Type (alias)",
        store=True,
        readonly=False)

    interaction_date = fields.Datetime(
        related='ngay_tuong_tac',
        string="Ngày tương tác (alias)",
        store=True,
        readonly=False)

    content = fields.Text(
        related='noi_dung',
        string="Nội dung (alias)",
        store=True,
        readonly=False)

    feedback = fields.Text(
        related='phan_hoi',
        string="Phản hồi (alias)",
        store=True,
        readonly=False)

    # --- Theo dõi tiếp (follow-up) ---
    need_follow_up = fields.Boolean(
        string="Cần theo dõi tiếp",
        default=False)

    follow_up_date = fields.Date(
        string="Ngày theo dõi tiếp")

    follow_up_note = fields.Text(
        string="Ghi chú theo dõi tiếp")

    @api.onchange('customer_id')
    def _onchange_customer(self):
        if self.customer_id and self.customer_id.nhan_vien_phu_trach_id:
            self.nhan_vien_id = self.customer_id.nhan_vien_phu_trach_id