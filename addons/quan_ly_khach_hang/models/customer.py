from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Customer(models.Model):
    _name = 'qlkh.customer'
    _description = 'Quản lý khách hàng'
    _rec_name = 'ten_khach_hang'
    _order = 'ten_khach_hang asc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Field dùng cho form cũ (EN name)
    name = fields.Char(
        string="Tên khách hàng",
        required=True
    )

    phone = fields.Char(
        string="Số điện thoại"
    )

    employee_id = fields.Many2one(
        'nhan_vien',
        string="Nhân viên phụ trách",
        ondelete='set null'
    )

    state = fields.Selection([
        ('new', 'Mới tiếp nhận'),
        ('care', 'Đang chăm sóc'),
        ('potential', 'Tiềm năng'),
        ('negotiating', 'Đang đàm phán'),
        ('contracted', 'Đã ký hợp đồng'),
        ('cooperating', 'Đang hợp tác'),
        ('pause', 'Tạm dừng'),
        ('stopped', 'Ngừng hợp tác'),
    ], string="Trạng thái", default='new', store=True)

    ma_khach_hang = fields.Char(
        "Mã khách hàng", required=True, copy=False,
        default=lambda self: self.env['ir.sequence'].next_by_code('qlkh.customer') or '/')

    # Field tiếng Việt (alias)
    ten_khach_hang = fields.Char(
        string="Tên khách hàng"
    )

    so_dien_thoai = fields.Char(
        string="Số điện thoại"
    )

    nhan_vien_phu_trach_id = fields.Many2one(
        'nhan_vien',
        string="Nhân viên phụ trách",
        ondelete='set null'
    )

    trang_thai = fields.Selection([
        ('new', 'Mới tiếp nhận'),
        ('care', 'Đang chăm sóc'),
        ('potential', 'Tiềm năng'),
        ('negotiating', 'Đang đàm phán'),
        ('contracted', 'Đã ký hợp đồng'),
        ('cooperating', 'Đang hợp tác'),
        ('pause', 'Tạm dừng'),
        ('stopped', 'Ngừng hợp tác'),
    ], string="Trạng thái", default='new', store=True)

    company_name = fields.Char("Tên công ty")
    ten_viet_tat = fields.Char("Tên viết tắt")

    loai_khach_hang = fields.Selection([
        ('ca_nhan', 'Cá nhân'),
        ('doanh_nghiep', 'Doanh nghiệp'),
        ('to_chuc', 'Tổ chức'),
        ('dai_ly', 'Đại lý'),
        ('doi_tac', 'Đối tác'),
    ], string="Loại khách hàng", default='ca_nhan')

    nguoi_dai_dien = fields.Char("Người đại diện")
    ma_so_thue = fields.Char("Mã số thuế")

    email = fields.Char("Email")
    dia_chi = fields.Char("Địa chỉ")
    address = fields.Char(
        string="Địa chỉ"
    )
    website = fields.Char("Website")

    muc_do_uu_tien = fields.Selection([
        ('low', 'Thấp'),
        ('medium', 'Trung bình'),
        ('high', 'Cao'),
        ('urgent', 'Khẩn cấp'),
    ], string="Mức độ ưu tiên", default='medium')

    ngay_bat_dau = fields.Date("Ngày bắt đầu hợp tác", tracking=True)
    ngay_ket_thuc = fields.Date("Ngày kết thúc", tracking=True)

    # Alias tương thích yêu cầu mới
    ngay_bat_dau_hop_tac = fields.Date(
        string="Ngày bắt đầu hợp tác"
    )
    ngay_ket_thuc_hop_tac = fields.Date(
        string="Ngày kết thúc hợp tác"
    )

    nguon_khach_hang = fields.Selection([
        ('facebook', 'Facebook'),
        ('website', 'Website'),
        ('zalo', 'Zalo'),
        ('email', 'Email'),
        ('gioi_thieu', 'Giới thiệu'),
        ('truc_tiep', 'Gặp trực tiếp'),
        ('su_kien', 'Sự kiện'),
        ('khac', 'Khác'),
    ], string="Nguồn khách hàng", default='khac')

    ghi_chu = fields.Text("Ghi chú")
    note = fields.Text(
        string="Ghi chú"
    )

    # One2many: danh sách công việc, tương tác, hợp đồng
    task_ids = fields.One2many('qlkh.task', 'customer_id', string="Danh sách công việc")
    interaction_ids = fields.One2many('qlkh.interaction', 'customer_id',
        string="Danh sách tương tác")
    contract_ids = fields.One2many('qlkh.contract', 'customer_id',
        string="Danh sách hợp đồng")
    contact_ids = fields.One2many('qlkh.contact', 'customer_id',
        string="Danh sách người liên hệ")
    opportunity_ids = fields.One2many('qlkh.opportunity', 'customer_id',
        string="Danh sách cơ hội")
    appointment_ids = fields.One2many('qlkh.appointment', 'customer_id',
        string="Danh sách lịch hẹn")
    document_ids = fields.One2many('qlkh.document', 'customer_id',
        string="Danh sách tài liệu")

    # Compute counts
    so_cong_viec = fields.Integer("Số công việc", compute="_compute_counts")
    so_tuong_tac = fields.Integer("Số tương tác", compute="_compute_counts")
    so_hop_dong = fields.Integer("Số hợp đồng", compute="_compute_counts")
    so_lien_he = fields.Integer("Số người liên hệ",
        compute="_compute_extra_counts")
    so_co_hoi = fields.Integer("Số cơ hội", compute="_compute_extra_counts")
    so_lich_hen = fields.Integer("Số lịch hẹn", compute="_compute_extra_counts")
    so_tai_lieu = fields.Integer("Số tài liệu", compute="_compute_extra_counts")

    _sql_constraints = [
        ('ma_khach_hang_unique', 'unique(ma_khach_hang)', 'Mã khách hàng phải là duy nhất!'),
    ]

    @api.depends('task_ids', 'interaction_ids', 'contract_ids')
    def _compute_counts(self):
        for r in self:
            r.so_cong_viec = len(r.task_ids)
            r.so_tuong_tac = len(r.interaction_ids)
            r.so_hop_dong = len(r.contract_ids)

    @api.depends('contact_ids', 'opportunity_ids', 'appointment_ids', 'document_ids')
    def _compute_extra_counts(self):
        for record in self:
            record.so_lien_he = len(record.contact_ids)
            record.so_co_hoi = len(record.opportunity_ids)
            record.so_lich_hen = len(record.appointment_ids)
            record.so_tai_lieu = len(record.document_ids)

    @api.model
    def create(self, vals):
        if vals.get('name') and not vals.get('ten_khach_hang'):
            vals['ten_khach_hang'] = vals.get('name')

        if vals.get('ten_khach_hang') and not vals.get('name'):
            vals['name'] = vals.get('ten_khach_hang')

        if vals.get('phone') and not vals.get('so_dien_thoai'):
            vals['so_dien_thoai'] = vals.get('phone')

        if vals.get('so_dien_thoai') and not vals.get('phone'):
            vals['phone'] = vals.get('so_dien_thoai')

        if vals.get('address') and not vals.get('dia_chi'):
            vals['dia_chi'] = vals.get('address')

        if vals.get('dia_chi') and not vals.get('address'):
            vals['address'] = vals.get('dia_chi')

        if vals.get('note') and not vals.get('ghi_chu'):
            vals['ghi_chu'] = vals.get('note')

        if vals.get('ghi_chu') and not vals.get('note'):
            vals['note'] = vals.get('ghi_chu')

        if vals.get('employee_id') and not vals.get('nhan_vien_phu_trach_id'):
            vals['nhan_vien_phu_trach_id'] = vals.get('employee_id')

        if vals.get('nhan_vien_phu_trach_id') and not vals.get('employee_id'):
            vals['employee_id'] = vals.get('nhan_vien_phu_trach_id')

        if vals.get('state') and not vals.get('trang_thai'):
            vals['trang_thai'] = vals.get('state')

        if vals.get('trang_thai') and not vals.get('state'):
            vals['state'] = vals.get('trang_thai')

        customer = super(Customer, self).create(vals)

        if customer.employee_id:
            self.env['qlkh.task'].create({
                'name': 'Chăm sóc khách hàng mới: %s' % customer.name,
                'customer_id': customer.id,
                'employee_id': customer.employee_id.id,
                'loai_cong_viec': 'goi_dien',
                'priority': 'medium',
                'state': 'new',
                'noi_dung': 'Liên hệ khách hàng mới, xác nhận nhu cầu và cập nhật phản hồi.',
                'description': 'Liên hệ khách hàng mới, xác nhận nhu cầu và cập nhật phản hồi.',
            })

        return customer

    def write(self, vals):
        if vals.get('name'):
            vals['ten_khach_hang'] = vals.get('name')

        if vals.get('ten_khach_hang'):
            vals['name'] = vals.get('ten_khach_hang')

        if vals.get('phone'):
            vals['so_dien_thoai'] = vals.get('phone')

        if vals.get('so_dien_thoai'):
            vals['phone'] = vals.get('so_dien_thoai')

        if vals.get('address'):
            vals['dia_chi'] = vals.get('address')

        if vals.get('dia_chi'):
            vals['address'] = vals.get('dia_chi')

        if vals.get('note'):
            vals['ghi_chu'] = vals.get('note')

        if vals.get('ghi_chu'):
            vals['note'] = vals.get('ghi_chu')

        if vals.get('employee_id'):
            vals['nhan_vien_phu_trach_id'] = vals.get('employee_id')

        if vals.get('nhan_vien_phu_trach_id'):
            vals['employee_id'] = vals.get('nhan_vien_phu_trach_id')

        if vals.get('state'):
            vals['trang_thai'] = vals.get('state')

        if vals.get('trang_thai'):
            vals['state'] = vals.get('trang_thai')

        res = super(Customer, self).write(vals)

        for customer in self:
            if vals.get('state') == 'care' and customer.employee_id:
                self.env['qlkh.task'].create({
                    'name': 'Tiếp tục chăm sóc: %s' % customer.name,
                    'customer_id': customer.id,
                    'employee_id': customer.employee_id.id,
                    'loai_cong_viec': 'goi_dien',
                    'priority': 'medium',
                    'state': 'assigned',
                    'noi_dung': 'Tiếp tục chăm sóc khách hàng và ghi nhận phản hồi.',
                    'description': 'Tiếp tục chăm sóc khách hàng và ghi nhận phản hồi.',
                })

            if vals.get('state') == 'negotiating' and customer.employee_id:
                self.env['qlkh.task'].create({
                    'name': 'Đàm phán khách hàng: %s' % customer.name,
                    'customer_id': customer.id,
                    'employee_id': customer.employee_id.id,
                    'loai_cong_viec': 'gui_bao_gia',
                    'priority': 'high',
                    'state': 'assigned',
                    'noi_dung': 'Chuẩn bị báo giá, tư vấn và trao đổi điều khoản với khách hàng.',
                    'description': 'Chuẩn bị báo giá, tư vấn và trao đổi điều khoản với khách hàng.',
                })

            if vals.get('state') == 'contracted' and customer.employee_id:
                self.env['qlkh.task'].create({
                    'name': 'Theo dõi hợp đồng: %s' % customer.name,
                    'customer_id': customer.id,
                    'employee_id': customer.employee_id.id,
                    'loai_cong_viec': 'theo_doi_hop_dong',
                    'priority': 'high',
                    'state': 'assigned',
                    'noi_dung': 'Theo dõi quá trình ký kết, triển khai và lưu tài liệu hợp đồng.',
                    'description': 'Theo dõi quá trình ký kết, triển khai và lưu tài liệu hợp đồng.',
                })

        return res

    def action_view_tasks(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Công việc của khách hàng',
            'res_model': 'qlkh.task',
            'view_mode': 'tree,form',
            'domain': [('customer_id', '=', self.id)],
            'context': {'default_customer_id': self.id},
        }

    def action_view_interactions(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Lịch sử tương tác',
            'res_model': 'qlkh.interaction',
            'view_mode': 'tree,form',
            'domain': [('customer_id', '=', self.id)],
            'context': {'default_customer_id': self.id},
        }

    @api.constrains('email')
    def _check_email(self):
        for r in self:
            if r.email and '@' not in r.email:
                raise ValidationError("Email không hợp lệ: %s" % r.email)
