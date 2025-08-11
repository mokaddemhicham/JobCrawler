# Job Scraper with Telegram Notifications

A Python application that scrapes engineering job postings from emploi-public.ma and sends notifications via Telegram.

## Features

- 🔍 **Smart Scraping**: Uses XPath and BeautifulSoup for reliable data extraction
- 📱 **Telegram Integration**: Sends formatted job updates to your Telegram chat
- 🕐 **Automated Scheduling**: Cron job support for regular updates
- 💾 **Data Management**: Saves jobs in CSV and JSON formats
- 🔄 **Duplicate Detection**: Only notifies about new jobs
- 📊 **Summary Statistics**: Provides job statistics and summaries

## Quick Setup

1. **Clone/Download** the files to your server
2. **Run setup script**:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **Configure Telegram**:
   - Create a Telegram bot via [@BotFather](https://t.me/botfather)
   - Get your chat ID from [@userinfobot](https://t.me/userinfobot)
   - Edit `config.py` and set your bot token and chat ID

4. **Test the setup**:
   ```bash
   source venv/bin/activate
   python main.py test
   ```

5. **Setup automated scraping**:
   ```bash
   chmod +x setup_cron.sh
   ./setup_cron.sh
   ```

## Usage

### Manual Commands

```bash
# Activate virtual environment first
source venv/bin/activate

# Run full scraping session
python main.py full

# Check for new jobs and send Telegram notification
python main.py update

# Test Telegram connection
python main.py test

# Show help
python main.py help
```

### Automated Scheduling

The cron job automatically:
1. Checks for new jobs
2. Compares with previous results
3. Sends Telegram notification if new jobs found
4. Logs all activity

## File Structure

```
JobSeeker/
├── main.py              # Main application
├── scraper.py           # Job scraping logic
├── data_manager.py      # Data handling and formatting
├── telegram_notifier.py # Telegram integration
├── config.py            # Configuration settings
├── requirements.txt     # Python dependencies
├── setup.sh            # Setup script
├── setup_cron.sh       # Cron job setup
├── data/               # Job data files (CSV/JSON)
├── logs/               # Log files
└── venv/               # Python virtual environment
```

## Configuration

Edit `config.py` to customize:
- Scraping parameters (pages, delays)
- Telegram settings
- File paths
- XPath selectors

## Telegram Bot Setup

1. **Create Bot**:
   - Message [@BotFather](https://t.me/botfather)
   - Send `/newbot`
   - Follow instructions to get your bot token

2. **Get Chat ID**:
   - Message [@userinfobot](https://t.me/userinfobot)
   - Copy your chat ID

3. **Configure**:
   ```python
   # In config.py
   TELEGRAM_BOT_TOKEN = 'your_bot_token_here'
   TELEGRAM_CHAT_ID = 'your_chat_id_here'
   ```

## Monitoring

- **View logs**: `tail -f logs/main.log`
- **Cron logs**: `tail -f logs/cron.log`
- **Check cron jobs**: `crontab -l`

## Troubleshooting

### Common Issues

1. **SSL Certificate Error**:
   - The script disables SSL verification for the target site
   - This is handled automatically

2. **No Jobs Found**:
   - Check if the website structure changed
   - Update XPath selectors in `config.py`

3. **Telegram Not Working**:
   - Verify bot token and chat ID
   - Test with `python main.py test`

4. **Cron Job Not Running**:
   - Check cron service: `sudo systemctl status cron`
   - Verify cron job: `crontab -l`
   - Check logs: `tail -f logs/cron.log`

### Getting Help

- Check log files in the `logs/` directory
- Test individual components with the test commands
- Verify all dependencies are installed in the virtual environment

## Data Format

Jobs are saved with the following fields:
- `title`: Job title
- `organization`: Hiring organization
- `positions_available`: Number of positions
- `deadline`: Application deadline
- `competition_date`: Competition/exam date
- `announcement_type`: Type of announcement
- `online_application`: Online application status
- `url`: Link to job details
- `scraped_at`: Timestamp when scraped

## License

This project is for educational and personal use only. Please respect the website's robots.txt and terms of service.
