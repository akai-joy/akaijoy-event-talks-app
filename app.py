from flask import Flask, jsonify, render_template, request
import requests
import xml.etree.ElementTree as ET
import re
import time
import threading
from html.parser import HTMLParser
from html import unescape

app = Flask(__name__)

# Config
FEED_URL = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"
CACHE_DURATION = 300  # 5 minutes in seconds

# Thread-safe Cache
cache_lock = threading.Lock()
cache = {
    "data": None,
    "last_fetched": 0
}

# Robust HTML Parser to split updates and generate clean text for tweets
class BQReleaseHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.updates = []
        self.current_type = "Update"
        self.current_html = []
        self.current_text = []
        self.in_h3 = False
        self.h3_text = []

    def handle_starttag(self, tag, attrs):
        if tag == 'h3':
            if self.current_html or self.current_text:
                self.save_current_update()
            self.in_h3 = True
            self.h3_text = []
        else:
            attr_str = "".join([f' {k}="{v}"' for k, v in attrs])
            self.current_html.append(f"<{tag}{attr_str}>")
            if tag == 'li':
                self.current_text.append("• ")

    def handle_endtag(self, tag):
        if tag == 'h3':
            self.in_h3 = False
            self.current_type = "".join(self.h3_text).strip() or "Update"
        else:
            self.current_html.append(f"</{tag}>")
            if tag in ['p', 'br', 'li', 'tr', 'div']:
                self.current_text.append("\n")

    def handle_startendtag(self, tag, attrs):
        attr_str = "".join([f' {k}="{v}"' for k, v in attrs])
        self.current_html.append(f"<{tag}{attr_str}/>")
        if tag == 'br':
            self.current_text.append("\n")

    def handle_data(self, data):
        if self.in_h3:
            self.h3_text.append(data)
        else:
            self.current_html.append(data)
            self.current_text.append(data)

    def save_current_update(self):
        html_str = "".join(self.current_html).strip()
        text_str = "".join(self.current_text).strip()
        
        # Clean up multiple whitespaces/newlines nicely
        text_str = re.sub(r'[ \t]+', ' ', text_str)
        text_str = re.sub(r'\n\s*\n+', '\n', text_str)
        text_str = unescape(text_str).strip()
        
        self.updates.append({
            'type': self.current_type,
            'html': html_str,
            'text': text_str
        })
        self.current_html = []
        self.current_text = []

    def parse(self, html_content):
        self.feed(html_content)
        if self.current_html or self.current_text or len(self.updates) == 0:
            self.save_current_update()
        return self.updates

def fetch_and_parse_releases():
    try:
        response = requests.get(FEED_URL, timeout=10)
        response.raise_for_status()
    except Exception as e:
        print(f"Error fetching RSS feed: {e}")
        return None

    try:
        # Use ElementTree safely since we trust the source URL, but disable external entity parsing by using default settings
        root = ET.fromstring(response.content)
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        updates = []
        
        for entry in root.findall('atom:entry', ns):
            date = entry.find('atom:title', ns).text
            link_elem = entry.find("atom:link[@rel='alternate']", ns)
            link = link_elem.attrib['href'] if link_elem is not None else ""
            content_elem = entry.find('atom:content', ns)
            if content_elem is None or not content_elem.text:
                continue
                
            # Parse HTML content structurally
            parser = BQReleaseHTMLParser()
            sub_updates = parser.parse(content_elem.text)
            
            for idx, sub in enumerate(sub_updates):
                clean_text = sub['text']
                updates.append({
                    'id': f"{date.replace(' ', '_')}_{idx}",
                    'date': date,
                    'link': link,
                    'type': sub['type'],
                    'html': sub['html'],
                    'text_snippet': clean_text[:200] + "..." if len(clean_text) > 200 else clean_text,
                    'full_text': clean_text
                })
        return updates
    except Exception as e:
        print(f"Error parsing RSS XML: {e}")
        return None

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/releases')
def get_releases():
    force_refresh = request.args.get('refresh', 'false').lower() == 'true'
    current_time = time.time()
    
    with cache_lock:
        if force_refresh or cache["data"] is None or (current_time - cache["last_fetched"] > CACHE_DURATION):
            print("Fetching fresh data from BigQuery RSS feed...")
            parsed_data = fetch_and_parse_releases()
            if parsed_data is not None:
                cache["data"] = parsed_data
                cache["last_fetched"] = current_time
            elif cache["data"] is None:
                return jsonify({"status": "error", "message": "Failed to fetch data and no cached version is available."}), 500
                
        return jsonify({
            "status": "success",
            "last_updated": time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(cache["last_fetched"])),
            "releases": cache["data"]
        })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
