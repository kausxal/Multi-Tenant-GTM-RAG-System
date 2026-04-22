import feedparser
import urllib.parse
import datetime
import time
import requests
from bs4 import BeautifulSoup
import json

def fetch_google_news(company_name: str, news_keywords: list[str]) -> list[dict]:
    query = f"{company_name} " + " OR ".join(news_keywords)
    encoded_query = urllib.parse.quote(query)
    url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
    
    feed = feedparser.parse(url)
    signals = []
    for entry in feed.entries[:5]:
        signals.append({
            "signal_type": "news",
            "detail": f"Title: {entry.title}\nLink: {entry.link}",
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        })
    return signals

def fetch_techcrunch() -> list[dict]:
    url = "https://techcrunch.com/feed/"
    feed = feedparser.parse(url)
    signals = []
    for entry in feed.entries[:10]:
        signals.append({
            "signal_type": "funding",
            "detail": f"Title: {entry.title}\nLink: {entry.link}",
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        })
    return signals

def fetch_linkedin_jobs(company_id: str, hiring_roles: list[str]) -> list[dict]:
    signals = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }
    
    for role in hiring_roles:
        encoded_role = urllib.parse.quote(role)
        # Querying LinkedIn public jobs board using the company ID filter
        url = f"https://www.linkedin.com/jobs/search/?keywords={encoded_role}&f_C={company_id}&position=1&pageNum=0"
        
        try:
            time.sleep(3) # Rate limiting: 1 request per 3 seconds as requested
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "html.parser")
                # LinkedIn public jobs typically use base-card elements
                jobs = soup.find_all("div", class_="base-card")
                for job in jobs[:3]: # Limit to top 3 recent jobs per role
                    title_elem = job.find("h3", class_="base-search-card__title")
                    location_elem = job.find("span", class_="job-search-card__location")
                    link_elem = job.find("a", class_="base-card__full-link")
                    
                    if title_elem:
                        title = title_elem.text.strip()
                        location = location_elem.text.strip() if location_elem else "Unknown Location"
                        link = link_elem["href"] if link_elem and "href" in link_elem.attrs else "No link"
                        
                        signals.append({
                            "signal_type": "hiring",
                            "detail": f"Hiring for: {title}\nLocation: {location}\nLink: {link}",
                            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                        })
        except Exception as e:
            print(f"Error fetching LinkedIn jobs for role {role}: {e}")
            
    return signals

def fetch_crunchbase_basic(company_name: str) -> list[dict]:
    signals = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json"
    }
    
    url = "https://www.crunchbase.com/v4/data/searches/organizations"
    
    # Simulating a payload against the public basic search API
    payload = {
        "field_ids": [
            "identifier",
            "short_description",
            "funding_total",
            "last_funding_at",
            "last_funding_type"
        ],
        "query": [
            {
                "type": "predicate",
                "field_id": "identifier",
                "operator_id": "contains",
                "values": [company_name.lower()]
            }
        ],
        "limit": 1
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        
        # We only process if we get a 200 OK.
        # Note: public crunchbase endpoints occasionally trigger bot protection (403/401).
        if response.status_code == 200:
            data = response.json()
            entities = data.get("entities", [])
            for entity in entities:
                props = entity.get("properties", {})
                last_funding = props.get("last_funding_at")
                funding_type = props.get("last_funding_type")
                funding_total = props.get("funding_total", {}).get("value_usd")
                
                if last_funding and funding_type:
                    signals.append({
                        "signal_type": "funding",
                        "detail": f"Raised {funding_type} round on {last_funding}. Total funding: ${funding_total or 'Unknown'}",
                        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    })
    except Exception as e:
        print(f"Error fetching Crunchbase basic data for {company_name}: {e}")
        
    return signals
