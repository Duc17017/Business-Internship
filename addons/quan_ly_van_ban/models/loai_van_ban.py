# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LoaiVanBan(models.Model):
    _name = 'loai_van_ban'
    _description = 'Bảng chứa thông tin loại văn bản'
    _rec_name = 'ten_loai_van_ban'
    _order = 'ma_loai_van_ban asc'

    ma_loai_van_ban = fields.Char("Mã loại văn bản", required=True)
    ten_loai_van_ban = fields.Char("Tên loại văn bản", required=True)
    mo_ta = fields.Text("Mô tả")
    so_luong_van_ban_den = fields.Integer(
        "Số văn bản đến",
        compute='_compute_count'
    )
    so_luong_van_ban_di = fields.Integer(
        "Số văn bản đi",
        compute='_compute_count'
    )

    _sql_constraints = [
        ('ma_loai_van_ban_unique', 'unique(ma_loai_van_ban)',
         'Mã loại văn bản phải là duy nhất')
    ]

    def _compute_count(self):
        VanBanDen = self.env['van_ban_den']
        VanBanDi = self.env['van_ban_di']
        for rec in self:
            rec.so_luong_van_ban_den = VanBanDen.search_count(
                [('loai_van_ban_id', '=', rec.id)])
            rec.so_luong_van_ban_di = VanBanDi.search_count(
                [('loai_van_ban_id', '=', rec.id)])

    @api.constrains('ma_loai_van_ban')
    def _check_ma_loai(self):
        for rec in self:
            if not rec.ma_loai_van_ban.strip():
                raise ValidationError("Mã loại văn bản không được để trống")