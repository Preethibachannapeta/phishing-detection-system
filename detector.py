import urllib.parse
import re
import whois
from datetime import datetime

def analyze_url(url):
    # Standardize the URL for parsing
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
        
    try:
        parsed = urllib.parse.urlparse(url)
        hostname = parsed.netloc.lower()
        path = parsed.path.lower()
    except Exception:
        return {"verdict": "Invalid URL", "color": "orange", "flags": ["Malformed URL structure"]}
    
    # Initialize variables FIRST so all checks can use them
    score = 0
    flags = []

    # --- 1. DOMAIN AGE CHECK (WHOIS) ---
    try:
        domain_info = whois.whois(hostname)
        creation_date = domain_info.creation_date
        
        # Handle cases where creation_date returns a list of multiple dates
        if isinstance(creation_date, list):
            creation_date = creation_date[0]
            
        if creation_date:
            age_days = (datetime.now() - creation_date).days
            if age_days < 30:
                score += 3
                flags.append(f"Danger: Domain is brand new ({age_days} days old)")
    except Exception:
        # Some malicious domains intentionally block WHOIS lookups
        score += 1
        flags.append("Warning: Could not verify domain registration age (WHOIS blocked/missing)")

    # --- 2. CRITICAL FLAG: The '@' Symbol ---
    if "@" in url:
        score += 4
        flags.append("Critical: Masking symbol '@' detected (hides real domain)")

    # --- 3. CRITICAL FLAG: IP Address as Host ---
    ip_pattern = r'(\d{1,3}\.){3}\d{1,3}'
    if re.search(ip_pattern, hostname):
        score += 4
        flags.append("Critical: Uses IP address instead of a verified domain")

    # --- 4. SUSPICIOUS: URL Length ---
    if len(url) > 75:
        score += 1
        flags.append("Warning: URL is unusually long")

    # --- 5. SUSPICIOUS: Excessive Subdomains ---
    if hostname.count('.') > 3:
        score += 2
        flags.append("Warning: Too many dots (potential subdomain spoofing)")

    # --- 6. SUSPICIOUS: Phishing Keywords in Domain ---
    keywords = ['secure', 'login', 'verify', 'update', 'banking', 'account']
    if any(key in hostname for key in keywords):
        score += 1
        flags.append("Warning: Contains sensitive keyword in domain")

    # --- FINAL VERDICT LOGIC ---
    if score >= 4:
        return {
            "verdict": "Malicious",
            "color": "red",
            "flags": flags
        }
    elif 1 <= score < 4:
        return {
            "verdict": "Suspicious",
            "color": "orange",
            "flags": flags
        }
    else:
        return {
            "verdict": "Safe",
            "color": "green",
            "flags": ["No structural red flags detected."]
        }