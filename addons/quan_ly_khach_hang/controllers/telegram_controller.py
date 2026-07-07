# -*- coding: utf-8 -*-
import json
import logging

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class QLKHTelegramController(http.Controller):
    """HTTP API Telegram - Mức 3 (External API integration).

    Endpoint:
    - POST /qlkh/telegram/test : gửi tin nhắn test tới 1 chat_id
    - POST /qlkh/telegram/webhook : webhook Telegram (nếu cần hai chiều)
    - GET  /qlkh/telegram/status : kiểm tra trạng thái cấu hình
    """

    @http.route('/qlkh/telegram/test', type='json', auth='public',
                csrf=False, methods=['POST'])
    def telegram_test(self, chat_id=None, text=None, **kwargs):
        if not chat_id or not text:
            return {'error': 'Thiếu chat_id hoặc text'}
        ICP = request.env['ir.config_parameter'].sudo()
        bot_token = ICP.get_param('qlkh.telegram_bot_token')
        if not bot_token:
            return {'error': 'Chưa cấu hình bot_token trong System Parameters '
                             '(key: qlkh.telegram_bot_token)'}
        result = request.env['qlkh.telegram'].sudo().send_message(
            bot_token, chat_id, text)
        return {'sent': result, 'chat_id': chat_id, 'text': text}

    @http.route('/qlkh/telegram/status', type='http', auth='public',
                website=True, csrf=False, methods=['GET'])
    def telegram_status(self, **kwargs):
        ICP = request.env['ir.config_parameter'].sudo()
        bot_token = ICP.get_param('qlkh.telegram_bot_token') or ''
        return request.make_response(
            json.dumps({
                'bot_token_configured': bool(bot_token),
                'bot_token_masked': (bot_token[:6] + '...' + bot_token[-4:]) if bot_token else None,
            }, ensure_ascii=False),
            headers=[('Content-Type', 'application/json; charset=utf-8')],
        )

    @http.route('/qlkh/telegram/webhook', type='json', auth='public',
                csrf=False, methods=['POST'])
    def telegram_webhook(self, **payload):
        """Webhook nhận tin nhắn từ Telegram - có thể mở rộng để phản hồi
        hai chiều. Hiện tại chỉ log lại."""
        _logger.info("Telegram webhook payload: %s", payload)
        return {'ok': True}
