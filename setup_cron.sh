#!/bin/bash
# Cron job setup script

echo "⏰ Setting up cron job for automated job scraping..."

# Get the current directory
SCRIPT_DIR="/home/ubuntu/automation/JobSeeker"
PYTHON_PATH="$SCRIPT_DIR/venv/bin/python"
MAIN_SCRIPT="$SCRIPT_DIR/main.py"

# Create cron job script
echo "📝 Creating cron job script..."
cat > $SCRIPT_DIR/run_scraper.sh << EOF
#!/bin/bash
cd $SCRIPT_DIR
source venv/bin/activate
python main.py update >> logs/cron.log 2>&1
EOF

# Make it executable
chmod +x $SCRIPT_DIR/run_scraper.sh

echo "Available cron schedules:"
echo "1. Every 6 hours (recommended)"
echo "2. Every 12 hours"
echo "3. Daily at 9 AM"
echo "4. Every 2 hours (frequent)"
echo "5. Custom schedule"
echo ""
read -p "Choose schedule (1-5): " schedule_choice

case $schedule_choice in
    1)
        cron_schedule="0 */6 * * *"
        schedule_desc="every 6 hours"
        ;;
    2)
        cron_schedule="0 */12 * * *"
        schedule_desc="every 12 hours"
        ;;
    3)
        cron_schedule="0 9 * * *"
        schedule_desc="daily at 9 AM"
        ;;
    4)
        cron_schedule="0 */2 * * *"
        schedule_desc="every 2 hours"
        ;;
    5)
        echo "Enter custom cron schedule (e.g., '0 9,17 * * *' for 9 AM and 5 PM daily):"
        read -p "Cron schedule: " cron_schedule
        schedule_desc="custom schedule"
        ;;
    *)
        echo "Invalid choice. Using default: every 6 hours"
        cron_schedule="0 */6 * * *"
        schedule_desc="every 6 hours"
        ;;
esac

# Add to crontab
echo "⚙️ Adding cron job..."
(crontab -l 2>/dev/null; echo "$cron_schedule $SCRIPT_DIR/run_scraper.sh") | crontab -

echo "✅ Cron job setup completed!"
echo "📅 Schedule: $schedule_desc ($cron_schedule)"
echo "📁 Logs: $SCRIPT_DIR/logs/cron.log"
echo ""
echo "🔧 Useful commands:"
echo "• View cron jobs: crontab -l"
echo "• Remove cron job: crontab -e (then delete the line)"
echo "• View cron logs: tail -f $SCRIPT_DIR/logs/cron.log"
echo "• Test manually: $SCRIPT_DIR/run_scraper.sh"
