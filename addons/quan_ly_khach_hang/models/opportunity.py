from odoo import models, fields, api


class QLKHOpportunity(models.Model):
    _name = 'qlkh.opportunity'
    _description = 'Cơ hội khách hàng'
    _rec_name = 'ten_co_hoi'
    _order = 'ngay_du_kien_chot desc'

    ten_co_hoi = fields.Char(
        string="Tên cơ hội",
        required=True
    )

    customer_id = fields.Many2one(
        'qlkh.customer',
        string="Khách hàng",
        required=True,
        ondelete='cascade'
    )

    employee_id = fields.Many2one(
        'nhan_vien',
        string="Nhân viên phụ trách",
        ondelete='set null'
    )

    nhu_cau = fields.Text(
        string="Nhu cầu khách hàng"
    )

    gia_tri_du_kien = fields.Float(
        string="Giá trị dự kiến"
    )

    xac_suat_thanh_cong = fields.Float(
        string="Xác suất thành công (%)"
    )

    ngay_du_kien_chot = fields.Date(
        string="Ngày dự kiến chốt"
    )

    state = fields.Selection([
        ('new', 'Mới'),
        ('consulting', 'Đang tư vấn'),
        ('quoted', 'Đã gửi báo giá'),
        ('negotiating', 'Đang đàm phán'),
        ('won', 'Thành công'),
        ('lost', 'Thất bại'),
    ], string="Trạng thái", default='new', store=True)

    ghi_chu = fields.Text(
        string="Ghi chú"
    )

    task_ids = fields.One2many(
        'qlkh.task',
        'opportunity_id',
        string="Công việc liên quan"
    )

    contract_ids = fields.One2many(
        'qlkh.contract',
        'opportunity_id',
        string="Hợp đồng liên quan"
    )

    @api.model
    def create(self, vals):
        opportunity = super(QLKHOpportunity, self).create(vals)

        if opportunity.employee_id:
            self.env['qlkh.task'].create({
                'name': 'Tư vấn cơ hội: %s' % opportunity.ten_co_hoi,
                'customer_id': opportunity.customer_id.id,
                'opportunity_id': opportunity.id,
                'employee_id': opportunity.employee_id.id,
                'loai_cong_viec': 'tu_van',
                'priority': 'medium',
                'state': 'assigned',
                'noi_dung': 'Tư vấn nhu cầu khách hàng và cập nhật khả năng chốt cơ hội.',
                'description': 'Tư vấn nhu cầu khách hàng và cập nhật khả năng chốt cơ hội.',
            })

        return opportunity

    def action_won(self):
        for record in self:
            record.state = 'won'
            if record.employee_id:
                self.env['qlkh.task'].create({
                    'name': 'Chuẩn bị hợp đồng từ cơ hội: %s' % record.ten_co_hoi,
                    'customer_id': record.customer_id.id,
                    'opportunity_id': record.id,
                    'employee_id': record.employee_id.id,
                    'loai_cong_viec': 'soan_hop_dong',
                    'priority': 'high',
                    'state': 'assigned',
                    'noi_dung': 'Cơ hội đã thành công, cần chuẩn bị hợp đồng cho khách hàng.',
                    'description': 'Cơ hội đã thành công, cần chuẩn bị hợp đồng cho khách hàng.',
                })

    def action_lost(self):
        for record in self:
            record.state = 'lost'
