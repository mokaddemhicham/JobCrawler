#!/usr/bin/env python3
"""
Data Manager - Handle saving and loading job data
"""

import pandas as pd
import json
import os
from datetime import datetime
import logging
from config import DATA_DIR, JOB_FIELDS

logger = logging.getLogger(__name__)

class DataManager:
    def __init__(self):
        # Ensure data directory exists
        os.makedirs(DATA_DIR, exist_ok=True)
        
    def save_to_csv(self, jobs, filename=None):
        """Save jobs to CSV file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{DATA_DIR}/morocco_engineering_jobs_{timestamp}.csv"
            
        if not jobs:
            logger.warning("No jobs to save")
            return None
            
        df = pd.DataFrame(jobs)
        df.to_csv(filename, index=False, encoding='utf-8')
        logger.info(f"Jobs saved to {filename}")
        return filename
        
    def save_to_json(self, jobs, filename=None):
        """Save jobs to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{DATA_DIR}/morocco_engineering_jobs_{timestamp}.json"
            
        if not jobs:
            logger.warning("No jobs to save")
            return None
            
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
        logger.info(f"Jobs saved to {filename}")
        return filename
        
    def load_latest_jobs(self, format='json'):
        """Load the most recent job data file"""
        if format == 'json':
            pattern = "morocco_engineering_jobs_*.json"
            load_func = self._load_json
        else:
            pattern = "morocco_engineering_jobs_*.csv" 
            load_func = self._load_csv
            
        files = [f for f in os.listdir(DATA_DIR) if f.startswith('morocco_engineering_jobs_')]
        if not files:
            return []
            
        latest_file = max(files, key=lambda x: os.path.getctime(os.path.join(DATA_DIR, x)))
        return load_func(os.path.join(DATA_DIR, latest_file))
        
    def _load_json(self, filepath):
        """Load jobs from JSON file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading JSON file {filepath}: {e}")
            return []
            
    def _load_csv(self, filepath):
        """Load jobs from CSV file"""
        try:
            df = pd.read_csv(filepath)
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error loading CSV file {filepath}: {e}")
            return []
            
    def get_job_summary(self, jobs):
        """Generate summary statistics for jobs"""
        if not jobs:
            return "No jobs found"
            
        summary = {
            'total_jobs': len(jobs),
            'jobs_with_urls': sum(1 for job in jobs if job.get('url')),
            'jobs_with_organization': sum(1 for job in jobs if job.get('organization')),
            'unique_organizations': len(set(job.get('organization', '') for job in jobs if job.get('organization'))),
            'latest_scrape_time': max(job.get('scraped_at', '') for job in jobs) if jobs else 'N/A'
        }
        
        return summary
        
    def format_jobs_for_telegram(self, jobs, max_jobs=10):
        """Format jobs for Telegram message"""
        if not jobs:
            return "🔍 No new engineering jobs found."
            
        summary = self.get_job_summary(jobs)
        
        message = f"🔧 **Morocco Engineering Jobs Update**\n\n"
        message += f"📊 **Summary:**\n"
        message += f"• Total jobs: {summary['total_jobs']}\n"
        message += f"• Organizations: {summary['unique_organizations']}\n"
        message += f"• With URLs: {summary['jobs_with_urls']}\n\n"
        
        message += f"📋 **Latest Jobs (showing {min(len(jobs), max_jobs)} of {len(jobs)}):**\n\n"
        
        for i, job in enumerate(jobs[:max_jobs], 1):
            message += f"{i}. **{job.get('title', 'N/A')}**\n"
            if job.get('organization'):
                message += f"   🏢 {job.get('organization')}\n"
            if job.get('announcement_type'):
                message += f"   📢 {job.get('announcement_type')}\n"
            if job.get('url'):
                message += f"   🔗 [View Details]({job.get('url')})\n"
            message += "\n"
            
        if len(jobs) > max_jobs:
            message += f"... and {len(jobs) - max_jobs} more jobs\n"
            
        return message
