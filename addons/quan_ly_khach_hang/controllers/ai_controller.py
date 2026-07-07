# -*- coding: utf-8 -*-
import json
import logging

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class QLKHAIController(http.Controller):
    """HTTP API phục vụ Mức 3: AI hiểu toàn bộ hệ thống.

    Endpoint:
    - GET  /qlkh/ai/summary     : trả về JSON mô tả tổng quan hệ thống
    - POST /qlkh/ai/ask         : nhận câu hỏi, trả lời dựa trên dữ liệu DB
    - GET  /qlkh/ai/dashboard   : trang HTML dashboard AI
    """

    @http.route('/qlkh/ai/summary', type='http', auth='public',
                website=True, csrf=False, methods=['GET'])
    def ai_summary(self, **kwargs):
        try:
            data = request.env['qlkh.ai'].sudo().summary()
            return request.make_response(
                json.dumps(data, ensure_ascii=False, indent=2, default=str),
                headers=[('Content-Type', 'application/json; charset=utf-8')],
            )
        except Exception as e:
            _logger.exception("AI summary error")
            return request.make_response(
                json.dumps({'error': str(e)}, ensure_ascii=False),
                headers=[('Content-Type', 'application/json; charset=utf-8')],
                status=500,
            )

    @http.route('/qlkh/ai/ask', type='json', auth='public', csrf=False,
                methods=['POST'])
    def ai_ask(self, question=None, **kwargs):
        if not question:
            return {'error': 'Thiếu question'}
        try:
            answer = request.env['qlkh.ai'].sudo().ask(question)
            return {'question': question, 'answer': answer}
        except Exception as e:
            _logger.exception("AI ask error")
            return {'error': str(e)}

    @http.route('/qlkh/ai/ask_form', type='http', auth='public',
                website=True, csrf=False, methods=['POST'])
    def ai_ask_form(self, **post):
        question = post.get('question', '').strip()
        if not question:
            return request.redirect('/qlkh/ai/dashboard')
        try:
            answer = request.env['qlkh.ai'].sudo().ask(question)
        except Exception as e:
            answer = 'Lỗi: ' + str(e)
        return request.render('quan_ly_khach_hang.ai_dashboard_template', {
            'question': question,
            'answer': answer,
        })

    @http.route('/qlkh/ai/dashboard', type='http', auth='public',
                website=True, csrf=False, methods=['GET'])
    def ai_dashboard(self, **kwargs):
        try:
            data = request.env['qlkh.ai'].sudo().summary()
        except Exception as e:
            data = {'error': str(e)}
        return request.render('quan_ly_khach_hang.ai_dashboard_template', {
            'summary': data,
            'question': '',
            'answer': '',
        })
