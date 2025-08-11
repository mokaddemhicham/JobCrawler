#!/usr/bin/env python3
"""
Telegram Bot for sending job notifications
"""

import requests
import logging
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

logger = logging.getLogger(__name__)

class TelegramNotifier:
    def __init__(self, bot_token=TELEGRAM_BOT_TOKEN, chat_id=TELEGRAM_CHAT_ID):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        
    def send_message(self, message, parse_mode='Markdown'):
        """Send a message to Telegram"""
        if not self.bot_token or self.bot_token == 'YOUR_BOT_TOKEN_HERE':
            logger.error("Telegram bot token not configured")
            return False
            
        if not self.chat_id or self.chat_id == 'YOUR_CHAT_ID_HERE':
            logger.error("Telegram chat ID not configured")
            return False
            
        url = f"{self.base_url}/sendMessage"
        
        # Split long messages
        if len(message) > 4096:
            return self._send_long_message(message, parse_mode)
            
        payload = {
            'chat_id': self.chat_id,
            'text': message,
            'parse_mode': parse_mode,
            'disable_web_page_preview': True
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            logger.info("Message sent successfully to Telegram")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send Telegram message: {e}")
            return False
            
    def _send_long_message(self, message, parse_mode):
        """Split and send long messages"""
        chunks = self._split_message(message, 4096)
        success = True
        
        for i, chunk in enumerate(chunks):
            if i > 0:
                chunk = f"📄 *Continued ({i+1}/{len(chunks)})*\n\n" + chunk
            result = self.send_message(chunk, parse_mode)
            if not result:
                success = False
                
        return success
        
    def _split_message(self, message, max_length):
        """Split message into chunks"""
        if len(message) <= max_length:
            return [message]
            
        chunks = []
        current_chunk = ""
        
        for line in message.split('\n'):
            if len(current_chunk) + len(line) + 1 <= max_length:
                current_chunk += line + '\n'
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = line + '\n'
                
        if current_chunk:
            chunks.append(current_chunk.strip())
            
        return chunks
        
    def send_file(self, file_path, caption=""):
        """Send a file to Telegram"""
        if not self.bot_token or self.bot_token == 'YOUR_BOT_TOKEN_HERE':
            logger.error("Telegram bot token not configured")
            return False
            
        url = f"{self.base_url}/sendDocument"
        
        try:
            with open(file_path, 'rb') as file:
                payload = {
                    'chat_id': self.chat_id,
                    'caption': caption
                }
                files = {'document': file}
                
                response = requests.post(url, data=payload, files=files, timeout=30)
                response.raise_for_status()
                logger.info(f"File {file_path} sent successfully to Telegram")
                return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send file to Telegram: {e}")
            return False
        except FileNotFoundError:
            logger.error(f"File not found: {file_path}")
            return False
            
    def test_connection(self):
        """Test the Telegram bot connection"""
        url = f"{self.base_url}/getMe"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('ok'):
                bot_info = data.get('result', {})
                logger.info(f"Telegram bot connected: @{bot_info.get('username', 'unknown')}")
                return True
            else:
                logger.error("Telegram bot connection failed")
                return False
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to test Telegram connection: {e}")
            return False
