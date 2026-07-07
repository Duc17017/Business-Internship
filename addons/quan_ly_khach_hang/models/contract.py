# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class CustomerContract(models.Model):
    _name = 'qlkh.contract'
    _description = 'Quản lý hợp đồng khách hàng'
    _rec_name = 'ten_hop_dong'
    _order = 'ngay_ky desc, id desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Field 'name' ảo - tương thích web_read_group / groupby mặc định
    name = fields.Char(
        string="Tên", compute="_compute_name", store=False)

    def _compute_name(self):
        for r in self:
            r.name = r.ten_hop_dong

    ma_hop_dong = fields.Char(
        string="Mã hợp đồng",
        required=True,
        copy=False,
        default=lambda self: self.env['ir.sequence'].next_by_code('qlkh.contract') or '/'
    )

    ten_hop_dong = fields.Char(
        string="Tên hợp đồng",
        required=True,
        tracking=True
    )

    customer_id = fields.Many2one(
        'qlkh.customer',
        string="Khách hàng",
        required=True,
        tracking=True
    )

    nhan_vien_phu_trach_id = fields.Many2one(
        'nhan_vien',
        string="Nhân viên phụ trách",
        tracking=True
    )

    # Alias tiếng Anh cho view nếu cần
    employee_id = fields.Many2one(
        'nhan_vien',
        string="Employee",
        related='nhan_vien_phu_trach_id',
        store=True,
        readonly=True
    )

    ngay_ky = fields.Date(
        string="Ngày ký hợp đồng",
        tracking=True
    )

    ngay_bat_dau = fields.Date(
        string="Ngày bắt đầu",
        tracking=True
    )

    ngay_ket_thuc = fields.Date(
        string="Ngày kết thúc",
        tracking=True
    )

    gia_tri_hop_dong = fields.Float(
        string="Giá trị hợp đồng"
    )

    trang_thai = fields.Selection([
        ('du_thao', 'Dự thảo'),
        ('da_ky', 'Đã ký'),
        ('dang_thuc_hien', 'Đang thực hiện'),
        ('hoan_thanh', 'Hoàn thành'),
        ('huy', 'Đã hủy'),
    ], string="Trạng thái", default='du_thao', tracking=True)

    # Alias tiếng Anh
    state = fields.Selection(
        related='trang_thai',
        string="State",
        store=True,
        readonly=True
    )

    noi_dung = fields.Text(
        string="Nội dung hợp đồng"
    )

    ghi_chu = fields.Text(
        string="Ghi chú"
    )

    task_ids = fields.One2many(
        'qlkh.task',
        'contract_id',
        string="Danh sách công việc"
    )

    opportunity_id = fields.Many2one(
        'qlkh.opportunity',
        string="Cơ hội liên quan"
    )

    document_ids = fields.One2many(
        'qlkh.document',
        'contract_id',
        string="Tài liệu hợp đồng"
    )

    so_cong_viec = fields.Integer(
        string="Số công việc",
        compute="_compute_so_cong_viec"
    )

    _sql_constraints = [
        (
            'ma_hop_dong_unique',
            'unique(ma_hop_dong)',
            'Mã hợp đồng phải là duy nhất!'
        ),
    ]

    @api.depends('task_ids')
    def _compute_so_cong_viec(self):
        for record in self:
            record.so_cong_viec = len(record.task_ids)

    @api.constrains('ngay_bat_dau', 'ngay_ket_thuc')
    def _check_ngay_hop_dong(self):
        for record in self:
            if record.ngay_bat_dau and record.ngay_ket_thuc:
                if record.ngay_ket_thuc < record.ngay_bat_dau:
                    raise ValidationError(
                        "Ngày kết thúc không được nhỏ hơn ngày bắt đầu.")