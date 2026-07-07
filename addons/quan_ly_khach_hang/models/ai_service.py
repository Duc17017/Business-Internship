# -*- coding: utf-8 -*-
"""Mức 3 - Tích hợp AI/LLM.

Module này cung cấp các phương thức:
- summary(): tóm tắt trạng thái toàn hệ thống HRM + QLKH.
- ask(question): trả lời câu hỏi dựa trên dữ liệu thực tế trong DB.

Vì môi trường BTL không bắt buộc phải có API key thật của OpenAI/Claude,
AI service sẽ tạo câu trả lời dạng rule-based từ dữ liệu Odoo.
Người dùng có thể cấu hình OPENAI_API_KEY trong System Parameters
để dùng API thật (tùy chọn, không bắt buộc cho điểm Mức 3).
"""
import logging
import json
import urllib.parse
import urllib.request

from odoo import models, fields, api

_logger = logging.getLogger(__name__)


class QLKHAI(models.AbstractModel):
    _name = 'qlkh.ai'
    _description = 'AI Service - Hiểu hệ thống HRM + QLKH'

    @api.model
    def summary(self):
        """Trả về JSON mô tả trạng thái toàn hệ thống.

        Output dùng làm input cho frontend dashboard và cho LLM (nếu có).
        Bao gồm dữ liệu HRM + QLKH + Văn bản + Chấm công/Lương (nếu các
        module tương ứng đã cài).
        """
        NV = self.env['nhan_vien']
        KH = self.env['qlkh.customer']
        CV = self.env['cong_viec.task']

        employees = NV.search([])
        customers = KH.search([])
        tasks = CV.search([])

        tasks_by_state = {}
        for t in tasks:
            tasks_by_state.setdefault(t.state, 0)
            tasks_by_state[t.state] += 1

        customers_by_state = {}
        for c in customers:
            customers_by_state.setdefault(c.state, 0)
            customers_by_state[c.state] += 1

        employees_by_dept = {}
        for e in employees:
            dept = e.phong_ban_id.ten_phong_ban if e.phong_ban_id else 'Chưa phân phòng'
            employees_by_dept.setdefault(dept, 0)
            employees_by_dept[dept] += 1

        top_employees = []
        for e in employees:
            emp_tasks = tasks.filtered(lambda t: t.employee_id.id == e.id)
            if emp_tasks:
                top_employees.append({
                    'name': e.ho_ten or e.ten or e.ma_dinh_danh,
                    'ma_dinh_danh': e.ma_dinh_danh,
                    'so_task': len(emp_tasks),
                    'so_task_done': len(emp_tasks.filtered(lambda t: t.state == 'done')),
                    'so_task_overdue': len(emp_tasks.filtered(lambda t: t.state == 'overdue')),
                })
        top_employees.sort(key=lambda x: x['so_task'], reverse=True)

        overdue_tasks = tasks.filtered(lambda t: t.state == 'overdue')
        summary = {
            'tong_nhan_vien': len(employees),
            'tong_khach_hang': len(customers),
            'tong_cong_viec': len(tasks),
            'tong_task_qua_han': len(overdue_tasks),
            'task_theo_trang_thai': tasks_by_state,
            'khach_hang_theo_trang_thai': customers_by_state,
            'nhan_vien_theo_phong_ban': employees_by_dept,
            'top_nhan_vien': top_employees[:5],
            'danh_sach_task_qua_han': [
                {
                    'ma': t.ma_cong_viec,
                    'ten': t.name,
                    'khach_hang': t.customer_id.name,
                    'nhan_vien': t.employee_id.ho_ten if t.employee_id else None,
                    'deadline': str(t.deadline) if t.deadline else None,
                } for t in overdue_tasks[:20]
            ],
        }

        # Mở rộng: nếu module Văn bản đã cài -> bổ sung thống kê
        if 'van_ban_den' in self.env:
            VBD = self.env['van_ban_den']
            vb_den_all = VBD.search([])
            vb_den_by_state = {}
            for v in vb_den_all:
                vb_den_by_state.setdefault(v.trang_thai, 0)
                vb_den_by_state[v.trang_thai] += 1
            vb_den_overdue = vb_den_all.filtered(
                lambda v: v.trang_thai == 'qua_han')
            summary['tong_vb_den'] = len(vb_den_all)
            summary['tong_vb_den_qua_han'] = len(vb_den_overdue)
            summary['vb_den_theo_trang_thai'] = vb_den_by_state
        if 'van_ban_di' in self.env:
            VBI = self.env['van_ban_di']
            vb_di_all = VBI.search([])
            vb_di_by_state = {}
            for v in vb_di_all:
                vb_di_by_state.setdefault(v.trang_thai, 0)
                vb_di_by_state[v.trang_thai] += 1
            summary['tong_vb_di'] = len(vb_di_all)
            summary['vb_di_theo_trang_thai'] = vb_di_by_state

        # Mở rộng: nếu module Chấm công/Lương đã cài
        if 'hr_phieu_luong' in self.env:
            PL = self.env['hr_phieu_luong']
            phieu_luong = PL.search([])
            tong_thuc_linh = sum(phieu_luong.mapped('thuc_linh'))
            summary['tong_phieu_luong'] = len(phieu_luong)
            summary['tong_thuc_linh'] = int(tong_thuc_linh)
            pl_by_state = {}
            for p in phieu_luong:
                pl_by_state.setdefault(p.trang_thai, 0)
                pl_by_state[p.trang_thai] += 1
            summary['phieu_luong_theo_trang_thai'] = pl_by_state
        if 'hr_cham_cong' in self.env:
            CC = self.env['hr_cham_cong']
            cham_cong = CC.search([])
            tong_ot = sum(cham_cong.mapped('so_gio_tang_ca'))
            summary['tong_bang_cham_cong'] = len(cham_cong)
            summary['tong_gio_ot'] = tong_ot

        return summary

    @api.model
    def summary_human(self):
        """Trả về bản tóm tắt dạng text tiếng Việt để hiển thị trong UI."""
        s = self.summary()
        lines = [
            "=== TÓM TẮT HỆ THỐNG HRM + QLKH ===",
            f"Tổng nhân viên: {s['tong_nhan_vien']}",
            f"Tổng khách hàng: {s['tong_khach_hang']}",
            f"Tổng công việc: {s['tong_cong_viec']}",
            f"Số task quá hạn: {s['tong_task_qua_han']}",
            "",
            "-- Công việc theo trạng thái --",
        ]
        for st, cnt in s['task_theo_trang_thai'].items():
            lines.append(f"  + {st}: {cnt}")
        lines.append("-- Khách hàng theo trạng thái --")
        for st, cnt in s['khach_hang_theo_trang_thai'].items():
            lines.append(f"  + {st}: {cnt}")
        lines.append("-- Top nhân viên theo số task --")
        for e in s['top_nhan_vien']:
            lines.append(
                f"  + {e['name']} ({e['ma_dinh_danh']}): "
                f"{e['so_task']} task, done={e['so_task_done']}, "
                f"overdue={e['so_task_overdue']}")
        if s['danh_sach_task_qua_han']:
            lines.append(f"-- {len(s['danh_sach_task_qua_han'])} task quá hạn gần nhất --")
            for t in s['danh_sach_task_qua_han'][:10]:
                lines.append(
                    f"  ! [{t['ma']}] {t['ten']} - KH: {t['khach_hang']} - "
                    f"Deadline: {t['deadline']}")
        return "\n".join(lines)

    @api.model
    def ask(self, question):
        """Trả lời câu hỏi dựa trên dữ liệu trong DB.

        Hỗ trợ các intent cơ bản:
        - bao nhiêu / tổng / số lượng -> đếm record
        - quá hạn / overdue -> liệt kê task quá hạn
        - nhân viên / phòng ban -> thống kê NV
        - khách hàng / tiềm năng -> thống kê KH
        - tóm tắt -> summary
        Nếu cấu hình OPENAI_API_KEY, sẽ gọi API thật; nếu không thì
        dùng rule-based trả lời (đủ để demo Mức 3).
        """
        question = (question or '').strip().lower()
        if not question:
            return "Vui lòng nhập câu hỏi."

        # 1. Thử gọi OpenAI nếu cấu hình
        ICP = self.env['ir.config_parameter'].sudo()
        openai_key = ICP.get_param('qlkh.openai_api_key')
        if openai_key:
            ai_answer = self._call_openai(openai_key, question)
            if ai_answer:
                return ai_answer

        # 2. Rule-based fallback
        s = self.summary()
        if any(kw in question for kw in ('tóm tắt', 'tom tat', 'summary', 'tổng quan', 'tong quan')):
            return self.summary_human()
        if 'quá hạn' in question or 'qua han' in question or 'overdue' in question:
            if not s['danh_sach_task_qua_han']:
                return "Hiện không có task nào quá hạn."
            lines = [f"Có {s['tong_task_qua_han']} task đang quá hạn:"]
            for t in s['danh_sach_task_qua_han'][:10]:
                lines.append(
                    f"- [{t['ma']}] {t['ten']} | KH: {t['khach_hang']} | "
                    f"NV: {t['nhan_vien'] or 'Chưa giao'} | "
                    f"Deadline: {t['deadline']}")
            return "\n".join(lines)
        if 'nhân viên' in question or 'nhan vien' in question or 'phòng ban' in question:
            lines = [f"Hệ thống có {s['tong_nhan_vien']} nhân viên, phân bổ:"]
            for pb, cnt in s['nhan_vien_theo_phong_ban'].items():
                lines.append(f"- {pb}: {cnt} người")
            return "\n".join(lines)
        if 'khách hàng' in question or 'khach hang' in question:
            lines = [f"Hệ thống có {s['tong_khach_hang']} khách hàng:"]
            for st, cnt in s['khach_hang_theo_trang_thai'].items():
                lines.append(f"- {st}: {cnt}")
            return "\n".join(lines)
        if 'công việc' in question or 'cong viec' in question or 'task' in question:
            lines = [f"Hệ thống có {s['tong_cong_viec']} công việc:"]
            for st, cnt in s['task_theo_trang_thai'].items():
                lines.append(f"- {st}: {cnt}")
            if s['danh_sach_task_qua_han']:
                lines.append("")
                lines.append("Các task quá hạn gần nhất:")
                for t in s['danh_sach_task_qua_han'][:5]:
                    lines.append(f"- {t['ten']} (KH: {t['khach_hang']})")
            return "\n".join(lines)
        if 'ai' in question or 'trợ lý' in question or 'tro ly' in question or 'hello' in question or 'xin chào' in question:
            return ("Xin chào! Tôi là trợ lý AI của hệ thống QLKH. "
                    "Bạn có thể hỏi: 'tóm tắt hệ thống', 'task quá hạn', "
                    "'số nhân viên', 'số khách hàng'.")

        return self.summary_human()

    @api.model
    def _call_openai(self, api_key, question):
        """Gọi OpenAI Chat Completion (tùy chọn)."""
        try:
            context = self.summary_human()
            prompt = (
                "Bạn là trợ lý AI cho hệ thống quản lý khách hàng của một "
                "công ty Việt Nam. Dưới đây là dữ liệu thực tế từ hệ thống:\n\n"
                + context + "\n\nCâu hỏi của người dùng: " + question +
                "\n\nTrả lời ngắn gọn bằng tiếng Việt, dựa trên dữ liệu trên."
            )
            data = json.dumps({
                'model': 'gpt-3.5-turbo',
                'messages': [{'role': 'user', 'content': prompt}],
                'max_tokens': 400,
                'temperature': 0.3,
            }).encode('utf-8')
            req = urllib.request.Request(
                'https://api.openai.com/v1/chat/completions',
                data=data,
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': 'Bearer ' + api_key,
                },
                method='POST',
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = json.loads(resp.read().decode('utf-8'))
                return body['choices'][0]['message']['content'].strip()
        except Exception as e:
            _logger.warning("OpenAI call failed: %s", str(e))
            return None
