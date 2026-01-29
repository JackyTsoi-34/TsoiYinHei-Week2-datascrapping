# Sentinel News Scraper - Starter Template
# Week 2: Data Acquisition
# Complete the TODOs to collect news articles respectfully.

import json
import os
import time

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "SentinelBot/1.0"}


class NewsScraper:
    def __init__(self, wait_seconds=1.0):
        self.wait_seconds = wait_seconds

    def fetch(self, url):
        # TODO: Fetch a URL with polite headers and basic error handling.
        # 1. Use requests.get with HEADERS and timeout
        # 2. Return response.text on success
        # 3. Print a helpful message and return None on failure
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None

    def parse(self, html, url):
        # TODO: Parse HTML and return a dictionary with title, content, and published date.
        # 1. Create BeautifulSoup object
        # 2. Try multiple selectors for title, content, and date
        # 3. Remove script/style tags from content
        # 4. Return a dictionary with keys: url, title, content, published
        soup = BeautifulSoup(html, 'html.parser')
        
        # Remove script and style tags
        for tag in soup(['script', 'style']):
            tag.decompose()
        
        # Try multiple selectors for title
        title = None
        for selector in ['h1', 'title', '.headline', '.title']:
            tag = soup.select_one(selector)
            if tag:
                title = tag.get_text(strip=True)
                break
        
        # Try multiple selectors for content
        content = None
        for selector in ['article', 'main', '.content', '.article-body', 'p']:
            tag = soup.select_one(selector)
            if tag:
                content = tag.get_text(strip=True)
                break
        
        # Try multiple selectors for published date
        published = None
        for selector in ['time', '.date', '.published', '.timestamp']:
            tag = soup.select_one(selector)
            if tag:
                published = tag.get_text(strip=True) or tag.get('datetime')
                break
        
        return {
            'url': url,
            'title': title,
            'content': content,
            'published': published
        }

    def is_valid(self, article):
        # TODO: Validate title, content length (>= 100), and URL format.
        # Check if title exists and is not empty
        if not article.get('title'):
            return False
        
        # Check if content exists and has at least 100 characters
        content = article.get('content', '')
        if not content or len(content) < 100:
            return False
        
        # Check if URL is valid (starts with http:// or https://)
        url = article.get('url', '')
        if not url or not (url.startswith('http://') or url.startswith('https://')):
            return False
        
        return True

    def scrape_many(self, urls):
        # TODO: Loop through URLs, wait between requests, return valid articles.
        # 1. Iterate through URLs with enumerate for progress output
        # 2. Call fetch -> parse -> validate
        # 3. Append valid articles to a list
        # 4. Sleep self.wait_seconds after each URL
        articles = []
        
        for i, url in enumerate(urls):
            print(f"Scraping {i + 1}/{len(urls)}: {url}")
            
            # Fetch the URL
            html = self.fetch(url)
            if html is None:
                continue
            
            # Parse the HTML
            article = self.parse(html, url)
            
            # Validate the article
            if self.is_valid(article):
                articles.append(article)
                print(f"  ✓ Valid article added")
            else:
                print(f"  ✗ Invalid article skipped")
            
            # Wait between requests
            time.sleep(self.wait_seconds)
        
        return articles


def save_articles(path, articles):
    # TODO: Write articles to JSON with generated_at timestamp.
    # Hint: use time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    data = {
        'generated_at': time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        'articles': articles
    }
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    scraper = NewsScraper(wait_seconds=1.0)

    TEST_URLS = [
        "https://www.nytimes.com/2026/01/28/us/politics/ilhan-omar-trump-attack.html",
        "https://www.nytimes.com/2026/01/28/us/politics/trump-ice-protests-omar-attack.html",
    ]

    # TODO: Replace TEST_URLS with real news article URLs
    articles = scraper.scrape_many(TEST_URLS)
    save_articles("data/articles.json", articles)
