#!/usr/bin/env python3
"""
Job Scraper Class - Main scraping functionality
"""

import requests
from bs4 import BeautifulSoup
import time
import logging
from urllib.parse import urljoin
from datetime import datetime
from lxml import html
import urllib3

from config import *

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOGS_DIR}/scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class JobScraper:
    def __init__(self):
        self.base_url = BASE_URL
        self.session = self._setup_session()
        self.jobs = []
        
    def _setup_session(self):
        """Setup requests session with proper configuration"""
        session = requests.Session()
        session.headers.update(HEADERS)
        session.verify = False
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        return session
        
    def get_page(self, url, timeout=TIMEOUT):
        """Fetch a webpage with error handling"""
        try:
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
            
    def parse_job_xpath(self, tree, job_index):
        """Parse individual job using XPath selectors"""
        job_data = {field: '' for field in JOB_FIELDS}
        job_data['scraped_at'] = datetime.now().isoformat()
        
        try:
            for field, xpath_template in XPATH_SELECTORS.items():
                if field == 'job_count':
                    continue
                    
                xpath = xpath_template.format(job_index)
                result = tree.xpath(xpath)
                
                if result:
                    if field == 'url':
                        job_data[field] = urljoin(self.base_url, result[0])
                    else:
                        job_data[field] = str(result[0]).strip()
                        
        except Exception as e:
            logger.debug(f"Error parsing job {job_index} with XPath: {e}")
            
        return job_data
        
    def parse_jobs_bs4(self, soup):
        """Parse jobs using BeautifulSoup as fallback"""
        jobs = []
        job_elements = soup.select(CSS_SELECTORS['job_container'])
        
        logger.info(f"Found {len(job_elements)} job elements with BeautifulSoup")
                
        for job_elem in job_elements:
            job_data = {field: '' for field in JOB_FIELDS}
            job_data['scraped_at'] = datetime.now().isoformat()
            
            try:
                # Extract basic information
                title_elem = job_elem.select_one(CSS_SELECTORS['title'])
                if title_elem:
                    job_data['title'] = title_elem.get_text(strip=True)
                
                org_elem = job_elem.select_one(CSS_SELECTORS['organization'])
                if org_elem:
                    job_data['organization'] = org_elem.get_text(strip=True)
                
                type_elem = job_elem.select_one(CSS_SELECTORS['announcement_type'])
                if type_elem:
                    job_data['announcement_type'] = type_elem.get_text(strip=True)
                
                link_elem = job_elem.select_one(CSS_SELECTORS['url'])
                if link_elem and link_elem.get('href'):
                    job_data['url'] = urljoin(self.base_url, link_elem.get('href'))
                
                if job_data['title']:  # Only add if we found a title
                    jobs.append(job_data)
                    
            except Exception as e:
                logger.error(f"Error parsing job element: {e}")
                continue
                
        return jobs
        
    def scrape_jobs(self, search_url=SEARCH_URL, max_pages=MAX_PAGES, delay=DELAY_BETWEEN_REQUESTS):
        """Main scraping function"""
        logger.info(f"Starting to scrape jobs from: {search_url}")
        
        page = 1
        while page <= max_pages:
            page_url = f"{search_url}&page={page}" if '?' in search_url else f"{search_url}?page={page}"
            logger.info(f"Scraping page {page}: {page_url}")
            
            response = self.get_page(page_url)
            if not response:
                logger.error(f"Failed to fetch page {page}")
                break
                
            # Try XPath first, then fallback to BeautifulSoup
            tree = html.fromstring(response.content)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            page_jobs = 0
            
            # Method 1: XPath
            try:
                job_elements_count = len(tree.xpath(XPATH_SELECTORS['job_count']))
                logger.info(f"Found {job_elements_count} job elements using XPath")
                
                for i in range(1, job_elements_count + 1):
                    job_data = self.parse_job_xpath(tree, i)
                    
                    if job_data['title']:
                        self.jobs.append(job_data)
                        page_jobs += 1
                        logger.info(f"Scraped job: {job_data['title']}")
                        
            except Exception as e:
                logger.error(f"XPath parsing failed: {e}")
                page_jobs = 0
            
            # Method 2: BeautifulSoup fallback
            if page_jobs == 0:
                logger.info("Falling back to BeautifulSoup parsing")
                bs4_jobs = self.parse_jobs_bs4(soup)
                
                for job_data in bs4_jobs:
                    self.jobs.append(job_data)
                    logger.info(f"Scraped job: {job_data['title']}")
                    
                page_jobs = len(bs4_jobs)
            
            if page_jobs == 0:
                logger.warning(f"No jobs found on page {page}, stopping")
                break
                
            page += 1
            time.sleep(delay)
            
        logger.info(f"Scraping completed. Total jobs found: {len(self.jobs)}")
        return self.jobs
        
    def get_latest_jobs(self, hours_back=24):
        """Filter jobs from the last X hours"""
        if not self.jobs:
            return []
            
        from datetime import timedelta
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        
        latest_jobs = []
        for job in self.jobs:
            job_time = datetime.fromisoformat(job['scraped_at'].replace('Z', '+00:00').replace('+00:00', ''))
            if job_time >= cutoff_time:
                latest_jobs.append(job)
                
        return latest_jobs
