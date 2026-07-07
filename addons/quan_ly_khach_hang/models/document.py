from odoo import models, fields


class QLKHDocument(models.Model):
    _name = 'qlkh.document'
    _description = 'Tài liệu khách hàng'
    _rec_name = 'ten_tai_lieu'
    _order = 'ngay_tai_len desc'

    ten_tai_lieu = fields.Char(
        string="Tên tài liệu",
        required=True
    )

    loai_tai_lieu = fields.Selection([
        ('contract', 'Hợp đồng'),
        ('quotation', 'Báo giá'),
        ('meeting_minutes', 'Biên bản làm việc'),
        ('acceptance', 'Biên bản nghiệm thu'),
        ('evidence', 'Ảnh minh chứng'),
        ('technical', 'Tài liệu kỹ thuật'),
        ('other', 'Khác'),
    ], string="Loại tài liệu", default='other')

    customer_id = fields.Many2one(
        'qlkh.customer',
        string="Khách hàng",
        ondelete='cascade'
    )

    contract_id = fields.Many2one(
        'qlkh.contract',
        string="Hợp đồng",
        ondelete='cascade'
    )

    task_id = fields.Many2one(
        'qlkh.task',
        string="Công việc",
        ondelete='cascade'
    )

    employee_id = fields.Many2one(
        'nhan_vien',
        string="Nhân viên tải lên",
        ondelete='set null'
    )

    file_data = fields.Binary(
        string="File đính kèm"
    )

    file_name = fields.Char(
        string="Tên file"
    )

    ngay_tai_len = fields.Datetime(
        string="Ngày tải lên",
        default=fields.Datetime.now
    )

    ghi_chu = fields.Text(
        string="Ghi chú"
    )
