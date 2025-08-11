#!/usr/bin/env python3
"""
Configuration file for the Job Scraper
"""

import os
from datetime import datetime

# Base configuration
BASE_URL = "https://www.emploi-public.ma"
SEARCH_URL = "https://www.emploi-public.ma/fr/concours-liste?key_word=Ing%C3%A9nieur&stat=service_etat&corps=9917&region=0&datePicker=&date_from=&date_to=&procedure=0"

# Scraping settings
MAX_PAGES = 5
DELAY_BETWEEN_REQUESTS = 1
DELAY_BETWEEN_DETAILS = 0.5
TIMEOUT = 10

# Headers for requests
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

# File paths
DATA_DIR = "/home/ubuntu/automation/JobSeeker/data"
LOGS_DIR = "/home/ubuntu/automation/JobSeeker/logs"

# Telegram settings (REQUIRED: Set these environment variables)
# These should be set as environment variables for security
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

# Validate that required environment variables are set
if not TELEGRAM_BOT_TOKEN:
    print("⚠️  WARNING: TELEGRAM_BOT_TOKEN environment variable not set!")
    print("   Set it with: export TELEGRAM_BOT_TOKEN='your_bot_token'")
    
if not TELEGRAM_CHAT_ID:
    print("⚠️  WARNING: TELEGRAM_CHAT_ID environment variable not set!")
    print("   Set it with: export TELEGRAM_CHAT_ID='your_chat_id'")

# Job data structure
JOB_FIELDS = [
    'title',
    'organization', 
    'positions_available',
    'deadline',
    'competition_date',
    'announcement_type',
    'online_application',
    'url',
    'scraped_at'
]

# XPath selectors (simplified and working ones only)
XPATH_SELECTORS = {
    'job_count': "//div[contains(@class, 's-item') and contains(@class, 'col-12') and contains(@class, 'col-md-4')]",
    'title': "(//h2[@class='card-title'])[{}]/text()",
    'organization': "(//div[@class='card-text'])[{}]/text()[last()]",
    'url': "(//a[@class='card card-scale'])[{}]/@href",
    'announcement_type': "(//div[@class='card-type bg-blue'])[{}]/text()",
}

# CSS selectors for BeautifulSoup fallback
CSS_SELECTORS = {
    'job_container': 'div.s-item.col-12.col-md-4',
    'title': 'h2.card-title',
    'organization': 'div.card-text',
    'announcement_type': 'div.card-type.bg-blue',
    'url': 'a.card.card-scale',
}
