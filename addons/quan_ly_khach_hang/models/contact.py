from odoo import models, fields


class CustomerContact(models.Model):
    _name = 'qlkh.contact'
    _description = 'Người liên hệ khách hàng'
    _rec_name = 'ten_lien_he'
    _order = 'ten_lien_he asc'

    customer_id = fields.Many2one(
        'qlkh.customer',
        string="Khách hàng",
        required=True,
        ondelete='cascade'
    )

    ten_lien_he = fields.Char(
        string="Tên người liên hệ",
        required=True
    )

    chuc_vu = fields.Char(
        string="Chức vụ"
    )

    bo_phan = fields.Char(
        string="Bộ phận"
    )

    so_dien_thoai = fields.Char(
        string="Số điện thoại"
    )

    email = fields.Char(
        string="Email"
    )

    ghi_chu = fields.Text(
        string="Ghi chú"
    )