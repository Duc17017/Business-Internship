# -*- coding: utf-8 -*-
import json
import logging
import urllib.parse
import urllib.request

from odoo import models, fields, api
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class QLKHTelegram(models.AbstractModel):
    """Service gửi tin nhắn Telegram - Mức 3 (External API).

    Model này thuộc loại abstract (không tạo bảng), chỉ chứa logic
    gọi API https://api.telegram.org/bot<TOKEN>/sendMessage.
    """
    _name = 'qlkh.telegram'
    _description = 'Telegram Service (External API)'

    @api.model
    def send_message(self, bot_token, chat_id, text):
        """Gửi 1 tin nhắn tới Telegram chat_id thông qua bot_token.

        :param bot_token: mã bot lấy từ BotFather
        :param chat_id: chat_id của user đã start bot
        :param text: nội dung tin nhắn
        :return: True nếu gửi thành công, False nếu lỗi
        """
        if not bot_token or not chat_id or not text:
            return False
        try:
            url = "https://api.telegram.org/bot{}/sendMessage".format(
                urllib.parse.quote(bot_token))
            data = urllib.parse.urlencode({
                'chat_id': chat_id,
                'text': text,
                'parse_mode': 'HTML',
            }).encode('utf-8')
            req = urllib.request.Request(url, data=data, method='POST')
            with urllib.request.urlopen(req, timeout=10) as resp:
                body = resp.read().decode('utf-8')
                payload = json.loads(body)
                if not payload.get('ok'):
                    _logger.warning("Telegram API trả về lỗi: %s", body)
                    return False
                _logger.info("Đã gửi Telegram tới %s: %s", chat_id, text[:60])
                return True
        except Exception as e:
            _logger.warning("Không gọi được Telegram API: %s", str(e))
            return False

    @api.model
    def send_bulk(self, bot_token, chat_ids, text):
        """Gửi cùng 1 nội dung tới nhiều chat_id."""
        if not isinstance(chat_ids, (list, tuple)):
            chat_ids = [chat_ids]
        results = []
        for cid in chat_ids:
            results.append(self.send_message(bot_token, cid, text))
        return results
