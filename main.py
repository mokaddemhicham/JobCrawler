#!/usr/bin/env python3
"""
Main application for running the job scraper
"""

import sys
import os
import logging
from datetime import datetime, timedelta

# Load environment variables from .env file if it exists
def load_env_file():
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value

load_env_file()

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraper import JobScraper
from data_manager import DataManager
from telegram_notifier import TelegramNotifier
from config import LOGS_DIR, MAX_PAGES, DELAY_BETWEEN_REQUESTS

# Ensure logs directory exists
os.makedirs(LOGS_DIR, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOGS_DIR}/main.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class JobScraperApp:
    def __init__(self):
        self.scraper = JobScraper()
        self.data_manager = DataManager()
        self.telegram = TelegramNotifier()
        
    def run_full_scrape(self):
        """Run a complete scraping session"""
        logger.info("Starting full job scraping session")
        
        try:
            # Scrape jobs
            jobs = self.scraper.scrape_jobs(
                max_pages=MAX_PAGES,
                delay=DELAY_BETWEEN_REQUESTS
            )
            
            if not jobs:
                logger.warning("No jobs found during scraping")
                return []
                
            # Save data
            csv_file = self.data_manager.save_to_csv(jobs)
            json_file = self.data_manager.save_to_json(jobs)
            
            logger.info(f"Scraping completed. Found {len(jobs)} jobs")
            logger.info(f"Data saved to: {csv_file}, {json_file}")
            
            return jobs
            
        except Exception as e:
            logger.error(f"Error during full scrape: {e}")
            return []
            
    def run_update_check(self, hours_back=24):
        """Run scraping and check for new jobs since last check"""
        logger.info(f"Checking for new jobs in the last {hours_back} hours")
        
        try:
            # Get previous jobs
            previous_jobs = self.data_manager.load_latest_jobs()
            previous_titles = set(job.get('title', '') for job in previous_jobs)
            
            # Scrape current jobs
            current_jobs = self.scraper.scrape_jobs(
                max_pages=MAX_PAGES,
                delay=DELAY_BETWEEN_REQUESTS
            )
            
            if not current_jobs:
                logger.warning("No current jobs found")
                return []
                
            # Find new jobs
            new_jobs = [
                job for job in current_jobs 
                if job.get('title', '') not in previous_titles
            ]
            
            # Save current data
            self.data_manager.save_to_csv(current_jobs)
            self.data_manager.save_to_json(current_jobs)
            
            logger.info(f"Found {len(new_jobs)} new jobs out of {len(current_jobs)} total")
            
            return new_jobs
            
        except Exception as e:
            logger.error(f"Error during update check: {e}")
            return []
            
    def send_telegram_update(self, jobs):
        """Send job update via Telegram"""
        if not jobs:
            message = "🔍 No new engineering jobs found in the latest check."
        else:
            message = self.data_manager.format_jobs_for_telegram(jobs)
            
        success = self.telegram.send_message(message)
        
        if success:
            logger.info("Telegram notification sent successfully")
        else:
            logger.error("Failed to send Telegram notification")
            
        return success
        
    def test_telegram(self):
        """Test Telegram connection"""
        logger.info("Testing Telegram connection...")
        
        if self.telegram.test_connection():
            test_message = f"🤖 Job Scraper Test\n\nConnection successful at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            return self.telegram.send_message(test_message)
        else:
            return False

def main():
    """Main function"""
    app = JobScraperApp()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == 'full':
            # Full scraping session
            jobs = app.run_full_scrape()
            if jobs:
                summary = app.data_manager.get_job_summary(jobs)
                print(f"\n=== SCRAPING SUMMARY ===")
                print(f"Total jobs found: {summary['total_jobs']}")
                print(f"Jobs with URLs: {summary['jobs_with_urls']}")
                print(f"Unique organizations: {summary['unique_organizations']}")
                
        elif command == 'update':
            # Check for updates and send to Telegram
            new_jobs = app.run_update_check()
            app.send_telegram_update(new_jobs)
            
        elif command == 'test':
            # Test Telegram connection
            if app.test_telegram():
                print("✅ Telegram test successful")
            else:
                print("❌ Telegram test failed")
                
        elif command == 'help':
            print("Available commands:")
            print("  full   - Run full scraping session")
            print("  update - Check for new jobs and send Telegram notification")
            print("  test   - Test Telegram connection")
            print("  help   - Show this help message")
            
        else:
            print(f"Unknown command: {command}")
            print("Use 'python main.py help' for available commands")
            
    else:
        # Default: run update check
        new_jobs = app.run_update_check()
        app.send_telegram_update(new_jobs)

if __name__ == "__main__":
    main()
