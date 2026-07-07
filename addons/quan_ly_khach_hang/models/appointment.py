from odoo import models, fields


class QLKHAppointment(models.Model):
    _name = 'qlkh.appointment'
    _description = 'Lịch hẹn khách hàng'
    _rec_name = 'tieu_de'
    _order = 'thoi_gian_bat_dau desc'

    tieu_de = fields.Char(
        string="Tiêu đề lịch hẹn",
        required=True
    )

    customer_id = fields.Many2one(
        'qlkh.customer',
        string="Khách hàng",
        required=True,
        ondelete='cascade'
    )

    contact_id = fields.Many2one(
        'qlkh.contact',
        string="Người liên hệ",
        ondelete='set null'
    )

    employee_id = fields.Many2one(
        'nhan_vien',
        string="Nhân viên phụ trách",
        ondelete='set null'
    )

    thoi_gian_bat_dau = fields.Datetime(
        string="Thời gian bắt đầu",
        required=True
    )

    thoi_gian_ket_thuc = fields.Datetime(
        string="Thời gian kết thúc"
    )

    dia_diem = fields.Char(
        string="Địa điểm"
    )

    hinh_thuc = fields.Selection([
        ('online', 'Online'),
        ('offline', 'Trực tiếp'),
    ], string="Hình thức", default='offline')

    noi_dung = fields.Text(
        string="Nội dung lịch hẹn"
    )

    state = fields.Selection([
        ('scheduled', 'Đã lên lịch'),
        ('confirmed', 'Đã xác nhận'),
        ('done', 'Đã hoàn thành'),
        ('customer_cancel', 'Khách hủy'),
        ('employee_cancel', 'Nhân viên hủy'),
    ], string="Trạng thái", default='scheduled', store=True)

    ghi_chu = fields.Text(
        string="Ghi chú"
    )
