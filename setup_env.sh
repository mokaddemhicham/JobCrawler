#!/bin/bash
# Environment setup script for Job Scraper

echo "🔐 Setting up environment variables for Job Scraper"
echo ""

# Check if .env file exists
if [ -f ".env" ]; then
    echo "📁 .env file already exists. Loading existing variables..."
    source .env
else
    echo "📝 Creating new .env file from template..."
    cp .env.example .env
fi

# Function to read input securely
read_secret() {
    local prompt=$1
    local var_name=$2
    local current_value=${!var_name}
    
    if [ ! -z "$current_value" ]; then
        echo "Current $var_name: ${current_value:0:10}... (partially hidden)"
        read -p "Keep current value? (y/n): " keep
        if [ "$keep" = "y" ] || [ "$keep" = "Y" ]; then
            return
        fi
    fi
    
    read -p "$prompt: " new_value
    if [ ! -z "$new_value" ]; then
        # Update .env file
        if grep -q "^$var_name=" .env; then
            # Replace existing line
            sed -i "s|^$var_name=.*|$var_name=$new_value|" .env
        else
            # Add new line
            echo "$var_name=$new_value" >> .env
        fi
        export $var_name="$new_value"
        echo "✅ $var_name updated"
    fi
}

echo ""
echo "📱 Telegram Bot Configuration"
echo "   Get bot token from @BotFather on Telegram"
echo "   Get chat ID from @userinfobot on Telegram"
echo ""

# Read Telegram credentials
read_secret "Enter your Telegram Bot Token" "TELEGRAM_BOT_TOKEN"
read_secret "Enter your Telegram Chat ID" "TELEGRAM_CHAT_ID"

echo ""
echo "✅ Environment setup completed!"
echo ""
echo "📋 What's next:"
echo "1. Test Telegram connection: python main.py test"
echo "2. Run job scraper: python main.py update"
echo "3. Set up automation: ./setup_cron.sh"
echo ""
echo "🔒 Security notes:"
echo "• Your .env file is excluded from git (in .gitignore)"
echo "• Never commit your bot token to version control"
echo "• Environment variables are loaded automatically when you run the scripts"
echo ""

# Export variables for current session
if [ -f ".env" ]; then
    echo "Loading environment variables for current session..."
    set -a
    source .env
    set +a
fi
