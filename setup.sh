#!/bin/bash
# Setup script for Job Scraper with Telegram notifications

echo "🔧 Setting up Job Scraper with Telegram notifications..."

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p /home/ubuntu/automation/JobSeeker/data
mkdir -p /home/ubuntu/automation/JobSeeker/logs

# Create requirements.txt
echo "📦 Creating requirements.txt..."
cat > /home/ubuntu/automation/JobSeeker/requirements.txt << EOF
requests>=2.28.0
beautifulsoup4>=4.11.0
pandas>=1.5.0
lxml>=4.9.0
urllib3>=1.26.0
EOF

# Install dependencies in virtual environment
echo "🐍 Installing Python dependencies..."
cd /home/ubuntu/automation/JobSeeker
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

echo "✅ Setup completed!"
echo ""
echo "📋 Next steps:"
echo "1. Edit config.py to set your Telegram bot token and chat ID"
echo "2. Test the setup: python main.py test"
echo "3. Run a full scrape: python main.py full"
echo "4. Set up cron job: ./setup_cron.sh"
echo ""
echo "📖 Configuration:"
echo "• Bot Token: Set TELEGRAM_BOT_TOKEN in config.py"
echo "• Chat ID: Set TELEGRAM_CHAT_ID in config.py"
echo "• Or use environment variables:"
echo "  export TELEGRAM_BOT_TOKEN='your_token_here'"
echo "  export TELEGRAM_CHAT_ID='your_chat_id_here'"
