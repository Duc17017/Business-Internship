from odoo import models, fields, api
from datetime import date, timedelta


class CongViecTask(models.Model):
    _name = 'cong_viec.task'
    _description = 'Công việc khách hàng'
    _rec_name = 'name'
    _order = 'deadline asc, priority desc, id desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Tên công việc', required=True, tracking=True)
    ma_cong_viec = fields.Char(string='Mã công việc', readonly=True,
                                copy=False, default='New')
    customer_id = fields.Many2one(
        'qlkh.customer',
        string='Khách hàng',
        required=True,
        tracking=True,
    )

    employee_id = fields.Many2one(
        'nhan_vien',
        string='Nhân viên xử lý',
        tracking=True,
    )

    contract_id = fields.Many2one(
        'qlkh.contract',
        string='Hợp đồng liên quan',
    )

    deadline = fields.Date(string='Hạn hoàn thành', tracking=True)
    ngay_hoan_thanh = fields.Date(string='Ngày hoàn thành thực tế', readonly=True)
    so_ngay_con_lai = fields.Integer(string='Số ngày còn lại',
                                     compute='_compute_so_ngay_con_lai')

    priority = fields.Selection([
        ('low', 'Thấp'),
        ('medium', 'Trung bình'),
        ('high', 'Cao'),
    ], string='Mức ưu tiên', default='medium', tracking=True)

    state = fields.Selection([
        ('new', 'Mới tạo'),
        ('doing', 'Đang xử lý'),
        ('done', 'Hoàn thành'),
        ('overdue', 'Quá hạn'),
        ('cancel', 'Hủy'),
    ], string='Trạng thái', default='new', tracking=True,
       group_expand='_group_expand_state')

    description = fields.Text(string='Mô tả công việc')
    result = fields.Text(string='Kết quả xử lý')
    nguon_cong_viec = fields.Selection([
        ('manual', 'Tạo thủ công'),
        ('auto', 'Tự động từ hệ thống'),
    ], string='Nguồn tạo', default='manual', readonly=True)

    def _group_expand_state(self, states, domain, order=None):
        return [key for key, val in self._fields['state'].selection]

    @api.depends('deadline')
    def _compute_so_ngay_con_lai(self):
        for rec in self:
            if rec.deadline:
                rec.so_ngay_con_lai = (rec.deadline - date.today()).days
            else:
                rec.so_ngay_con_lai = 0

    @api.model
    def create(self, vals):
        if vals.get('ma_cong_viec', 'New') == 'New':
            vals['ma_cong_viec'] = self.env['ir.sequence'].next_by_code(
                'cong_viec.task') or 'New'
        record = super(CongViecTask, self).create(vals)
        # MỨC 2: KH mới có task -> chuyển sang 'Đang chăm sóc'
        if record.customer_id and record.customer_id.state == 'new':
            record.customer_id.write({'state': 'care'})
        return record

    def write(self, vals):
        res = super(CongViecTask, self).write(vals)
        # MỨC 2: đổi trạng thái -> đồng bộ KH
        if 'state' in vals:
            for rec in self:
                if not rec.customer_id:
                    continue
                if vals['state'] == 'done':
                    rec.ngay_hoan_thanh = fields.Date.today()
                    rec._check_customer_state_after_done()
                elif vals['state'] == 'cancel':
                    rec._check_customer_state_after_done()
        return res

    def _check_customer_state_after_done(self):
        """Khi 1 task done/cancel, kiểm tra lại KH:
        - Nếu tất cả task done -> KH = 'Đã ký hợp đồng'
        """
        for rec in self:
            customer = rec.customer_id
            if not customer:
                continue
            all_tasks = customer.task_ids
            if not all_tasks:
                continue
            open_tasks = all_tasks.filtered(
                lambda t: t.state in ('new', 'doing', 'overdue'))
            done_tasks = all_tasks.filtered(lambda t: t.state == 'done')

            if not open_tasks and done_tasks:
                if customer.state != 'contracted':
                    customer.write({'state': 'contracted'})

    def action_start(self):
        for rec in self:
            rec.state = 'doing'

    def action_done(self):
        for rec in self:
            rec.write({'state': 'done',
                       'ngay_hoan_thanh': fields.Date.today(),
                       'result': rec.result or 'Hoàn thành'})

    def action_cancel(self):
        for rec in self:
            rec.write({'state': 'cancel'})

    def action_reset_to_new(self):
        for rec in self:
            rec.write({'state': 'new', 'ngay_hoan_thanh': False})

    def action_create_quote_task(self):
        """Tạo nhanh task gửi báo giá từ form KH/task."""
        self.ensure_one()
        if self._name == 'qlkh.customer':
            customer = self
        else:
            customer = self.customer_id
        if not customer:
            return False
        task = self.env['cong_viec.task'].create({
            'name': 'Gửi báo giá cho ' + (customer.name or 'khách hàng'),
            'customer_id': customer.id,
            'employee_id': customer.employee_id.id if customer.employee_id else False,
            'deadline': fields.Date.today() + timedelta(days=3),
            'priority': 'high',
            'nguon_cong_viec': 'auto',
            'description': 'Task tự động tạo từ nút "Tạo task báo giá" trên hồ sơ KH.',
        })
        return {
            'type': 'ir.actions.act_window',
            'name': 'Công việc báo giá',
            'res_model': 'qlkh.task',
            'view_mode': 'form',
            'res_id': task.id,
        }

    @api.model
    def check_overdue_tasks(self):
        """Cron hằng ngày quét task quá hạn, chuyển state='overdue'."""
        today = date.today()
        tasks = self.search([
            ('deadline', '<', today),
            ('state', 'not in', ['done', 'cancel', 'overdue']),
        ])
        for task in tasks:
            task.state = 'overdue'
            try:
                task._send_telegram_reminder(overdue=True)
            except Exception:
                pass
        return True

    @api.model
    def send_soon_due_reminders(self):
        """Cron quét task sắp đến hạn (1-2 ngày) gửi Telegram nhắc trước."""
        today = date.today()
        for delta in (1, 2):
            target = today + timedelta(days=delta)
            tasks = self.search([
                ('deadline', '=', target),
                ('state', 'in', ['new', 'doing']),
            ])
            for task in tasks:
                try:
                    task._send_telegram_reminder(overdue=False, days_left=delta)
                except Exception:
                    pass
        return True

    def _send_telegram_reminder(self, overdue=False, days_left=0):
        """Gửi thông báo Telegram nếu nhân viên có telegram_chat_id.

        Model `qlkh.telegram` thuộc module `quan_ly_khach_hang`.
        """
        self.ensure_one()
        ICP = self.env['ir.config_parameter'].sudo()
        bot_token = ICP.get_param('qlkh.telegram_bot_token')
        if not bot_token:
            return False
        employee = self.employee_id
        if not employee or not employee.telegram_chat_id:
            return False
        if overdue:
            msg = f"[QUÁ HẠN] Công việc '{self.name}' (KH: {self.customer_id.name}) đã quá hạn!"
        else:
            msg = f"[SẮP ĐẾN HẠN] Công việc '{self.name}' còn {days_left} ngày (deadline: {self.deadline})"
        return self.env['qlkh.telegram'].sudo().send_message(
            bot_token, employee.telegram_chat_id, msg)