from odoo import models, fields


class QLKHTaskHistory(models.Model):
    _name = 'qlkh.task.history'
    _description = 'Lịch sử xử lý công việc'
    _order = 'ngay_cap_nhat desc'

    task_id = fields.Many2one(
        'qlkh.task',
        string="Công việc",
        required=True,
        ondelete='cascade'
    )

    employee_id = fields.Many2one(
        'nhan_vien',
        string="Nhân viên cập nhật",
        ondelete='set null'
    )

    ngay_cap_nhat = fields.Datetime(
        string="Ngày cập nhật",
        default=fields.Datetime.now
    )

    state = fields.Selection([
        ('new', 'Mới tạo'),
        ('assigned', 'Đã giao'),
        ('doing', 'Đang xử lý'),
        ('waiting', 'Chờ phản hồi'),
        ('pause', 'Tạm dừng'),
        ('done', 'Hoàn thành'),
        ('overdue', 'Quá hạn'),
        ('cancel', 'Đã hủy'),
    ], string="Trạng thái")

    noi_dung = fields.Text(
        string="Nội dung cập nhật"
    )
