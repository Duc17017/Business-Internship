from odoo import models, fields, api
from datetime import date


class QLKHTask(models.Model):
    _name = 'qlkh.task'
    _description = 'Công việc khách hàng'
    _rec_name = 'name'
    _order = 'deadline asc, priority desc'

    name = fields.Char(
        string="Tên công việc",
        required=True
    )

    ma_cong_viec = fields.Char(
        string="Mã công việc"
    )

    customer_id = fields.Many2one(
        'qlkh.customer',
        string="Khách hàng",
        ondelete='cascade'
    )

    contract_id = fields.Many2one(
        'qlkh.contract',
        string="Hợp đồng liên quan",
        ondelete='cascade'
    )

    opportunity_id = fields.Many2one(
        'qlkh.opportunity',
        string="Cơ hội liên quan",
        ondelete='cascade'
    )

    employee_id = fields.Many2one(
        'nhan_vien',
        string="Nhân viên thực hiện",
        ondelete='set null'
    )

    nguoi_giao_id = fields.Many2one(
        'nhan_vien',
        string="Người giao việc",
        ondelete='set null'
    )

    loai_cong_viec = fields.Selection([
        ('goi_dien', 'Gọi điện chăm sóc khách hàng'),
        ('gui_bao_gia', 'Gửi báo giá'),
        ('tu_van', 'Tư vấn dịch vụ'),
        ('soan_hop_dong', 'Soạn hợp đồng'),
        ('theo_doi_hop_dong', 'Theo dõi hợp đồng'),
        ('trien_khai', 'Triển khai dịch vụ'),
        ('ho_tro_ky_thuat', 'Hỗ trợ kỹ thuật'),
        ('xu_ly_khieu_nai', 'Xử lý khiếu nại'),
        ('nhac_thanh_toan', 'Nhắc thanh toán'),
        ('gia_han_hop_dong', 'Gia hạn hợp đồng'),
        ('noi_bo', 'Công việc nội bộ'),
        ('khac', 'Khác'),
    ], string="Loại công việc", default='goi_dien')

    ngay_bat_dau = fields.Date(
        string="Ngày bắt đầu"
    )

    start_date = fields.Date(
        string="Ngày bắt đầu"
    )

    deadline = fields.Date(
        string="Hạn hoàn thành"
    )

    ngay_hoan_thanh = fields.Date(
        string="Ngày hoàn thành"
    )

    done_date = fields.Date(
        string="Ngày hoàn thành"
    )

    priority = fields.Selection([
        ('low', 'Thấp'),
        ('medium', 'Trung bình'),
        ('high', 'Cao'),
        ('urgent', 'Khẩn cấp'),
    ], string="Mức độ ưu tiên", default='medium', store=True)

    state = fields.Selection([
        ('new', 'Mới tạo'),
        ('assigned', 'Đã giao'),
        ('doing', 'Đang xử lý'),
        ('waiting', 'Chờ phản hồi'),
        ('pause', 'Tạm dừng'),
        ('done', 'Hoàn thành'),
        ('overdue', 'Quá hạn'),
        ('cancel', 'Đã hủy'),
    ], string="Trạng thái", default='new', store=True)

    noi_dung = fields.Text(
        string="Nội dung công việc"
    )

    description = fields.Text(
        string="Mô tả công việc"
    )

    ket_qua = fields.Text(
        string="Kết quả xử lý"
    )

    result = fields.Text(
        string="Kết quả xử lý"
    )

    ghi_chu = fields.Text(
        string="Ghi chú"
    )

    note = fields.Text(
        string="Ghi chú"
    )

    ty_le_hoan_thanh = fields.Float(
        string="Tỷ lệ hoàn thành (%)",
        default=0
    )

    is_overdue = fields.Boolean(
        string="Quá hạn",
        compute="_compute_is_overdue",
        store=True
    )

    history_ids = fields.One2many(
        'qlkh.task.history',
        'task_id',
        string="Lịch sử xử lý"
    )

    document_ids = fields.One2many(
        'qlkh.document',
        'task_id',
        string="Tài liệu công việc"
    )

    @api.depends('deadline', 'state')
    def _compute_is_overdue(self):
        today = fields.Date.today()
        for record in self:
            record.is_overdue = bool(
                record.deadline and record.deadline < today and record.state not in ['done', 'cancel']
            )

    @api.onchange('state')
    def _onchange_state(self):
        for record in self:
            if record.state == 'done':
                record.ngay_hoan_thanh = fields.Date.today()
                record.ty_le_hoan_thanh = 100
            elif record.state == 'overdue':
                record.ty_le_hoan_thanh = record.ty_le_hoan_thanh or 0

    def action_start(self):
        for record in self:
            record.state = 'doing'
            record._create_history("Bắt đầu xử lý công việc")

    def action_waiting(self):
        for record in self:
            record.state = 'waiting'
            record._create_history("Chuyển sang trạng thái chờ phản hồi")

    def action_done(self):
        for record in self:
            record.state = 'done'
            record.ngay_hoan_thanh = fields.Date.today()
            record.ty_le_hoan_thanh = 100
            record._create_history("Hoàn thành công việc")

    def action_cancel(self):
        for record in self:
            record.state = 'cancel'
            record._create_history("Hủy công việc")

    def _create_history(self, content):
        self.env['qlkh.task.history'].create({
            'task_id': self.id,
            'employee_id': self.employee_id.id if self.employee_id else False,
            'noi_dung': content,
            'state': self.state,
        })
