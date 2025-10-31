import requests
import socket
import whois
import dns.resolver
import json
import argparse
import sys
import concurrent.futures
from datetime import datetime
from flask import Flask, request, render_template_string, send_file, jsonify
from jinja2 import Environment, select_autoescape, FileSystemLoader
import re
from http.cookies import SimpleCookie
import webbrowser
import threading
from distutils.version import LooseVersion


# Flask application instance define
app = Flask(__name__)
# Global cache for heavy results like JS URLs to serve "Show More"
app.config['SCAN_CACHE'] = {}



# --- Styling Variables ---
MAIN_COLOR = "#FF3366" 
ACCENT_COLOR = "#00B8D9" 
DANGER_COLOR = "#FF3B30"
WARNING_COLOR = "#FF9500"
INFO_COLOR = "#5AC8FA"
LINKEDIN_URL = "https://www.linkedin.com/in/nikhilpatidar01"
JS_DISPLAY_LIMIT = 20 # Limit for initial display

# --- Recon Constants (Same as before) ---
COMMON_SUBDOMAINS = [
    "www", "mail", "blog", "api", "dev", "test", "cdn", "shop", "ftp", "cpanel", 
    "webmail", "admin", "ns1", "ns2", "vpn", "jira", "status", "stage", "staging",
    "qa", "beta", "int", "internal", "secure", "support", "help", "app", "dashboard",
    "portal", "git", "repo", "docs", "document", "testsite", "uat", "preprod", 
    "assets", "files", "images", "media", "video", "download", "static", "store",
    "payment", "checkout", "careers", "jobs", "events", "partners", "affiliates",
    "research", "training", "demo", "backup", "sftp", "shell", "ssh", "monitoring",
    "server", "proxy", "gw", "gateway", "service", "tools", "jenkins", "gitlab",
    "svn", "ci", "cd", "ldap", "radius", "time", "hr", "finance", "legal", 
    "vms", "esxi", "vcenter", "adfs", "sso", "idp", "log", "metrics", "analytics",
    "accounts", "autodiscover", "calendar", "cart", "chat", "community", "corp",
    "developer", "forum", "forums", "go", "graphql", "identity", "imap", "internal-api",
    "m", "mfa", "mobile", "my", "news", "oauth", "orders", "pop", "prod", "production",
    "profile", "rest", "sandbox", "signin", "signup", "smtp", "staff", "status-api",
    "users", "wiki"
]

LOGIN_PATHS = [
    "/admin/", "/login/", "/dashboard/", "/cpanel/", "/wp-login.php", "/administrator/", 
    "/webmail/", "/user/login", "/phpmyadmin/", "/owa/", "/server-status", "/jenkins/", 
    "/portal/", "/manager/html", "/j_security_check", "/auth/", "/signin/", "/panel/",
    "/secure/", "/console/", "/account/", "/control/", "/setup/", "/manage/",
    "/system/", "/settings/", "/config/", "/controlpanel/", "/siteadmin/",
    "/admin/login.php",
    "/admin/index.php",
    "/admin.php",
    "/admin/account.php",
    "/administrator/login.php",
    "/bb-admin/",
    "/ghost/",
    "/moodle/",
    "/joomla/administrator",
    "/drupal/user/login",
    "/magento/admin",
    "/prestashop/admin",
    "/webmin/",
    "/roundcube/",
    "/gitlab/users/sign_in",
    "/gitea/user/login",
    "/gogs/user/login",
    "/nexus/",
    "/sonarqube/",
    "/grafana/login",
    "/kibana/",
    "/tomcat/manager/html",
    "/sharepoint/",
    "/owa/auth/logon.aspx",
    "/ecp/",
    "/zabbix/",
    "/phpmyadmin/setup/",
    "/pma/",
    "/myadmin/",
    "/adminer.php",
    "/phppgadmin/",
    "/api/docs",
    "/api/swagger",
    "/api/swagger-ui.html",
    "/api/redoc",
    "/api/openapi",
    "/graphql/console",
    "/graphiql"
]

SENSITIVE_FILES = [
    # Common Config & Backup Files
    "/robots.txt", "/sitemap.xml", "/.env", "/.env.local", "/.env.prod", "/config.json", "/config.js", "/settings.py",
    "/backup.zip", "/backup.sql", "/dump.sql", "/db.sql", "/site.zip", "/app.zip", "/archive.zip",
    "/.git/config", "/.gitignore", "/.htaccess", "/web.config", "/appsettings.json", "/docker-compose.yml", "/Dockerfile",
    
    # Common Admin & Login Panels
    "/admin/", "/administrator/", "/login/", "/signin/", "/auth/", "/panel/", "/dashboard/", "/cpanel/", "/webmail/",
    "/phpmyadmin/", "/manage/", "/console/", "/controlpanel/",
    
    # Common API & Dev Paths
    "/api/", "/api/v1/", "/api/v2/", "/graphql", "/swagger.json", "/openapi.json", "/api-docs",
    "/test.php", "/info.php", "/phpinfo.php", "/status", "/server-status", "/health", "/debug",
    
    # Sensitive Information & Leaks
    "/.aws/credentials", "/.ssh/id_rsa", "/id_rsa.pub", "/access.log", "/error.log", "/app.log", "/debug.log",
    "/users", "/customers", "/orders", "/payments", "/credentials.txt", "/passwords.txt",
    
    # Technology-Specific Paths
    "/wp-login.php", "/wp-admin/", "/xmlrpc.php", # WordPress
    "/administrator/index.php", # Joomla
    "/user/login", # Drupal
    "/downloader", # Magento
    "/actuator/health", "/actuator/env", # Spring Boot
    "/storage/logs/laravel.log", # Laravel
    "/WEB-INF/web.xml", # Java

    # Other common findings
    "/crossdomain.xml", "/clientaccesspolicy.xml",
    "/.well-known/security.txt", "/.well-known/assetlinks.json",
    "/server-info", "/log.txt", "/web.config.bak",
    "/api/v1/users", "/api/v2/tokens"
]

COMMON_DIRECTORIES = [
    "/", "/admin/", "/uploads/", "/files/", "/images/", "/assets/", "/css/", "/js/",
    "/temp/", "/tmp/", "/backup/", "/backups/", "/data/", "/db/", "/dev/", "/test/",
    "/staging/", "/prod/", "/archive/", "/logs/", "/cgi-bin/", "/vendor/", "/includes/",
    "/admin/backups/", "/admin/data/", "/admin/db/", "/admin/files/", "/admin/logs/",
    "/admin/tmp/", "/admin/temp/", "/admin/uploads/", "/api/", "/app/", "/assets/",
    "/audio/", "/blog/", "/cgi-bin/", "/clients/", "/conf/", "/config/", "/core/",
    "/customers/", "/data/", "/database/", "/db/", "/deploy/", "/dev/", "/development/",
    "/dist/", "/docs/", "/documents/", "/downloads/", "/dump/", "/dumps/", "/etc/",
    "/export/", "/files/", "/ftp/", "/gallery/", "/html/", "/images/", "/img/",
    "/import/", "/includes/", "/install/", "/invoices/", "/js/", "/json/", "/lib/",
    "/libs/", "/log/", "/logs/", "/mail/", "/media/", "/misc/", "/mysql/", "/new/",
    "/old/", "/orders/", "/pages/", "/photos/", "/pictures/", "/private/", "/protected/",
    "/public/", "/scripts/", "/setup/", "/share/", "/shared/", "/site/", "/sql/",
    "/src/", "/ssh/", "/stage/", "/staging/", "/static/", "/support/", "/system/",
    "/temp/", "/tmp/", "/tools/", "/uploads/", "/users/", "/video/", "/videos/",
    "/web/", "/webadmin/", "/webmail/", "/wordpress/", "/wp-content/", "/wp-includes/"
]

CRITICAL_DORKS = {
    "1. Backup & Source Code Leaks": [
        "ext:bak | ext:old | ext:zip | ext:rar | ext:7z | ext:tar | ext:gz | ext:tgz",
        "inurl:backup | inurl:dump | inurl:tar | inurl:archive",
        "ext:log | ext:txt | ext:conf | ext:cnf | ext:ini | ext:env | ext:sh | ext:bak | ext:backup | ext:swp | ext:old | ext:~ | ext:git | ext:svn | ext:htpasswd | ext:htaccess | ext:json", # Merged from Juicy Extensions
    ],
    "2. Database & Config Files (Sensitive)": [
        "filetype:sql | filetype:mdb | filetype:db | filetype:sqlite | filetype:env",
        "filetype:json | filetype:yaml | filetype:yml | filetype:xml | filetype:ini | filetype:conf",
        "inurl:.env | inurl:config | inurl:credentials | inurl:secrets",
        "inurl:conf | inurl:env | inurl:etc | inurl:sql", # Merged from High % inurl keywords
        'filetype:env "DB_PASSWORD"', # Added
    ],
    "3. Directory Listing & File Dumps": [
        'intitle:"index of /"',
        'intitle:"parent directory" "etc"',
        'intitle:"Index of" "passwd" | "password" | "token"',
        'intitle:"index of" "config.txt"', # Added
        'intitle:"index of" "password.txt"', # Added
        'intitle:"index of" "pass.txt"', # Added
        'intitle:"index of" "database.sql"', # Added
        'intitle:"index of" "dump.sql"', # Added
        'intitle:"index of" "backup.sql"', # Added
    ],
    "4. Credentials & Hardcoded Keys": [
        '"password" | "user_id" | "token" | "api_key" | "secret_key" | "client_secret"',
        'inurl:ftp "password" | inurl:ssh "key" | "Authorization: Bearer"',
    ],
    "5. Error Messages & Server Info": [
        'inurl:phpinfo.php | inurl:test.php | inurl:status',
        '"Fatal error" | "SQL syntax error" | "stack trace" | "Warning: mysql_query()"',
        '"Access denied for user" | "Stack trace" | "Uncaught Exception"',
        'inurl:"error" | intitle:"exception" | intitle:"failure" | intitle:"server at" | inurl:exception | "database error" | "SQL syntax" | "undefined index" | "unhandled exception" | "stack trace"', # Merged from Server Errors
        'intitle:"error message" intext:"stack trace" | intext:"exception details"', # Added
    ],
    "6. Login & Admin Interfaces": [
        'inurl:admin | inurl:login | inurl:dashboard | inurl:cpanel | inurl:portal',
        'inurl:wp-admin | inurl:administrator | inurl:phpmyadmin | inurl:owa',
        'inurl:login | inurl:signin | intitle:login | intitle:signin | inurl:secure', # Merged from Login Pages
        'intitle:"admin login"', # Added
        'inurl:uux.aspx', # Added
        'inurl:/admin.aspx', # Added
        'intitle:"logon"', # Added
    ],
    "7. Documents & Unintended Exposure": [
        "filetype:pdf | filetype:doc | filetype:docx | filetype:xls | filetype:xlsx | filetype:csv",
        'intitle:"private" | intitle:"confidential" | intext:"username" intext:"password"',
        'ext:txt | ext:pdf | ext:xml | ext:xls | ext:xlsx | ext:ppt | ext:pptx | ext:doc | ext:docx intext:"confidential" | intext:"Not for Public Release" | intext:"internal use only" | intext:"do not distribute"', # Merged from Sensitive Documents
    ],
    "8. Web Technologies Specific": [
        "ext:php inurl:?", # PHP extension w/ parameters
    ],
    "9. API Discovery": [
        "inurl:api | inurl:/rest | inurl:/v1 | inurl:/v2 | inurl:/v3", # API Endpoints
        'inurl:apidocs | inurl:api-docs | inurl:swagger | inurl:api-explorer | inurl:redoc | inurl:openapi | intitle:"Swagger UI"', # API Docs
        'inurl:/swagger/v1/swagger.json',
        'inurl:/swagger-ui.html',
        'inurl:/v2/api-docs',
        'inurl:/v3/api-docs',
        'inurl:/graphql',
        'inurl:/graphiql',
        'inurl:/playground',
        'intext:"api-key"',
        'intext:"client_id"',
        'intext:"client_secret"',
    ],
    "10. Vulnerable Parameters": [
        "inurl:q= | inurl:s= | inurl:search= | inurl:query= | inurl:keyword= | inurl:lang= inurl:&", # XSS prone parameters
        "inurl:url= | inurl:return= | inurl:next= | inurl:redirect= | inurl:redir= | inurl:ret= | inurl:r2= | inurl:page= inurl:& inurl:http", # Open Redirect prone parameters
        "inurl:id= | inurl:pid= | inurl:category= | inurl:cat= | inurl:action= | inurl:sid= | inurl:dir= inurl:&", # SQLi Prone Parameters
        "inurl:http | inurl:url= | inurl:path= | inurl:dest= | inurl:html= | inurl:data= | inurl:domain= | inurl:page= inurl:&", # SSRF Prone Parameters
        "inurl:include | inurl:dir | inurl:detail= | inurl:file= | inurl:folder= | inurl:inc= | inurl:locate= | inurl:doc= | inurl:conf= inurl:&", # LFI Prone Parameters
        "inurl:cmd | inurl:exec= | inurl:query= | inurl:code= | inurl:do= | inurl:run= | inurl:read= | inurl:ping= inurl:&", # RCE Prone Parameters
        "inurl:email= | inurl:phone= | inurl:name= | inurl:user= inurl:&", # Sensitive Parameters
    ],
    "11. File Upload & Forms": [
        'intext:"choose file" | intext:"select file" | intext:"upload PDF"', # File upload endpoints
    ],
    "12. Development & Test Environments": [
        "inurl:test | inurl:env | inurl:dev | inurl:staging | inurl:sandbox | inurl:debug | inurl:temp | inurl:internal | inurl:demo", # Test Environments
        'inurl:cgi | inurl:bin | inurl:root', # Added
    ],
    "13. CMS/Platform Specific": [
        "inurl:/content/usergenerated | inurl:/content/dam | inurl:/jcr:content | inurl:/libs/granite | inurl:/etc/clientlibs | inurl:/content/geometrixx | inurl:/bin/wcm | inurl:/crx/de", # Adobe Experience Manager (AEM)
    ],
    "14. Public Disclosures": [
        'site:openbugbounty.org inurl:reports intext:"{domain}"',
        'site:groups.google.com "{domain}"',
        'site:pastebin.com "{domain}"',
        'site:jsfiddle.net "{domain}"',
        'site:codebeautify.org "{domain}"',
        'site:codepen.io "{domain}"',
        'intext:"bug bounty program" | intext:"responsible disclosure program" | intext:"vulnerability disclosure program"', # Added
        '"submit vulnerability report" | "powered by bugcrowd" | "powered by hackerone"', # Added
        'inurl:bug inurl:bounty', # Added
        'site:github.com "{domain}" password', # Added
    ],
    "15. Cloud & Storage Leaks": [
        'site:s3.amazonaws.com "{domain}"',
        'site:blob.core.windows.net "{domain}"',
        'site:googleapis.com "{domain}"',
        'site:drive.google.com "{domain}"',
        'site:dev.azure.com "{domain}"',
        'site:onedrive.live.com "{domain}"',
        'site:digitaloceanspaces.com "{domain}"',
        'site:sharepoint.com "{domain}"',
        'site:s3-external-1.amazonaws.com "{domain}"',
        'site:s3.dualstack.us-east-1.amazonaws.com "{domain}"',
        'site:dropbox.com/s "{domain}"',
        'site:docs.google.com inurl:"/d/" "{domain}"',
        'site:jfrog.io "{domain}"',
        'site:firebaseio.com "{domain}"',
    ],
    "16. General Security": [
        'site:*/security.txt "bounty"',
    ],
}


# Disable SSL warnings
requests.packages.urllib3.disable_warnings(requests.packages.urllib3.exceptions.InsecureRequestWarning)

# --- Core Utility Functions (Same as before) ---

def get_ip(domain):
    """Retrieves the IP Address for the domain."""
    try: return socket.gethostbyname(domain)
    except Exception: return "N/A"

def get_whois(domain):
    """Retrieves WHOIS information."""
    details = {}
    try:
        info = whois.whois(domain)
        for k, v in info.items():
            if isinstance(v, datetime): details[k] = v.isoformat()
            elif isinstance(v, (list, tuple)): details[k] = [i.isoformat() if isinstance(i, datetime) else str(i) for i in v]
            else: details[k] = str(v)
    except Exception: details = {"error": "WHOIS Query Failed"}
    return details

def get_dns(domain):
    """Retrieves DNS Records (A, MX, NS, TXT, etc.)."""
    records = {}
    for typ in ['A', 'MX', 'NS', 'TXT', 'AAAA', 'SOA']:
        try:
            answers = dns.resolver.resolve(domain, typ)
            records[typ] = [item.to_text() for item in answers]
        except Exception:
            records[typ] = ["No Record Found"]
    return records

def get_dmarc(domain):
    """Retrieves the DMARC record for the domain."""
    try:
        target = "_dmarc." + domain
        answers = dns.resolver.resolve(target, "TXT")
        return [item.to_text() for item in answers]
    except Exception:
        return ["No DMARC Record Found"]

def get_subdomains_from_crtsh(domain):
    """Retrieves subdomains from Certificate Transparency logs using crt.sh."""
    subdomains = set()
    try:
        # Query crt.sh for subdomains
        # %25 is URL-encoded for '%'
        url = f"https://crt.sh/?q=%25.{domain}&output=json"
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            data = response.json()
            for entry in data:
                name_value = entry.get('name_value', '')
                # crt.sh returns entries like "www.example.com", "*.example.com", "example.com"
                # We want to extract actual subdomains, not wildcards or the base domain itself.
                # Also, some entries might be multi-line, so split them.
                for subdomain_entry in name_value.split('\\n'):
                    subdomain_entry = subdomain_entry.strip().lower()
                    if subdomain_entry.endswith(f".{domain}") and not subdomain_entry.startswith('*.\''):
                        # Ensure it's a subdomain and not the main domain
                        if subdomain_entry != domain:
                            subdomains.add(subdomain_entry)
        else:
            print(f"CRT.sh query failed with status code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"Error querying CRT.sh: {e}")
    except json.JSONDecodeError:
        print("Error decoding JSON from CRT.sh response.")
    return list(subdomains)

def get_headers(domain):
    """Retrieves HTTP Headers, Status Code, and HTML Content."""
    result = {"final_url": "N/A", "status_code": "N/A", "headers": {"error": "Failed to connect"}, "html_content": ""}
    user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'
    for scheme in ["https", "http"]:
        try:
            headers = {'User-Agent': user_agent}
            r = requests.get(f"{scheme}://{domain}", timeout=10, headers=headers, allow_redirects=True, verify=False)
            result["final_url"] = r.url
            result["status_code"] = r.status_code
            result["headers"] = dict(r.headers)
            result["html_content"] = r.text[:10000]
            return result
        except requests.exceptions.RequestException as e:
            result["headers"] = {"error": f"Request failed: {e}"}
            continue
    return result

def check_url(url):
    """Checks the reachability and status code of a URL."""
    try:
        r = requests.get(url, timeout=10, allow_redirects=True, verify=False)
        return r.status_code, url
    except requests.exceptions.RequestException:
        return 0, url

def advanced_subdomain_enumeration(subdomain_list):
    """Checks the reachability of a given list of subdomains."""
    urls_to_check = []
    for sub in subdomain_list:
        urls_to_check.append(f"https://{sub}") # sub is already full subdomain like www.example.com
        urls_to_check.append(f"http://{sub}")
    
    live_subdomains = []
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=30) as executor: 
        future_to_url = {executor.submit(check_url, url): url for url in urls_to_check}
        for future in concurrent.futures.as_completed(future_to_url):
            try:
                status, url = future.result()
                if 200 <= status < 400:
                    # Extract just the subdomain part for consistency
                    clean_url = url.replace("https://", "").replace("http://", "")
                    live_subdomains.append(clean_url)
            except Exception:
                pass
    return sorted(list(set(live_subdomains)))

def discover_sensitive_files_concurrent(domain):
    """Checks the reachability of common sensitive files/paths."""
    urls_to_check = [f"https://{domain}{path}" for path in SENSITIVE_FILES]
    urls_to_check += [f"http://{domain}{path}" for path in SENSITIVE_FILES]
    
    found_files = {}
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=30) as executor:
        future_to_url = {executor.submit(check_url, url): url for url in urls_to_check}
        for future in concurrent.futures.as_completed(future_to_url):
            try:
                status, url = future.result()
                if 200 <= status < 400:
                    path_key = url.split(domain)[-1] 
                    found_files[path_key] = url
            except Exception:
                pass
    return found_files

def check_login_pages_concurrent(domain):
    """Checks the reachability of common login/admin paths."""
    urls_to_check = [f"https://{domain}{path}" for path in LOGIN_PATHS]
    urls_to_check += [f"http://{domain}{path}" for path in LOGIN_PATHS]

    found_logins = []
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=30) as executor:
        future_to_url = {executor.submit(check_url, url): url for url in urls_to_check}
        for future in concurrent.futures.as_completed(future_to_url):
            try:
                status, url = future.result()
                if 200 <= status < 400:
                    found_logins.append(url)
            except Exception:
                pass
    return sorted(list(set(found_logins)))

def discover_open_directories_concurrent(domain):
    """Checks for open directories using a larger wordlist and concurrency."""
    found_directories = []
    urls_to_check = [f"https://{domain}{directory}" for directory in COMMON_DIRECTORIES]
    urls_to_check += [f"http://{domain}{directory}" for directory in COMMON_DIRECTORIES]

    def check_dir(url):
        try:
            r = requests.get(url, timeout=10, allow_redirects=True, verify=False)
            if r.status_code == 200:
                content = r.text.lower()
                if ('<title>index of' in content or
                    '<h1>index of' in content or
                    '[to parent directory]' in content or
                    'directory listing for' in content):
                    return url
        except requests.exceptions.RequestException:
            pass
        return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=30) as executor:
        future_to_url = {executor.submit(check_dir, url): url for url in urls_to_check}
        for future in concurrent.futures.as_completed(future_to_url):
            try:
                result = future.result()
                if result:
                    found_directories.append(result)
            except Exception:
                pass
    return sorted(list(set(found_directories)))

def _extract_version(text, patterns):
    """Helper to extract version string using a list of regex patterns."""
    if not text:
        return ""
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)
    return ""

def analyze_footprint(headers_result):
    """Analyzes the Technology Footprint from HTTP Headers and Content."""
    footprint = {"server_type": "Unknown", "server_version": "N/A", "cdn_waf": "None Detected", "technologies": []}
    headers = {k.lower(): v for k, v in headers_result.get("headers", {}).items()}
    content = headers_result.get("html_content", "") # Keep case for regex
    
    server = headers.get("server", "Unknown")
    x_powered_by = headers.get("x-powered-by", "")
    x_aspnet_version = headers.get("x-aspnet-version", "")

    # Server/Version
    server_version_found = False
    if "/" in server:
        parts = server.split("/")
        footprint["server_type"] = parts[0].strip()
        version_from_server_header = _extract_version(server, [r"/([\d.]+)"])
        if version_from_server_header:
            footprint["server_version"] = version_from_server_header
            server_version_found = True
    elif server: # If no '/' but server header exists
        footprint["server_type"] = server
        # Try to find version for known servers that might not use '/'
        if "nginx" in server.lower():
            version_match = _extract_version(server, [r"nginx/([\d.]+)"])
            if version_match:
                footprint["server_version"] = version_match
                server_version_found = True
        elif "iis" in server.lower():
            version_match = _extract_version(server, [r"Microsoft-IIS/([\d.]+)"])
            if version_match:
                footprint["server_version"] = version_match
                server_version_found = True
    
    # CDN/WAF Detection
    cdn_waf_keywords = {
        'Cloudflare': ['cf-ray', 'cf-cache-status', 'cloudflare', '__cfduid', 'server: cloudflare', 'cloudflare-cdn'],
        'Akamai': ['akamai', 'x-akamai', 'x-akamai-transformed'],
        'AWS CloudFront': ['x-amz-cf-id', 'x-amz-cf-pop', 'via: cloudfront'],
        'Sucuri': ['x-sucuri-id', 'x-sucuri-cache'],
        'Fastly': ['x-served-by', 'x-fastly-request-id'],
        'Google CDN': ['gws', 'gse', 'server: ghs', 'x-goog-cdn-cache'],
        'Incapsula': ['x-incapsula-request-id'],
        'Imperva': ['x-imperva-proxy'],
        'Azure CDN': ['x-azure-ref'],
        'Generic CDN': ['x-cache', 'via', 'cdn-cache', 'age'],
    }
    for cdn, keywords in cdn_waf_keywords.items():
        if any(keyword in headers for keyword in keywords) or any(keyword in server.lower() for keyword in keywords):
            footprint["cdn_waf"] = cdn
            break

    # Enhanced Technology Detection
    tech_keywords = {
        # CMS
        'WordPress': {
            'keywords': ['wp-content', 'wp-includes', 'wordpress', 'wp-json', 'wp-emoji-release.min.js', 'link rel=\'https://api.w.org/\''],
            'version_patterns': [
                r'<meta name="generator" content="WordPress ([\d.]+)"',
                r'/wp-includes/css/dist/block-library/style.min.css\?ver=([\d.]+)',
                r'WordPress ([\d.]+)' # General pattern
            ]
        },
        'Joomla': {
            'keywords': ['/media/system/js/', 'joomla', 'x-powered-by: joomla', 'media/jui/js/jquery.min.js'],
            'version_patterns': [
                r'<meta name="generator" content="Joomla! ([\d.]+) - Open Source Content Management"',
                r'Joomla! ([\d.]+)'
            ]
        },
        'Drupal': {
            'keywords': ['drupal', 'sites/all', 'sites/default', 'X-Generator: Drupal'],
            'version_patterns': [
                r'<meta name="Generator" content="Drupal ([\d.]+) \(http://drupal.org\)"',
                r'Drupal ([\d.]+)'
            ]
        },
        'Magento': {
            'keywords': ['magento', '/media/js/mage.js', 'frontend/base/default', 'Magento_Theme/js/responsive.js'],
            'version_patterns': [
                r'/js/mage/cookies.js', # Indicates 1.x
                r'magento/backend' # Indicates 2.x
            ]
        },
        'Shopify': {'keywords': ['cdn.shopify.com', 'shopify.com', 'link rel="canonical" href=".*myshopify.com"'], 'version_patterns': []},
        'Squarespace': {'keywords': ['squarespace.com', 'x-served-by: squarespace'], 'version_patterns': []},

        # Languages / Frameworks
        'PHP': {
            'keywords': ['x-powered-by: php', 'php'],
            'version_patterns': [
                r"php/([\d.]+)", # From Server header
                r"PHP/([\d.]+)" # From X-Powered-By header
            ]
        },
        'ASP.NET': {
            'keywords': ['x-powered-by: asp.net', 'asp.net', '__VIEWSTATE'],
            'version_patterns': [
                r"ASP.NET/([\d.]+)", # From X-Powered-By header
                r"X-AspNet-Version: ([\d.]+)" # From X-AspNet-Version header
            ]
        },
        'Ruby on Rails': {'keywords': ['x-powered-by: Phusion Passenger', 'mod_rails'], 'version_patterns': []},
        'Java/JSP': {'keywords': ['jsessionid', 'x-powered-by: jsp'], 'version_patterns': []},
        'Django': {'keywords': ["csrftoken", "django"], 'version_patterns': []},
        'Laravel': {'keywords': ["laravel_session", "X-CSRF-TOKEN"], 'version_patterns': []},
        'Express': {'keywords': ['x-powered-by: express'], 'version_patterns': []},
        'Angular': {
            'keywords': ['ng-app', 'ng-version'],
            'version_patterns': [
                r'ng-version="([\d.]+)"',
                r'Angular v([\d.]+)'
            ]
        },
        'React': {
            'keywords': ['react.js', 'react.min.js', 'data-reactroot'],
            'version_patterns': [
                r'react-dom.production.min.js\?ver=([\d.]+)',
                r'react-dom.development.js\?ver=([\d.]+)',
                r'React ([\d.]+)'
            ]
        },
        'Vue.js': {
            'keywords': ['vue.js', 'vue.min.js', 'data-v-'],
            'version_patterns': [
                r'vue@([\d.]+)',
                r'Vue.js v([\d.]+)'
            ]
        },
        'Next.js': {'keywords': ['x-powered-by: next.js', '_next/static'], 'version_patterns': []},

        # JS Libraries
        'jQuery': {
            'keywords': ['jquery.js', 'jquery.min.js', 'jquery', 'code.jquery.com', 'ajax.googleapis.com/ajax/libs/jquery/'],
            'version_patterns': [
                r'jquery-([\d.]+).js',
                r'jquery/([\d.]+)/jquery.min.js',
                r'jquery.min.js\?v=([\d.]+)'
            ]
        },
        'Bootstrap': {
            'keywords': ['bootstrap.css', 'bootstrap.js'],
            'version_patterns': [
                r'bootstrap/([\d.]+)/',
                r'bootstrap.min.css\?ver=([\d.]+)',
                r'bootstrap.min.js\?ver=([\d.]+)'
            ]
        },

        # Analytics
        'Google Analytics': {'keywords': ['google-analytics.com/ga.js', 'analytics.js'], 'version_patterns': []},
        
        # Servers (add common ones here for version extraction)
        'Apache': {
            'keywords': ['apache'],
            'version_patterns': [r"Apache/([\d.]+)"]
        },
        'Nginx': {
            'keywords': ['nginx'],
            'version_patterns': [r"nginx/([\d.]+)"]
        },
        'IIS': {
            'keywords': ['iis'],
            'version_patterns': [r"Microsoft-IIS/([\d.]+)"]
        },
    }

    detected_tech = set()
    content_lower = content.lower()
    server_lower = server.lower() # Use lowercased server for keyword matching

    for tech, details in tech_keywords.items():
        keywords = details['keywords']
        version_patterns = details['version_patterns']
        
        # Check if technology is present
        is_tech_present = any(keyword.lower() in content_lower for keyword in keywords) or \
                          any(keyword.lower() in server_lower for keyword in keywords) or \
                          any(keyword in headers for keyword in keywords)

        if is_tech_present:
            version = ""
            # Try to extract version from server header, X-Powered-By header, and HTML content
            # Prioritize server header for server technologies
            if tech in ['Apache', 'Nginx', 'IIS'] and footprint["server_version"] != "N/A":
                version = footprint["server_version"]
            else:
                version = _extract_version(server, version_patterns)
                if not version:
                    version = _extract_version(x_powered_by, version_patterns)
                if not version:
                    version = _extract_version(x_aspnet_version, version_patterns) # Specific for ASP.NET
                if not version:
                    version = _extract_version(content, version_patterns)
            
            detected_tech.add(f"{tech} {version}".strip())
            
    footprint["technologies"] = list(detected_tech)
    if not footprint["technologies"]:
        footprint["technologies"] = ["No specific technologies detected. Version detection is not always accurate."]
    return footprint

def check_header_security(headers):
    """Checks for important Security Headers."""
    security_headers = {
        "Strict-Transport-Security": {"status": "MISSING", "purpose": "HSTS", "value": ""},
        "X-Frame-Options": {"status": "MISSING", "purpose": "Clickjacking protection", "value": ""},
        "Content-Security-Policy": {"status": "MISSING", "purpose": "XSS protection", "value": ""},
        "X-Content-Type-Options": {"status": "MISSING", "purpose": "MIME-sniffing protection", "value": ""},
        "Referrer-Policy": {"status": "MISSING", "purpose": "Referrer leakage control", "value": ""},
        "Permissions-Policy": {"status": "MISSING", "purpose": "Feature control", "value": ""},
    }
    
    lower_headers = {k.lower(): v for k, v in headers.items()}

    # HSTS
    if 'strict-transport-security' in lower_headers:
        security_headers["Strict-Transport-Security"]["status"] = "APPLIED"
        security_headers["Strict-Transport-Security"]["value"] = lower_headers['strict-transport-security']

    # X-Frame-Options
    if 'x-frame-options' in lower_headers:
        security_headers["X-Frame-Options"]["status"] = "APPLIED"
        security_headers["X-Frame-Options"]["value"] = lower_headers['x-frame-options']

    # Content-Security-Policy
    if 'content-security-policy' in lower_headers:
        security_headers["Content-Security-Policy"]["status"] = "APPLIED"
        security_headers["Content-Security-Policy"]["value"] = lower_headers['content-security-policy']

    # X-Content-Type-Options
    if 'x-content-type-options' in lower_headers:
        if lower_headers['x-content-type-options'].lower() == 'nosniff':
            security_headers["X-Content-Type-Options"]["status"] = "APPLIED"
        else:
            security_headers["X-Content-Type-Options"]["status"] = "MISCONFIGURED"
        security_headers["X-Content-Type-Options"]["value"] = lower_headers['x-content-type-options']

    # Referrer-Policy
    if 'referrer-policy' in lower_headers:
        security_headers["Referrer-Policy"]["status"] = "APPLIED"
        security_headers["Referrer-Policy"]["value"] = lower_headers['referrer-policy']

    # Permissions-Policy
    if 'permissions-policy' in lower_headers:
        security_headers["Permissions-Policy"]["status"] = "APPLIED"
        security_headers["Permissions-Policy"]["value"] = lower_headers['permissions-policy']

    for header, data in security_headers.items():
        if data["value"]:
            data["value_short"] = data["value"][:70] + "..." if len(data["value"]) > 70 else data["value"]

    return security_headers

def get_ip_geolocation(ip_address):

    """Retrieves Geolocation information for the IP Address."""

    if ip_address == "N/A":

        return {"country": "N/A", "city": "N/A", "organization": "N/A", "asn": "N/A"}

    try:

        response = requests.get(f"http://ip-api.com/json/{ip_address}", timeout=5)

        if response.status_code == 200:

            data = response.json()

            return {

                "country": data.get("country", "N/A"),

                "city": data.get("city", "N/A"),

                "organization": data.get("org", "N/A"),

                "asn": data.get("as", "N/A"),

            }

        return {"country": "N/A", "city": "N/A", "organization": "N/A", "asn": "N/A"}

    except Exception:

        return {"country": "N/A", "city": "N/A", "organization": "N/A", "asn": "N/A"}



def get_dns_history(domain):

    """Retrieves historical DNS records (IP history) from ViewDNS.info."""

    dns_history = []

    try:

        url = f"http://viewdns.info/iphistory/?domain={domain}"

        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'}

        response = requests.get(url, timeout=15, headers=headers)

        if response.status_code == 200:

            # Regex to find rows in the IP History table

            # This is brittle and depends on ViewDNS.info's HTML structure

            pattern = re.compile(r'<tr>\s*<td>(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>')

            matches = pattern.findall(response.text)

            # Skip header row and potentially empty rows

            for i, match in enumerate(matches):

                if i == 0 and match[0] == "IP Address": # Skip header row

                    continue

                dns_history.append({

                    "ip_address": match[0],

                    "location": match[1],

                    "owner": match[2],

                    "last_seen": match[3]

                })

    except requests.exceptions.RequestException as e:

        print(f"Error fetching DNS history from ViewDNS.info: {e}")

    return dns_history




def get_social_profiles(domain):
    """Generates search links for common social media platforms."""
    social_profiles = {
        "LinkedIn Search": f"https://www.linkedin.com/search/results/all/?keywords={domain}",
        "Twitter Search": f"https://www.twitter.com/search?q={domain}",
        "Facebook Search": f"https://www.facebook.com/search/top/?q={domain}",
        "GitHub Search": f"https://github.com/search?q={domain}&type=Users",
        "Reddit Search": f"https://www.reddit.com/search/?q={domain}",
    }
    return social_profiles

def get_breach_info(domain):
    """Provides a link to Have I Been Pwned for manual breach checking."""
    return {"Have I Been Pwned": f"https://haveibeenpwned.com/domain/{domain}"}

def get_asn_ip_ranges(asn):
    """Retrieves IP ranges (CIDRs) for a given ASN from Team Cymru's service."""
    ip_ranges = []
    if not asn or asn == "N/A":
        return ip_ranges

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect(("whois.cymru.com", 43))
        s.sendall(f" -v {asn}\r\n".encode())
        response = s.recv(4096).decode()
        s.close()

        for line in response.splitlines():
            if line.startswith(asn):
                parts = line.split()
                if len(parts) >= 3:
                    ip_ranges.append(parts[2]) # BGP Prefix
    except Exception as e:
        print(f"Error fetching IP ranges for ASN {asn}: {e}")
    return ip_ranges

def generate_google_dork_commands(domain):
    """Generates a list of Google Dork commands for the domain."""
    dork_commands = {}
    
    for category, dorks_list in CRITICAL_DORKS.items():
        commands_list = []
        for dork_pattern in dorks_list:
            full_command = f'site:{domain} {dork_pattern}'
            google_search_link = f"https://www.google.com/search?q={requests.utils.quote(full_command)}"
            
            commands_list.append({
                "command": full_command,
                "link": google_search_link
            })
        
        dork_commands[category] = commands_list
            
    return dork_commands


def generate_shodan_search_commands(domain, ip_address):
    """Generates a list of Shodan search commands for the domain and IP."""
    shodan_commands = []
    
    # Domain-based searches
    shodan_commands.append({
        "title": "Domain Search",
        "command": f"hostname:{domain}",
        "link": f"https://www.shodan.io/search?query=hostname%3A{domain}"
    })
    shodan_commands.append({
        "title": "Open Ports (HTTP/HTTPS)",
        "command": f"hostname:{domain} port:80,443",
        "link": f"https://www.shodan.io/search?query=hostname%3A{domain}+port%3A80%2C443"
    })
    shodan_commands.append({
        "title": "WordPress Sites",
        "command": f"hostname:{domain} wordpress",
        "link": f"https://www.shodan.io/search?query=hostname%3A{domain}+wordpress"
    })
    shodan_commands.append({
        "title": "Nginx Servers",
        "command": f"hostname:{domain} nginx",
        "link": f"https://www.shodan.io/search?query=hostname%3A{domain}+nginx"
    })
    shodan_commands.append({
        "title": "Apache Servers",
        "command": f"hostname:{domain} apache",
        "link": f"https://www.shodan.io/search?query=hostname%3A{domain}+apache"
    })
    shodan_commands.append({
        "title": "IIS Servers",
        "command": f"hostname:{domain} iis",
        "link": f"https://www.shodan.io/search?query=hostname%3A{domain}+iis"
    })
    shodan_commands.append({
        "title": "Vulnerable Services",
        "command": f"hostname:{domain} has_vuln:true",
        "link": f"https://www.shodan.io/search?query=hostname%3A{domain}+has_vuln%3Atrue"
    })
    shodan_commands.append({
        "title": "SSL Certificates",
        "command": f"hostname:{domain} ssl.cert.subject.cn:{domain}",
        "link": f"https://www.shodan.io/search?query=hostname%3A{domain}+ssl.cert.subject.cn%3A{domain}"
    })

    # IP-based searches
    if ip_address and ip_address != "N/A":
        shodan_commands.append({
            "title": "IP Search",
            "command": f"ip:{ip_address}",
            "link": f"https://www.shodan.io/search?query=ip%3A{ip_address}"
        })
        shodan_commands.append({
            "title": "Open Ports (HTTP/HTTPS) for IP",
            "command": f"ip:{ip_address} port:80,443",
            "link": f"https://www.shodan.io/search?query=ip%3A{ip_address}+port%3A80%2C443"
        })
        shodan_commands.append({
            "title": "Vulnerable Services for IP",
            "command": f"ip:{ip_address} has_vuln:true",
            "link": f"https://www.shodan.io/search?query=ip%3A{ip_address}+has_vuln%3Atrue"
        })

    return shodan_commands


def generate_nmap_commands(domain, ip_address):
    """Generates a list of Nmap commands for the domain and IP."""
    nmap_commands = []

    # Domain-based commands
    nmap_commands.append({
        "title": "Top 1000 Ports Scan (Domain)",
        "command": f"nmap -sS -T4 --top-ports 1000 {domain}",
        "description": "Scans the 1000 most common ports on the domain using SYN scan."
    })
    nmap_commands.append({
        "title": "Service & Version Detection (Domain)",
        "command": f"nmap -sV -T4 {domain}",
        "description": "Detects service versions running on open ports for the domain."
    })
    nmap_commands.append({
        "title": "OS Detection (Domain)",
        "command": f"nmap -O -T4 {domain}",
        "description": "Attempts to detect the operating system of the domain's host."
    })
    nmap_commands.append({
        "title": "Aggressive Scan (Domain)",
        "command": f"nmap -A -T4 {domain}",
        "description": "Performs an aggressive scan including OS detection, version detection, script scanning, and traceroute for the domain."
    })
    nmap_commands.append({
        "title": "Full Port Scan (Domain)",
        "command": f"nmap -p- -T4 {domain}",
        "description": "Scans all 65535 ports on the domain. This can take a long time."
    })

    # IP-based commands
    if ip_address and ip_address != "N/A":
        nmap_commands.append({
            "title": "Top 1000 Ports Scan (IP)",
            "command": f"nmap -sS -T4 --top-ports 1000 {ip_address}",
            "description": "Scans the 1000 most common ports on the IP address using SYN scan."
        })
        nmap_commands.append({
            "title": "Service & Version Detection (IP)",
            "command": f"nmap -sV -T4 {ip_address}",
            "description": "Detects service versions running on open ports for the IP address."
        })
        nmap_commands.append({
            "title": "OS Detection (IP)",
            "command": f"nmap -O -T4 {ip_address}",
            "description": "Attempts to detect the operating system of the IP address's host."
        })
        nmap_commands.append({
            "title": "Aggressive Scan (IP)",
            "command": f"nmap -A -T4 {ip_address}",
            "description": "Performs an aggressive scan including OS detection, version detection, script scanning, and traceroute for the IP address."
        })
        nmap_commands.append({
            "title": "Full Port Scan (IP)",
            "command": f"nmap -p- -T4 {ip_address}",
            "description": "Scans all 65535 ports on the IP address. This can take a long time."
        })

    return nmap_commands


def generate_nuclei_commands(domain):
    """Generates a list of Nuclei commands for the domain."""
    nuclei_commands = []
    
    nuclei_commands.append({
        "title": "Basic Scan (HTTPS)",
        "command": f"nuclei -u https://{domain}",
        "description": "Runs a basic scan using Nuclei's default templates on the HTTPS scheme."
    })
    nuclei_commands.append({
        "title": "Basic Scan (HTTP)",
        "command": f"nuclei -u http://{domain}",
        "description": "Runs a basic scan using Nuclei's default templates on the HTTP scheme."
    })
    nuclei_commands.append({
        "title": "CVEs Scan",
        "command": f"nuclei -u https://{domain} -t cves/",
        "description": "Runs templates for known CVEs. You can also run this on HTTP."
    })
    nuclei_commands.append({
        "title": "Technologies Scan",
        "command": f"nuclei -u https://{domain} -t technologies/",
        "description": "Runs templates for specific technologies. You can also run this on HTTP."
    })
    nuclei_commands.append({
        "title": "Exposed Panels Scan",
        "command": f"nuclei -u https://{domain} -t exposed-panels/",
        "description": "Runs templates to find exposed admin panels. You can also run this on HTTP."
    })

    return nuclei_commands

def generate_nikto_commands(domain, ip_address):
    """Generates a list of Nikto commands for the domain."""
    nikto_commands = []

    nikto_commands.append({
        "title": "Basic Scan (Port 80/HTTP)",
        "command": f"nikto -h {domain}",
        "description": "Performs a basic scan against the target on port 80."
    })
    nikto_commands.append({
        "title": "HTTPS Scan (Port 443)",
        "command": f"nikto -h {domain} -ssl",
        "description": "Performs a scan over HTTPS on port 443."
    })
    if ip_address and ip_address != "N/A":
        nikto_commands.append({
            "title": "HTTPS Scan via IP",
            "command": f"nikto -h {ip_address} -ssl",
            "description": f"Performs a scan on {ip_address} over HTTPS for virtual host bypassing."
        })
    nikto_commands.append({
        "title": "Evasion Techniques Scan (-evasion 1)",
        "command": f"nikto -h {domain} -evasion 1",
        "description": "Uses evasion technique 'Random URI encoding (non-UTF8)' to bypass some IDS/IPS."
    })
    nikto_commands.append({
        "title": "Full Scan with All Checks (-Tuning x)",
        "command": f"nikto -h {domain} -Tuning x",
        "description": "Runs all available Nikto checks, which can be very noisy and may take longer."
    })
    
    return nikto_commands


def generate_sqlmap_commands(domain):
    """Generates a list of SQLMap commands in a sequential flow."""
    sqlmap_commands = []
    
    sqlmap_commands.append({
        "title": "1. Discover Databases",
        "command": f'sqlmap -u "https://{domain}/vulnerable.php?id=1" --batch --dbs',
        "description": "Starts by scanning the URL for vulnerabilities and listing all available databases."
    })
    sqlmap_commands.append({
        "title": "2. Discover Tables",
        "command": f'sqlmap -u "https://{domain}/vulnerable.php?id=1" -D database_name --tables --batch',
        "description": "Lists all tables from a specified database. Replace 'database_name' with a name from the previous step."
    })
    sqlmap_commands.append({
        "title": "3. Discover Columns",
        "command": f'sqlmap -u "https://{domain}/vulnerable.php?id=1" -D database_name -T table_name --columns --batch',
        "description": "Lists all columns from a specified table. Replace 'database_name' and 'table_name'."
    })
    sqlmap_commands.append({
        "title": "4. Dump Data",
        "command": f'sqlmap -u "https://{domain}/vulnerable.php?id=1" -D database_name -T table_name --dump --batch',
        "description": "Dumps all data from a specified table. Replace 'database_name' and 'table_name'."
    })

    return sqlmap_commands

def generate_xsstrike_commands(domain):
    """Generates a list of XSStrike commands."""
    xsstrike_commands = []

    xsstrike_commands.append({
        "title": "Scan a Single URL",
        "command": f'xsstrike -u "https://{domain}/path?param=value"',
        "description": "Scans a single URL for XSS vulnerabilities. Replace the URL with a real one containing parameters."
    })
    xsstrike_commands.append({
        "title": "Crawl and Scan",
        "command": f"xsstrike -u https://{domain} --crawl",
        "description": "Crawls the website and scans every discovered page for XSS."
    })
    xsstrike_commands.append({
        "title": "Find Hidden Parameters",
        "command": f"xsstrike -u https://{domain} --params",
        "description": "Parses the page to find potential parameters (GET & POST)."
    })
    xsstrike_commands.append({
        "title": "Scan with POST Data",
        "command": f'xsstrike -u "https://{domain}/search" --data "q=test"',
        "description": "Scans a POST request with the provided data."
    })

    return xsstrike_commands

def generate_dalfox_commands(domain):
    """Generates a list of DalFox commands."""
    dalfox_commands = []

    dalfox_commands.append({
        "title": "Scan a Single URL",
        "command": f"dalfox url https://{domain}/path?param=value",
        "description": "Scans a single URL for XSS vulnerabilities. Replace the URL with a real one."
    })
    dalfox_commands.append({
        "title": "Scan from Pipe (with other tools)",
        "command": f"cat urls.txt | dalfox pipe",
        "description": "Scans a list of URLs from a file (e.g., urls.txt) piped into DalFox."
    })
    dalfox_commands.append({
        "title": "Crawl and Scan",
        "command": f"dalfox url https://{domain} --crawl",
        "description": "Crawls the website and scans every discovered page for XSS."
    })
    dalfox_commands.append({
        "title": "Blind XSS Scan",
        "command": f"dalfox url https://{domain}/path?param=value -b your-xss-hunter.xss.ht",
        "description": "Sends blind XSS payloads to a callback service like XSS Hunter."
    })

    return dalfox_commands


def generate_content_discovery_commands(domain):
    """Generates commands for content discovery tools."""
    commands = []
    
    # Gobuster
    commands.append({
        "tool": "Gobuster",
        "title": "Directory Brute-force (Common)",
        "command": f"gobuster dir -u https://{domain} -w /path/to/wordlist.txt",
        "description": "Uses Gobuster to find common directories. Replace /path/to/wordlist.txt with your wordlist path (e.g., /usr/share/wordlists/dirbuster/directory-list-2.3-medium.txt)."
    })

    # Feroxbuster
    commands.append({
        "tool": "Feroxbuster",
        "title": "Recursive Directory Scan",
        "command": f"feroxbuster -u https://{domain}",
        "description": "Uses Feroxbuster for a recursive content discovery scan with its default wordlist."
    })

    # Dirsearch
    commands.append({
        "tool": "Dirsearch",
        "title": "Basic Scan with Extensions",
        "command": f"dirsearch -u https://{domain} -e .php,.js,.html,.json",
        "description": "Uses Dirsearch to find content, focusing on specific extensions."
    })

    # Ffuf
    commands.append({
        "tool": "Ffuf",
        "title": "Directory Brute-force (Common)",
        "command": f"ffuf -u https://{domain}/FUZZ -w /path/to/wordlist.txt",
        "description": "Uses ffuf to find common directories. Replace /path/to/wordlist.to/wordlist.txt with your wordlist path."
    })
    commands.append({
        "tool": "Ffuf",
        "title": "Subdomain Brute-force (VHOST)",
        "command": f"ffuf -u https://{domain} -H \"Host: FUZZ.{domain}\" -w /path/to/subdomains.txt",
        "description": "Uses ffuf for virtual host (subdomain) discovery. Replace /path/to/subdomains.txt with your subdomain wordlist."
    })

    # Wfuzz
    commands.append({
        "tool": "Wfuzz",
        "title": "Directory Brute-force (Common)",
        "command": f"wfuzz -c -z file,/path/to/wordlist.txt --hc 404 https://{domain}/FUZZ",
        "description": "Uses Wfuzz to find common directories. Replace /path/to/wordlist.txt with your wordlist path."
    })
    commands.append({
        "tool": "Wfuzz",
        "title": "Parameter Fuzzing",
        "command": f"wfuzz -c -z file,/path/to/params.txt --hc 404 https://{domain}/path?FUZZ=value",
        "description": "Uses Wfuzz to fuzz for hidden parameters. Replace /path/to/params.txt with your parameter wordlist and the URL."
    })

    # Arjun
    commands.append({
        "tool": "Arjun",
        "title": "Find Hidden Parameters",
        "command": f"arjun -u https://{domain}/path",
        "description": "Uses Arjun to find hidden HTTP parameters in a given URL. Replace the URL with a target URL."
    })
    commands.append({
        "tool": "Arjun",
        "title": "Scan Multiple URLs from File",
        "command": f"arjun -i urls.txt",
        "description": "Uses Arjun to scan multiple URLs listed in 'urls.txt' for hidden parameters."
    })

    # Kiterunner
    commands.append({
        "tool": "Kiterunner",
        "title": "Scan with Default Wordlist",
        "command": f"kr scan -u https://{domain}",
        "description": "Uses Kiterunner to scan for endpoints and routes using its default wordlists."
    })
    commands.append({
        "tool": "Kiterunner",
        "title": "Scan with Specific Wordlist (e.g., raft-large-directories)",
        "command": f"kr scan -u https://{domain} -w raft-large-directories",
        "description": "Uses Kiterunner with a specific wordlist for more targeted discovery."
    })

    return commands

def generate_bug_bounty_commands(domain):
    """Generates a comprehensive list of commands for bug bounty hunting."""
    bug_bounty_commands = {
        "Subdomain Enumeration": [
            {
                "title": "Basic Subdomain Discovery",
                "description": "Discovers subdomains using subfinder with recursive enumeration and saves results to a file.",
                "command": f"subfinder -d {domain} -all -recursive > sub{domain}.txt"
            },
            {
                "title": "Live Subdomain Filtering",
                "description": "Filters discovered subdomains using httpx and saves the alive ones to a file.",
                "command": f"cat sub{domain}.txt | httpx-toolkit -ports 80,443,8080,8000,8888 -threads 200 > sub{domain}s_alive.txt"
            },
            {
                "title": "Subdomain Takeover Check",
                "description": "Checks for subdomain takeover vulnerabilities using subzy.",
                "command": f"subzy run --targets sub{domain}s_alive.txt --concurrency 100 --hide_fails --verify_ssl"
            }
        ],
        "URL Collection": [
            {
                "title": "Passive URL Collection",
                "description": "Collects URLs from various sources and saves them to a file.",
                "command": f"katana -u sub{domain}s_alive.txt -d 5 -ps -pss waybackarchive,commoncrawl,alienvault -kf -jc -fx -ef woff,css,png,svg,jpg,woff2,jpeg,gif,svg -o allurls.txt"
            },
            {
                "title": "Advanced URL Fetching",
                "description": "Collects URLs from various sources and saves them to a file.",
                "command": f"echo {domain} | katana -d 5 -ps -pss waybackarchive,commoncrawl,alienvault -f qurl | urldedupe >output.txt"
            },
            {
                "title": "GAU URL Collection",
                "description": "Collects URLs using GAU and saves them to a file.",
                "command": f"echo {domain} | gau --mc 200 | urldedupe >urls.txt"
            }
        ],
        "Sensitive Data Discovery": [
            {
                "title": "Sensitive File Detection",
                "description": "Detects sensitive files on the web server.",
                "command": "cat allurls.txt | grep -E \"\\.xls|\\.xml|\\.xlsx|\\.json|\\.pdf|\\.sql|\\.doc|\\.docx|\\.pptx|\\.txt|\\.zip|\\.tar\\.gz|\\.tgz|\\.bak|\\.7z|\\.rar|\\.log|\\.cache|\\.secret|\\.db|\\.backup|\\.yml|\\.gz|\\.config|\\.csv|\\.yaml|\\.md|\\.md5\""
            },
            {
                "title": "Information Disclosure Dork",
                "description": "Searches for information disclosure vulnerabilities using a dork.",
                "command": f"site:*.{domain} (ext:doc OR ext:docx OR ext:odt OR ext:pdf OR ext:rtf OR ext:ppt OR ext:pptx OR ext:csv OR ext:xls OR ext:xlsx OR ext:txt OR ext:xml OR ext:json OR ext:zip OR ext:rar OR ext:md OR ext:log OR ext:bak OR ext:conf OR ext:sql)"
            },
            {
                "title": "Git Repository Detection",
                "description": "Detects Git repositories on the web server.",
                "command": f"cat {domain}s.txt | grep \"SUCCESS\" | gf urls | httpx-toolkit -sc -server -cl -path \"/.git/\" -mc 200 -location -ms \"Index of\" -probe"
            },
            {
                "title": "Information Disclosure Scanner",
                "description": "Checks for information disclosure vulnerabilities using a scanner.",
                "command": f"echo https://{domain} | gau | grep -E \"\\.(xls|xml|xlsx|json|pdf|sql|doc|docx|pptx|txt|zip|tar\\.gz|tgz|bak|7z|rar|log|cache|secret|db|backup|yml|gz|config|csv|yaml|md|md5|tar|xz|7zip|p12|pem|key|crt|csr|sh|pl|py|java|class|jar|war|ear|sqlitedb|sqlite3|dbf|db3|accdb|mdb|sqlcipher|gitignore|env|ini|conf|properties|plist|cfg)$\""
            },
            {
                "title": "AWS S3 Bucket Finder",
                "description": "Searches for AWS S3 buckets associated with the target.",
                "command": f"s3scanner scan -d {domain}"
            },
            {
                "title": "API Key Finder",
                "description": "Searches for exposed API keys and tokens in JavaScript files.",
                "command": "cat allurls.txt | grep -E \"\\.js$\" | httpx-toolkit -mc 200 -content-type | grep -E \"application/javascript|text/javascript\" | cut -d' ' -f1 | xargs -I% curl -s % | grep -E \"(API_KEY|api_key|apikey|secret|token|password)\""
            }
        ],
        "XSS Testing": [
            {
                "title": "XSS Hunting Pipeline",
                "description": "Collects XSS vulnerabilities using various tools and saves them to a file.",
                "command": f"echo https://{domain}/ | gau | gf xss | uro | Gxss | kxss | tee xss_output.txt"
            },
            {
                "title": "XSS with Dalfox",
                "description": "Uses Dalfox to scan for XSS vulnerabilities.",
                "command": "cat xss_params.txt | dalfox pipe --blind https://your-collaborator-url --waf-bypass --silence"
            },
            {
                "title": "Stored XSS Finder",
                "description": "Find potential stored XSS vulnerabilities by scanning forms.",
                "command": "cat urls.txt | grep -E \"(login|signup|register|forgot|password|reset)\" | httpx -silent | nuclei -t nuclei-templates/vulnerabilities/xss/ -severity critical,high"
            },
            {
                "title": "DOM XSS Detection",
                "description": "Detects potential DOM-based XSS vulnerabilities.",
                "command": "cat js_files.txt | Gxss -c 100 | sort -u | dalfox pipe -o dom_xss_results.txt"
            }
        ],
        "LFI Testing": [
            {
                "title": "LFI Methodology",
                "description": "Tests for Local File Inclusion (LFI) vulnerabilities using various methods.",
                "command": f"echo \"https://{domain}/\" | gau | gf lfi | uro | sed 's/=.*/=/' | qsreplace \"FUZZ\" | sort -u | xargs -I{{}} ffuf -u {{}} -w payloads/lfi.txt -c -mr \"root:(x|\\*|\\$[^\\:]*):0:0:\" -v"
            }
        ],
        "CORS Testing": [
            {
                "title": "Basic CORS Check",
                "description": "Checks the Cross-Origin Resource Sharing (CORS) policy of a website.",
                "command": f"curl -H \"Origin: http://{domain}\" -I https://{domain}/wp-json/"
            },
            {
                "title": "CORScanner",
                "description": "Fast CORS misconfiguration scanner that helps identify potential CORS vulnerabilities.",
                "command": f"python3 CORScanner.py -u https://{domain} -d -t 10"
            },
            {
                "title": "CORS Nuclei Scan",
                "description": "Uses Nuclei to scan for CORS misconfigurations across multiple domains.",
                "command": f"cat {domain}s.txt | httpx -silent | nuclei -t nuclei-templates/vulnerabilities/cors/ -o cors_results.txt"
            },
            {
                "title": "CORS Origin Reflection Test",
                "description": "Tests for origin reflection vulnerability in CORS configuration.",
                "command": f"curl -H \"Origin: https://evil.com\" -I https://{domain}/api/data | grep -i \"access-control-allow-origin: https://evil.com\""
            }
        ],
        "WordPress Scanning": [
            {
                "title": "Aggressive WordPress Scan",
                "description": "Scans a WordPress website for vulnerabilities and saves the results to a file.",
                "command": f"wpscan --url https://{domain} --disable-tls-checks --api-token YOUR_TOKEN -e at -e ap -e u --enumerate ap --plugins-detection aggressive --force"
            }
        ],
        "Network Scanning": [
            {
                "title": "Naabu Scan",
                "description": "Scans for open ports and services using Naabu.",
                "command": "naabu -list ip.txt -c 50 -nmap-cli 'nmap -sV -SC' -o naabu-full.txt"
            },
            {
                "title": "Nmap Full Scan",
                "description": "Performs a full port scan using Nmap.",
                "command": f"nmap -p- --min-rate 1000 -T4 -A {domain} -oA fullscan"
            },
            {
                "title": "Masscan",
                "description": "Scans for open ports and services using Masscan.",
                "command": f"masscan -p0-65535 {domain} --rate 100000 -oG masscan-results.txt"
            }
        ],
        "Parameter Discovery": [
            {
                "title": "Arjun Passive",
                "description": "Passively discovers parameters using Arjun.",
                "command": f"arjun -u https://{domain}/endpoint.php -oT arjun_output.txt -t 10 --rate-limit 10 --passive -m GET,POST --headers \"User-Agent: Mozilla/5.0\""
            },
            {
                "title": "Arjun Wordlist",
                "description": "Uses Arjun to discover parameters using a custom wordlist.",
                "command": f"arjun -u https://{domain}/endpoint.php -oT arjun_output.txt -m GET,POST -w /usr/share/wordlists/seclists/Discovery/Web-Content/burp-parameter-names.txt -t 10 --rate-limit 10 --headers \"User-Agent: Mozilla/5.0\""
            }
        ],
        "JavaScript Analysis": [
            {
                "title": "JS File Hunting",
                "description": "Collects JavaScript files from a website and analyzes them.",
                "command": f"echo {domain} | katana -d 5 | grep -E \"\\.js$\" | nuclei -t /path/to/nuclei-templates/http/exposures/ -c 30"
            },
            {
                "title": "JS File Analysis",
                "description": "Analyzes collected JavaScript files.",
                "command": "cat alljs.txt | nuclei -t /path/to/nuclei-templates/http/exposures/"
            }
        ],
        "Content Type Filtering": [
            {
                "title": "Content Type Check",
                "description": "Checks the content type of URLs.",
                "command": f"echo {domain} | gau | grep -Eo '(\\/[^\\/]+)\\.(php|asp|aspx|jsp|jsf|cfm|pl|perl|cgi|htm|html)$' | httpx -status-code -mc 200 -content-type | grep -E 'text/html|application/xhtml+xml'"
            },
            {
                "title": "JavaScript Content Check",
                "description": "Checks for JavaScript content in URLs.",
                "command": f"echo {domain} | gau | grep '\\.js-php-jsp-other extens$' | httpx -status-code -mc 200 -content-type | grep 'application/javascript'"
            }
        ],
        "Shodan Dorks": [
            {
                "title": "SSL Certificate Search",
                "description": "Searches for SSL certificates using Shodan.",
                "command": f"Ssl.cert.subject.CN:\"{domain}\" 200"
            }
        ],
        "FFUF Request File Method": [
            {
                "title": "LFI with Request File",
                "description": "Uses FFUF to bruteforce LFI vulnerabilities using a request file.",
                "command": "ffuf -request lfi -request-proto https -w /root/wordlists/offensive\\ payloads/LFI\\ payload.txt -c -mr \"root:\""
            },
            {
                "title": "XSS with Request File",
                "description": "Uses FFUF to bruteforce XSS vulnerabilities using a request file.",
                "command": "ffuf -request xss -request-proto https -w /root/wordlists/xss-payloads.txt -c -mr \"<script>alert('XSS')</script>\""
            }
        ],
        "Advanced Techniques": [
            {
                "title": "XSS/SSRF Header Testing",
                "description": "Tests for XSS and SSRF vulnerabilities using various methods.",
                "command": f"cat {domain}s.txt | assetfinder --subs-only| httprobe | while read url; do xss1=$(curl -s -L $url -H 'X-Forwarded-For: xss.yourburpcollabrotor'|grep xss) xss2=$(curl -s -L $url -H 'X-Forwarded-Host: xss.yourburpcollabrotor'|grep xss) xss3=$(curl -s -L $url -H 'Host: xss.yourburpcollabrotor'|grep xss) xss4=$(curl -s -L $url --request-target http://burpcollaborator/ --max-time 2); echo -e \"\\e[1;32m$url\\e[0m\"\"\\n\"\"Method[1] X-Forwarded-For: xss+ssrf => $xss1\"\"\\n\"\"Method[2] X-Forwarded-Host: xss+ssrf ==> $xss2\"\"\\n\"\"Method[3] Host: xss+ssrf ==> $xss3\"\"\\n\"\"Method[4] GET http://xss.yourburpcollabrotor HTTP/1.1 \"\"\\n\";done"
            }
        ]
    }
    return bug_bounty_commands



def analyze_vulnerabilities(result):
    """Analyzes the full scan result to create a summary of potential vulnerabilities."""
    vulnerabilities = []

    # Helper to map priority code to risk rating string
    def get_risk_rating(priority_code):
        if priority_code == "P1": return "Critical"
        if priority_code == "P2": return "High"
        if priority_code == "P3": return "Medium"
        if priority_code == "P4": return "Low"
        return "Informational" # Default for P5 or other

    # 1. DMARC Record Check for Snooping Vulnerability
    dmarc_record = result.get("dmarc_record", [])
    if any("p=none" in record for record in dmarc_record):
        vulnerabilities.append({
            "type": "Email Spoofing",
            "description": "DMARC policy 'p=none' found. The domain is vulnerable to email snooping and spoofing attacks.",
            "risk_rating": get_risk_rating("P3"),
            "cwe_id": "CWE-284", # Improper Access Control
            "cvss_score": "5.3 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N)",
            "remediation": "Change DMARC policy to 'p=quarantine' or 'p=reject' to prevent email spoofing. Ensure proper SPF and DKIM records are configured.",
            "evidence": "DMARC TXT record contains 'p=none'.",
            "reference": "https://dmarc.org/overview/"
        })

    # 2. Missing or Misconfigured Security Headers
    security_headers = result.get("security_headers_status", {})
    for header, details in security_headers.items():
        if details["status"] == "MISSING":
            priority_code = "P2" if header in ["Content-Security-Policy", "X-Frame-Options"] else "P3"
            cwe = "CWE-693" # Protection Mechanism Failure
            cvss = "6.1 (CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N)" # Example, varies by header
            remediation_text = f"Implement the '{header}' security header with appropriate values to mitigate risks like {details['purpose'].lower()}."
            evidence_text = f"HTTP response headers are missing the '{header}' header."
            reference_link = "https://owasp.org/www-project-secure-headers/"

            if header == "Strict-Transport-Security":
                cwe = "CWE-319" # Cleartext Transmission of Sensitive Information
                cvss = "5.3 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N)"
                remediation_text = "Implement HSTS (Strict-Transport-Security) header to force HTTPS communication and protect against protocol downgrade attacks."
                reference_link = "https://owasp.org/www-project-secure-headers/#hsts"
            elif header == "X-Frame-Options":
                cwe = "CWE-1021" # Improper Restriction of Rendered UI Layers
                cvss = "6.5 (CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:U/C:N/I:L/A:N)"
                remediation_text = "Implement X-Frame-Options header (e.g., 'DENY' or 'SAMEORIGIN') to prevent clickjacking attacks."
                reference_link = "https://owasp.org/www-project-secure-headers/#x-frame-options"
            elif header == "Content-Security-Policy":
                cwe = "CWE-79" # Improper Neutralization of Input During Web Page Generation ('Cross-site Scripting')
                cvss = "7.5 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N)"
                remediation_text = "Implement a strong Content-Security-Policy (CSP) header to mitigate Cross-Site Scripting (XSS) and other content injection attacks."
                reference_link = "https://owasp.org/www-project-secure-headers/#csp"
            elif header == "X-Content-Type-Options":
                cwe = "CWE-16" # Configuration
                cvss = "4.3 (CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:U/C:N/I:L/A:N)"
                remediation_text = "Implement X-Content-Type-Options: nosniff header to prevent browsers from MIME-sniffing a response away from the declared content-type."
                reference_link = "https://owasp.org/www-project-secure-headers/#x-content-type-options"
            elif header == "Referrer-Policy":
                cwe = "CWE-200" # Exposure of Sensitive Information to an Unauthorized Actor
                cvss = "3.1 (CVSS:3.1/AV:N/AC:H/PR:N/UI:R/S:U/C:L/I:N/A:N)"
                remediation_text = "Implement Referrer-Policy header to control how much referrer information is sent with requests, preventing sensitive data leakage."
                reference_link = "https://owasp.org/www-project-secure-headers/#referrer-policy"
            elif header == "Permissions-Policy":
                cwe = "CWE-693" # Protection Mechanism Failure
                cvss = "2.6 (CVSS:3.1/AV:N/AC:H/PR:N/UI:R/S:U/C:N/I:N/A:N)"
                remediation_text = "Implement Permissions-Policy header to allow or deny the use of browser features in its own frame and in iframes it embeds."
                reference_link = "https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Permissions-Policy"

            vulnerabilities.append({
                "type": "Security Hardening",
                "description": f"Missing security header: <span style='color: #FF5555;'>{header}</span>. Exposes the site to risks like {details['purpose'].lower()}.",
                "risk_rating": get_risk_rating(priority_code),
                "cwe_id": cwe,
                "cvss_score": cvss,
                "remediation": remediation_text,
                "evidence": evidence_text,
                "reference": reference_link
            })

    # 3. Sensitive File Exposure
    sensitive_files = result.get("file_checks", {})
    if sensitive_files:
        for path, url in sensitive_files.items():
            priority_code = "P2"
            cwe = "CWE-200" # Exposure of Sensitive Information to an Unauthorized Actor
            cvss = "6.5 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N)"
            remediation_text = f"Remove or restrict access to the sensitive file '{path}'. Ensure proper access controls are in place and sensitive data is not publicly exposed."
            evidence_text = f"Sensitive file found at: {url}"
            reference_link = "https://owasp.org/www-project-top-ten/2021/A01_2021-Broken_Access_Control"

            if any(ext in path for ext in [".env", ".sql", "credentials", "password", ".git"]):
                priority_code = "P1"
                cvss = "9.8 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H)" # Critical if credentials/source code
                remediation_text = f"Immediately remove the sensitive file '{path}' from public access. Rotate any exposed credentials. Review version control for accidental commits of sensitive data."
            elif any(ext in path for ext in [".zip", "config", "backup"]):
                priority_code = "P2"
                cvss = "7.5 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N)" # High for backups/configs
                remediation_text = f"Remove the backup/configuration file '{path}' from public access. Ensure backups are stored securely and not in web-accessible directories."

            vulnerabilities.append({
                "type": "Information Leak",
                "description": f"A potentially sensitive file or directory was found: <span style='color: #FF5555;'>{url}</span>",
                "risk_rating": get_risk_rating(priority_code),
                "cwe_id": cwe,
                "cvss_score": cvss,
                "remediation": remediation_text,
                "evidence": evidence_text,
                "reference": reference_link
            })

    # 4. Open Directories
    open_dirs = result.get("open_directories", [])
    if open_dirs:
        for url in open_dirs:
            vulnerabilities.append({
                "type": "Configuration Weakness",
                "description": f"Directory listing is enabled, which might expose sensitive files: <span style='color: #FF5555;'>{url}</span>",
                "risk_rating": get_risk_rating("P3"),
                "cwe_id": "CWE-548", # Exposure of Information Through Directory Listing
                "cvss_score": "5.3 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N)",
                "remediation": "Disable directory listing on the web server. Configure the server to return a 403 Forbidden error or serve a default page instead.",
                "evidence": f"Directory listing enabled at: {url}",
                "reference": "https://owasp.org/www-project-top-ten/2021/A05_2021-Security_Misconfiguration"
            })

    # 5. Exposed Login Pages
    login_pages = result.get("login_page_discovery", [])
    if login_pages:
        vulnerabilities.append({
            "type": "Information Leak",
            "description": f"<span style='color: #FF5555;'>{len(login_pages)} potential admin/login panels</span> were discovered and should be reviewed.",
            "risk_rating": get_risk_rating("P4"),
            "cwe_id": "CWE-200", # Exposure of Sensitive Information to an Unauthorized Actor
            "cvss_score": "2.6 (CVSS:3.1/AV:N/AC:H/PR:N/UI:R/S:U/C:N/I:N/A:N)",
            "remediation": "Review exposed login/admin panels. Ensure strong authentication mechanisms (MFA), rate limiting, and IP restrictions are in place. Consider moving sensitive panels to a non-public network.",
            "evidence": f"Discovered login/admin pages: {', '.join(login_pages[:3])}{'...' if len(login_pages) > 3 else ''}",
            "reference": "https://owasp.org/www-project-top-ten/2021/A07_2021-Identification_and_Authentication_Failures"
        })

    # 6. Verbose Error Messages
    error_details = result.get("error_analysis", {})
    if error_details.get("found_errors"):
        vulnerabilities.append({
            "type": "Information Leak",
            "description": "The application shows <span style='color: #FF5555;'>verbose error messages (like stack traces)</span>, which can reveal internal server paths and code logic.",
            "risk_rating": get_risk_rating("P3"),
            "cwe_id": "CWE-200", # Exposure of Sensitive Information to an Unauthorized Actor
            "cvss_score": "5.3 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N)",
            "remediation": "Configure the application to display generic error messages to users. Log detailed error information internally only. Disable debug mode in production environments.",
            "evidence": f"Verbose error messages found on: {', '.join(error_details['found_errors'][:3])}{'...' if len(error_details['found_errors']) > 3 else ''}",
            "reference": "https://owasp.org/www-project-top-ten/2021/A05_2021-Security_Misconfiguration"
        })

    # 7. Outdated Technology Versions (Expanded)
    techs = result.get("technology_footprint", {}).get("technologies", [])
    outdated_tech_map = {
        "php": "8.0", "jquery": "3.6.0", "wordpress": "6.0", "apache": "2.4.52",
        "nginx": "1.21.0", "joomla": "4.1", "drupal": "9.3", "react": "17.0.2",
        "angular": "13.0.0", "bootstrap": "5.1.3"
    }
    for tech_string in techs:
        try:
            parts = tech_string.split(" ")
            if len(parts) > 1:
                tech_name = parts[0].lower()
                version_str = parts[1]
                if tech_name in outdated_tech_map:
                    if LooseVersion(version_str) < LooseVersion(outdated_tech_map[tech_name]):
                        vulnerabilities.append({
                            "type": "Outdated Software",
                            "description": f"The software <span style='color: #FF5555;'>'{tech_string}'</span> is outdated and may have known exploits. (Recommended version > {outdated_tech_map[tech_name]})",
                            "risk_rating": get_risk_rating("P2"),
                            "cwe_id": "CWE-1104", # Use of Unmaintained Third Party Components
                            "cvss_score": "7.5 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N)", # High, as it can lead to RCE/data breach
                            "remediation": f"Update '{tech_string}' to the latest stable version (e.g., > {outdated_tech_map[tech_name]}) to patch known vulnerabilities. Regularly monitor for security advisories.",
                            "evidence": f"Detected '{tech_string}' which is older than recommended version {outdated_tech_map[tech_name]}.",
                            "reference": f"https://cve.mitre.org/cgi-bin/cvekey.cgi?keyword={tech_name}" # Generic CVE search
                        })
        except Exception:
            continue

    # 8. Exposed API Endpoints
    if result.get("api_endpoints"):
        vulnerabilities.append({
            "type": "Information Leak",
            "description": f"<span style='color: #FF5555;'>{len(result.get('api_endpoints',[]))} API endpoints</span> were discovered. They should be checked for proper authorization.",
            "risk_rating": get_risk_rating("P4"),
            "cwe_id": "CWE-200", # Exposure of Sensitive Information to an Unauthorized Actor
            "cvss_score": "2.6 (CVSS:3.1/AV:N/AC:H/PR:N/UI:R/S:U/C:N/I:N/A:N)",
            "remediation": "Review all exposed API endpoints for proper authentication, authorization, and input validation. Implement API gateway security measures. Ensure sensitive data is not exposed.",
            "evidence": f"Discovered API endpoints: {', '.join(result['api_endpoints'][:3])}{'...' if len(result['api_endpoints']) > 3 else ''}",
            "reference": "https://owasp.org/www-project-api-security/"
        })

    # 9. Insecure Session Management (Cookies)
    session_details = result.get("session_management", {})
    if session_details.get("cookies"):
        for cookie in session_details["cookies"]:
            cookie_name = cookie.get('name', 'N/A')
            if not cookie.get("httponly"):
                vulnerabilities.append({
                    "type": "Session Security",
                    "description": f"Cookie <span style='color: #FF9500;'>'{cookie_name}'</span> is missing the <span style='color: #FF5555;'>HttpOnly</span> flag, making it accessible to client-side scripts.",
                    "risk_rating": get_risk_rating("P3"),
                    "cwe_id": "CWE-79", # Improper Neutralization of Input During Web Page Generation ('Cross-site Scripting')
                    "cvss_score": "6.1 (CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N)",
                    "remediation": f"Set the 'HttpOnly' flag for cookie '{cookie_name}' to prevent client-side scripts from accessing it, mitigating XSS risks.",
                    "evidence": f"Cookie '{cookie_name}' is missing the HttpOnly flag.",
                    "reference": "https://owasp.org/www-project-secure-headers/#httponly"
                })
            if not cookie.get("secure"):
                vulnerabilities.append({
                    "type": "Session Security",
                    "description": f"Cookie <span style='color: #FF9500;'>'{cookie_name}'</span> is missing the <span style='color: #FF5555;'>Secure</span> flag, allowing it to be sent over unencrypted connections.",
                    "risk_rating": get_risk_rating("P3"),
                    "cwe_id": "CWE-319", # Cleartext Transmission of Sensitive Information
                    "cvss_score": "5.3 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N)",
                    "remediation": f"Set the 'Secure' flag for cookie '{cookie_name}' to ensure it is only sent over HTTPS connections, protecting against man-in-the-middle attacks.",
                    "evidence": f"Cookie '{cookie_name}' is missing the Secure flag.",
                    "reference": "https://owasp.org/www-project-secure-headers/#secure"
                })
            if not cookie.get("samesite"):
                vulnerabilities.append({
                    "type": "Session Security",
                    "description": f"Cookie <span style='color: #FF9500;'>'{cookie_name}'</span> is missing the <span style='color: #FF5555;'>SameSite</span> attribute, increasing CSRF risk.",
                    "risk_rating": get_risk_rating("P3"),
                    "cwe_id": "CWE-352", # Cross-Site Request Forgery (CSRF)
                    "cvss_score": "6.5 (CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:U/C:N/I:L/A:N)",
                    "remediation": f"Set the 'SameSite' attribute for cookie '{cookie_name}' (e.g., 'Lax' or 'Strict') to mitigate Cross-Site Request Forgery (CSRF) attacks.",
                    "evidence": f"Cookie '{cookie_name}' is missing the SameSite attribute.",
                    "reference": "https://owasp.org/www-project-secure-headers/#samesite"
                })

    # 10. Public WHOIS Information
    whois_info = result.get("whois", {})
    if whois_info and not whois_info.get("error"):
        whois_text = str(whois_info).lower()
        privacy_keywords = ["redacted for privacy", "whoisguard", "privacy protection", "private registration", "domains by proxy"]
        if not any(keyword in whois_text for keyword in privacy_keywords):
            vulnerabilities.append({
                "type": "Information Leak",
                "description": "WHOIS information appears to be public, potentially exposing registrant's personal data. <span style='color: #FF9500;'>Review for sensitive details.</span>",
                "risk_rating": get_risk_rating("P4"),
                "cwe_id": "CWE-200", # Exposure of Sensitive Information to an Unauthorized Actor
                "cvss_score": "2.6 (CVSS:3.1/AV:N/AC:H/PR:N/UI:R/S:U/C:N/I:N/A:N)",
                "remediation": "Consider enabling WHOIS privacy protection services to hide registrant details and reduce exposure of personal information.",
                "evidence": "WHOIS query returned public registrant information.",
                "reference": "https://www.icann.org/resources/pages/whois-2017-10-26-en"
            })

    # 11. Missing CDN/WAF Protection
    footprint = result.get("technology_footprint", {})
    if footprint.get("cdn_waf") == "None Detected":
        vulnerabilities.append({
            "type": "Security Hardening",
            "description": "No CDN or WAF was detected. The application may be more vulnerable to DDoS and web attacks.",
            "risk_rating": get_risk_rating("P4"),
            "cwe_id": "CWE-693", # Protection Mechanism Failure
            "cvss_score": "3.7 (CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:N/A:L)",
            "remediation": "Consider implementing a Web Application Firewall (WAF) and/or a Content Delivery Network (CDN) to enhance security, protect against DDoS attacks, and improve performance.",
            "evidence": "No common CDN/WAF headers or server signatures detected.",
            "reference": "https://owasp.org/www-project-top-ten/2021/A05_2021-Security_Misconfiguration"
        })

    # 12. Potentially Vulnerable URL Parameters
    found_params = result.get("found_parameters", [])
    vulnerable_param_keywords = ['id', 'redirect', 'url', 'page', 'file', 'path', 'query', 'search', 'cat', 'dir', 'action', 'inc', 'next', 'view', 'q']
    found_vuln_params = set()
    if found_params:
        for param_path in found_params:
            # Extract parameter name more robustly
            match = re.search(r'[?&]([^=]+)=', param_path)
            if match:
                param_name = match.group(1)
                if param_name in vulnerable_param_keywords:
                    found_vuln_params.add(param_path)
    if found_vuln_params:
        vulnerabilities.append({
            "type": "Potential Vulnerability",
            "description": f"Found <span style='color: #FF5555;'>{len(found_vuln_params)} URL(s) with parameters</span> that are often associated with vulnerabilities like XSS, SQLi, or LFI. Manual testing is advised.",
            "risk_rating": get_risk_rating("P3"),
            "cwe_id": "CWE-74", # Improper Neutralization of Special Elements in Output
            "cvss_score": "6.5 (CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N)", # General score for parameter-based vulns
            "remediation": "Thoroughly test these parameters for common web vulnerabilities (XSS, SQLi, LFI, Open Redirect). Implement strict input validation and output encoding for all user-supplied data.",
            "evidence": f"URLs with potentially vulnerable parameters: {', '.join(list(found_vuln_params)[:3])}{'...' if len(found_vuln_params) > 3 else ''}",
            "reference": "https://owasp.org/www-project-top-ten/2021/A03_2021-Injection"
        })

    # 13. Server Version Information Leak
    if footprint.get("server_version", "N/A") != "N/A":
        vulnerabilities.append({
            "type": "Information Leak",
            "description": f"The server version is exposed: <span style='color: #FF9500;'>{footprint.get('server_type')} {footprint.get('server_version')}</span>. This can help attackers find specific exploits.",
            "risk_rating": get_risk_rating("P4"),
            "cwe_id": "CWE-200", # Exposure of Sensitive Information to an Unauthorized Actor
            "cvss_score": "2.6 (CVSS:3.1/AV:N/AC:H/PR:N/UI:R/S:U/C:N/I:N/A:N)",
            "remediation": "Configure the web server to suppress or generalize version information in HTTP headers and error pages. Ensure server software is always up-to-date.",
            "evidence": f"Server header reveals: '{footprint.get('server_type')} {footprint.get('server_version')}'",
            "reference": "https://owasp.org/www-project-top-ten/2021/A05_2021-Security_Misconfiguration"
        })

    # 14. DNS Record Vulnerabilities
    dns_records = result.get("dns_records", {})
    txt_records = dns_records.get("TXT", [])
    spf_found = any("v=spf1" in record.lower() for record in txt_records)
    if not spf_found:
        vulnerabilities.append({
            "type": "Email Spoofing",
            "description": "Missing SPF record. The domain is at higher risk of email spoofing.",
            "risk_rating": get_risk_rating("P3"),
            "cwe_id": "CWE-284", # Improper Access Control
            "cvss_score": "5.3 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N)",
            "remediation": "Implement an SPF (Sender Policy Framework) TXT record to specify which mail servers are authorized to send email on behalf of your domain, preventing spoofing.",
            "evidence": "No SPF TXT record found for the domain.",
            "reference": "https://dmarc.org/overview/"
        })
    
    sensitive_keywords_in_txt = ["password", "key", "secret", "token", "api", "auth"]
    for record in txt_records:
        for keyword in sensitive_keywords_in_txt:
            if keyword in record.lower():
                vulnerabilities.append({
                    "type": "Information Leak",
                    "description": f"A TXT record contains a potentially sensitive keyword: <span style='color: #FF5555;'>'{keyword}'</span>. Manual review is required.",
                    "risk_rating": get_risk_rating("P2"),
                    "cwe_id": "CWE-200", # Exposure of Sensitive Information to an Unauthorized Actor
                    "cvss_score": "6.5 (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N)",
                    "remediation": "Review the TXT record containing the sensitive keyword. Remove any sensitive information or ensure it is not publicly accessible if not intended.",
                    "evidence": f"TXT record: '{record}' contains keyword '{keyword}'.",
                    "reference": "https://owasp.org/www-project-top-ten/2021/A01_2021-Broken_Access_Control"
                })
                break # Avoid duplicate entries for the same record

    # Sort by risk_rating (Critical, High, Medium, Low, Informational)
    risk_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3, "Informational": 4}
    vulnerabilities.sort(key=lambda x: risk_order.get(x['risk_rating'], 99))
    
    for i, vuln in enumerate(vulnerabilities, 1):
        vuln["number"] = i
        
    return vulnerabilities


# --- Deep Recon Functions (JS Recon, Parameter Find) ---

def check_js_url_status(url):
    """Checks the status of a single JS URL."""
    try:
        r = requests.get(url, timeout=10, allow_redirects=True, verify=False)
        if 200 <= r.status_code < 400:
            return url
        return None
    except requests.exceptions.RequestException:
        return None

def get_wayback_js_and_params(domain):
    """
    Retrieves Wayback URLs, filters for JS files, extracts parameters, and checks JS reachability.
    """
    wayback_api = f"http://web.archive.org/cdx/search/cdx?url=*.{domain}/*&output=json&limit=50000&fl=original&collapse=urlkey" 
    
    potential_js_urls = set()
    extracted_params_full_path = set() 
    
    try:
        response = requests.get(wayback_api, timeout=40) 
        if response.status_code == 200:
            data = response.json() 
            param_pattern = re.compile(r'[?&]([^=]+)=') 
            
            for url_entry in data[1:]:
                url = url_entry[0]

                # 1. JS URL Detection
                if url.lower().endswith('.js') or 'js?' in url.lower():
                    potential_js_urls.add(url)
                
                # 2. Parameter Extraction (Path?key= format)
                url_parts = url.split('?')
                if len(url_parts) > 1:
                    path = url_parts[0]
                    query = url_parts[1]
                    matches = param_pattern.findall(query)
                    
                    for param_key in matches:
                        if len(param_key) > 1 and len(param_key) < 50 and param_key.lower() not in ['utm_source', 'utm_medium', 'utm_campaign']:
                            # Get path part, stripping scheme and domain
                            base_path_match = re.search(r'//[^/]+(/.*)', path)
                            base_path = base_path_match.group(1) if base_path_match else '/'
                            
                            # Clean the path
                            clean_path = base_path.split('?')[0]
                            
                            extracted_params_full_path.add(f'{clean_path}?{param_key}=')

    except Exception as e:
        print(f"Wayback error: {e}")
        pass
        
    # --- Step 3: Filter Working JS URLs Concurrently ---
    working_js_urls = []
    
    if potential_js_urls:
        with concurrent.futures.ThreadPoolExecutor(max_workers=30) as executor: 
            future_to_url = {executor.submit(check_js_url_status, url): url for url in potential_js_urls}
            
            for future in concurrent.futures.as_completed(future_to_url):
                try:
                    working_url = future.result()
                    if working_url:
                        working_js_urls.append(working_url)
                except Exception:
                    pass

    return {
        "js_urls": sorted(list(working_js_urls)),
        "parameters": sorted(list(extracted_params_full_path))
    }

def get_github_dorks(domain):
    """
    Generates GitHub dorking commands (GitHub Recon).
    """
    keywords = [
        f'"{domain}" password', f'"{domain}" api_key', f'"{domain}" client_secret', 
        f'"{domain}" access_token', f'"{domain}" private key', f'"{domain}" .env',
        f'"{domain}" db_password', f'"{domain}" ldap'
    ]
    
    dorks = []
    
    for keyword in keywords:
        dork = f'"{domain}" {keyword.split(" ", 1)[1]}'
        github_link = f"https://github.com/search?q={requests.utils.quote(dork)}&type=Code"
        dorks.append({
            "command": f'site:github.com {dork}',
            "link": github_link
        })
        
    dorks.append({
        "command": f'site:github.com "{domain}"',
        "link": f"https://github.com/search?q={requests.utils.quote(f'\'\'\'"{domain}"\'\'\'')} and type=Code"
    })
    
    return dorks
    
def get_session_management_details(domain):
    """Analyzes session management details from Set-Cookie headers."""
    session_info = {"cookies": []}
    user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'
    for scheme in ["https", "http"]:
        try:
            r = requests.get(f"{scheme}://{domain}", timeout=10, headers={'User-Agent': user_agent}, allow_redirects=True, verify=False)
            
            # Use the underlying urllib3 response to get raw headers
            if r.raw and hasattr(r.raw, '_original_response') and hasattr(r.raw._original_response, 'headers'):
                set_cookie_headers = r.raw._original_response.headers.get_all('Set-Cookie')
                
                if set_cookie_headers:
                    for header in set_cookie_headers:
                        cookie = SimpleCookie()
                        cookie.load(header)
                        for name, morsel in cookie.items():
                            cookie_details = {
                                "name": name,
                                "value": morsel.value,
                                "expires": morsel["expires"],
                                "path": morsel["path"],
                                "domain": morsel["domain"],
                                "secure": morsel["secure"],
                                "httponly": morsel["httponly"],
                                "samesite": morsel["samesite"],
                            }
                            session_info["cookies"].append(cookie_details)

            if session_info["cookies"]:
                return session_info
        except requests.exceptions.RequestException:
            continue
    return session_info

def check_error_pages(domain):
    """Checks for detailed error messages and debug info on a non-existent page."""
    error_info = {"found_errors": []}
    user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'
    path = "/a-very-unlikely-to-exist-path-for-testing-gemini"
    for scheme in ["https", "http"]:
        try:
            r = requests.get(f"{scheme}://{domain}{path}", timeout=10, headers={'User-Agent': user_agent}, allow_redirects=False, verify=False)
            
            if 400 <= r.status_code < 600:
                content = r.text.lower()
                
                error_keywords = [
                    "stack trace", "traceback", "fatal error", "uncaught exception",
                    "syntax error", "sql error", "database error", "debug mode",
                    "development mode", "server error", "application error"
                ]
                
                for keyword in error_keywords:
                    if keyword in content:
                        error_info["found_errors"].append(f"Found '{keyword}' on error page ({r.status_code}) at {r.url}")

                if error_info["found_errors"]:
                    return error_info

        except requests.exceptions.RequestException:
            continue
    return error_info

# --- MAIN GATHER INFO FUNCTION ---
def generate_executive_summary(vulnerabilities, domain):
    summary = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0, "Informational": 0}
    for vuln in vulnerabilities:
        summary[vuln["risk_rating"]] += 1

    total_vulnerabilities = sum(summary.values())

    summary_text = f"This report summarizes the security posture of {domain}. A total of {total_vulnerabilities} potential vulnerabilities were identified.\n\n"
    summary_text += "Distribution by Risk Rating:\n"
    for rating in ["Critical", "High", "Medium", "Low", "Informational"]:
        if summary[rating] > 0:
            summary_text += f"- {rating}: {summary[rating]} findings\n"
    
    summary_text += "\nRecommendations: Prioritize addressing Critical and High-risk findings immediately. Regular security assessments and adherence to secure development practices are recommended to maintain a strong security posture."
    return summary_text

def gather_info(domain):
    """Executes all reconnaissance tasks and caches deep recon results."""

    if domain in app.config['SCAN_CACHE']:
        return app.config['SCAN_CACHE'][domain]

    headers_result = get_headers(domain)
    ip_address = get_ip(domain)

    # Generate common subdomains with the base domain
    common_subdomains_full = [f"{sub}.{domain}" for sub in COMMON_SUBDOMAINS]

    # Submit all futures in one block, resolving dependencies as needed
    with concurrent.futures.ThreadPoolExecutor(max_workers=30) as executor:
        # Submit all independent tasks
        future_crtsh_subdomains = executor.submit(get_subdomains_from_crtsh, domain)
        future_login_pages = executor.submit(check_login_pages_concurrent, domain)
        future_sensitive_files = executor.submit(discover_sensitive_files_concurrent, domain)
        future_dorking = executor.submit(generate_google_dork_commands, domain)
        future_wayback_deep = executor.submit(get_wayback_js_and_params, domain)
        future_github_dorks = executor.submit(get_github_dorks, domain)
        future_session = executor.submit(get_session_management_details, domain)
        future_errors = executor.submit(check_error_pages, domain)
        future_open_dirs = executor.submit(discover_open_directories_concurrent, domain)
        future_dns_history = executor.submit(get_dns_history, domain)
        future_social_profiles = executor.submit(get_social_profiles, domain)
        future_breach_info = executor.submit(get_breach_info, domain)
        future_whois = executor.submit(get_whois, domain)
        future_dns = executor.submit(get_dns, domain)
        future_dmarc = executor.submit(get_dmarc, domain)
        future_geolocation = executor.submit(get_ip_geolocation, ip_address)
        future_shodan_commands = executor.submit(generate_shodan_search_commands, domain, ip_address)
        future_nmap_commands = executor.submit(generate_nmap_commands, domain, ip_address)
        future_nuclei_commands = executor.submit(generate_nuclei_commands, domain)
        future_nikto_commands = executor.submit(generate_nikto_commands, domain, ip_address)
        future_sqlmap_commands = executor.submit(generate_sqlmap_commands, domain)
        future_xsstrike_commands = executor.submit(generate_xsstrike_commands, domain)
        future_dalfox_commands = executor.submit(generate_dalfox_commands, domain)
        future_content_discovery_commands = executor.submit(generate_content_discovery_commands, domain)
        future_bug_bounty_commands = executor.submit(generate_bug_bounty_commands, domain)

        # Resolve geolocation before submitting future_asn_ip_ranges
        geolocation = future_geolocation.result()
        future_asn_ip_ranges = executor.submit(get_asn_ip_ranges, geolocation.get("asn", "N/A"))

        # Resolve crtsh_subdomains before creating all_potential_subdomains
        crtsh_subdomains = future_crtsh_subdomains.result()
        all_potential_subdomains = set(common_subdomains_full)
        all_potential_subdomains.update(crtsh_subdomains)
        future_live_subdomains = executor.submit(advanced_subdomain_enumeration, list(all_potential_subdomains))

    # Retrieve all results after all futures are submitted and dependencies resolved
    live_subdomains = future_live_subdomains.result()
    login_pages = future_login_pages.result()
    sensitive_files_found = future_sensitive_files.result()
    google_dorking_results = future_dorking.result()
    whois_info = future_whois.result()
    dns_records = future_dns.result()
    dmarc_record = future_dmarc.result()
    # geolocation is already resolved
    wayback_deep_results = future_wayback_deep.result()
    github_dorks = future_github_dorks.result()
    session_details = future_session.result()
    error_details = future_errors.result()
    open_directories = future_open_dirs.result()
    dns_history_results = future_dns_history.result()
    social_profiles_results = future_social_profiles.result()
    breach_info_results = future_breach_info.result()
    asn_ip_ranges_results = future_asn_ip_ranges.result()
    shodan_commands_results = future_shodan_commands.result()
    nmap_commands_results = future_nmap_commands.result()
    nuclei_commands_results = future_nuclei_commands.result()
    nikto_commands_results = future_nikto_commands.result()
    sqlmap_commands_results = future_sqlmap_commands.result()
    xsstrike_commands_results = future_xsstrike_commands.result()
    dalfox_commands_results = future_dalfox_commands.result()
    content_discovery_commands_results = future_content_discovery_commands.result()
    bug_bounty_commands_results = future_bug_bounty_commands.result()

    # API Endpoint Discovery from Swagger/OpenAPI files
    api_endpoints = []
    swagger_url = None
    if "/swagger.json" in sensitive_files_found:
        swagger_url = sensitive_files_found["/swagger.json"]
    elif "/openapi.json" in sensitive_files_found:
        swagger_url = sensitive_files_found["/openapi.json"]

    if swagger_url:
        try:
            r = requests.get(swagger_url, timeout=10, verify=False)
            if r.status_code == 200:
                swagger_data = r.json()
                if "paths" in swagger_data:
                    for path, methods in swagger_data["paths"].items():
                        for method in methods.keys():
                            api_endpoints.append(f"[{method.upper()}] {path}")
        except Exception:
            pass

    footprint = analyze_footprint(headers_result)

    security_issues = {}
    if "headers" in headers_result:
        security_issues = check_header_security(headers_result["headers"])

    result = {
        "timestamp": datetime.now().isoformat(),
        "domain": domain,
        "ip": ip_address,
        "ip_geolocation": geolocation,
        "whois": whois_info,
        "dns_records": dns_records,
        "dmarc_record": dmarc_record,
        "http_info": {
            "final_url": headers_result.get("final_url", "N/A"),
            "status_code": headers_result.get("status_code", "N/A"),
            "headers": headers_result.get("headers", headers_result.get("error", "N/A")),
        },
        "technology_footprint": footprint,
        "file_checks": sensitive_files_found,
        "login_page_discovery": login_pages,
        "live_subdomains": live_subdomains,
        "open_directories": open_directories,

        "js_urls": wayback_deep_results["js_urls"],
        "found_parameters": wayback_deep_results["parameters"],
        "github_dorks": github_dorks,

        "security_headers_status": security_issues,
        "google_dorking": google_dorking_results,
        "api_endpoints": api_endpoints,
        "session_management": session_details,
        "error_analysis": error_details,
        "dns_history": dns_history_results,
        "social_profiles": social_profiles_results,
        "breach_info": breach_info_results,
        "asn_ip_ranges": asn_ip_ranges_results,
        "shodan_commands": shodan_commands_results,
        "nmap_commands": nmap_commands_results,
        "nuclei_commands": nuclei_commands_results,
        "nikto_commands": nikto_commands_results,
        "sqlmap_commands": sqlmap_commands_results,
        "xsstrike_commands": xsstrike_commands_results,
        "dalfox_commands": dalfox_commands_results,
        "content_discovery_commands": content_discovery_commands_results, # New
        "bug_bounty_commands": bug_bounty_commands_results,
    }
    
    result['vulnerabilities'] = analyze_vulnerabilities(result)
    result['executive_summary'] = generate_executive_summary(result['vulnerabilities'], domain)

    app.config['SCAN_CACHE'][domain] = result

    return result
# ----- HTML TEMPLATE (FIXED: Converted from f-string to regular string using Jinja variables) ----- 
RAW_HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ultimate Deep Reconnaissance Tool &#x1F680;</title>
    <script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.9.3/dist/confetti.browser.min.js"></script>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css">
    <style>
      canvas { z-index: 999; }
      body { background: #1a1a1a; font-family: sans-serif; color: #f0f0f0; padding-bottom: 80px; }
        .result-card { 
            background: #23272f; 
            padding: 25px; 
            border-radius: 12px; 
            box-shadow: 0 5px 15px rgba(0,0,0,0.2); 
            margin-bottom: 25px; 
            border-left: 5px solid {{MAIN_COLOR}}; 
            text-align: left; 
        }
        .result-card h4 { color: {{MAIN_COLOR}}; margin-bottom: 15px; border-bottom: 1px solid #333; padding-bottom: 10px; text-align: left; }
        
        /* Pre-formatted text and code blocks */
        pre { 
            background: #121212; 
            color: #ccc; 
            font-size: 0.9em; 
            padding: 15px; 
            border-radius: 8px; 
            margin-top: 10px;
            white-space: pre-wrap; 
            text-align: left; 
            border: 1px solid #333;
        }
        
        /* List items within the card */
        .result-card ul {
            list-style: none; 
            padding-left: 0; 
            text-align: left; 
        }
        .result-card ul li {
            padding: 5px 0;
            border-bottom: 1px dashed #333;
        }
        .result-card ul li:last-child { border-bottom: none; }
        
        .security-list {
            list-style: none;
            padding-left: 0;
        }
        .security-list li {
            display: flex; 
            justify-content: space-between;
            padding: 5px 0;
            border-bottom: 1px dashed #333;
        }
        .security-list li:last-child { border-bottom: none; }
        .security-list .status {
            font-weight: bold;
            flex-shrink: 0; 
        }
        .status-applied { color: #50fa7b; } 
        .status-missing { color: {{DANGER_COLOR}}; } 
        .status-exposed { color: {{WARNING_COLOR}}; } 

        /* Custom Styles for Buttons */
        .deep-scan-btn {
            background-color: {{MAIN_COLOR}};
            color: #fff;
            font-weight: bold;
            border: none;
            border-radius: 0 7px 7px 0; 
            font-size: 1.15em;
        }
        .deep-scan-btn:hover {
            background-color: #e5295c;
            color: #fff;
        }
        .download-btn {
            background-color: {{ACCENT_COLOR}};
            color: #1a1a1a;
            font-weight: bold;
            border: none;
            border-radius: 7px;
            padding: 8px 15px;
            transition: background-color 0.2s;
            text-decoration: none; /* Important for <a> tag */
        }
        .download-btn:hover {
             background-color: #008c99;
             color: #fff;
        }
        .download-tip {
            color: #ccc;
            font-size: 0.9em;
            margin-left: 15px;
            align-self: center; /* Align with the button vertically */
        }
        /* Custom Input Styling */
        .search-input {
            border-radius: 7px 0 0 7px; 
            border: 2px solid {{MAIN_COLOR}};
            background-color: #121212;
            color: #f0f0f0;
        }
        .search-input::placeholder { color: #888; }
        
        .result-title-h2 { text-align: left; color: #fff; } 
        
        /* Style for Dorking section */
        .dork-category { font-weight: 700; color: {{WARNING_COLOR}}; font-size: 1.2em; display: block; margin-top: 10px; margin-bottom: 5px; }
        .dork-command { 
            display: flex; 
            align-items: center; 
            background: #121212; 
            border: 1px solid #333; 
            border-radius: 5px;
            margin-bottom: 8px;
            padding: 6px 10px;
            overflow: hidden; 
        }
        .dork-text { 
            font-family: monospace; 
            flex-grow: 1; 
            color: #50fa7b; 
            cursor: pointer; 
            padding-right: 10px;
            user-select: all; 
            white-space: nowrap; 
            overflow: hidden;
            text-overflow: ellipsis; 
        }
        .dork-copy-btn {
            background: none;
            border: none;
            color: {{INFO_COLOR}};
            font-size: 0.9em;
            cursor: pointer;
            flex-shrink: 0;
            padding: 0 5px;
            transition: color 0.2s;
        }
        .dork-copy-btn:hover {
            color: #fff;
        }
        .dork-search-link {
            text-decoration: none;
            color: {{ACCENT_COLOR}};
            margin-left: 10px;
            flex-shrink: 0;
            transition: color 0.2s;
        }
        .dork-search-link:hover {
            color: #fff;
        }

        .congrats-overlay {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0, 0, 0, 0.8);
            color: #fff;
            display: flex;
            justify-content: center;
            align-items: center;
            flex-direction: column;
            z-index: 1000;
            opacity: 0;
            transition: opacity 0.5s ease-in-out;
            pointer-events: none;
        }

        .congrats-overlay.show {
            opacity: 1;
            pointer-events: auto;
        }

        .congrats-message {
            font-size: 3em;
            font-weight: bold;
            text-shadow: 0 0 10px #FF3366, 0 0 20px #FF3366, 0 0 30px #FF3366;
            animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
            0% {
                transform: scale(1);
            }
            50% {
                transform: scale(1.1);
            }
            100% {
                transform: scale(1);
            }
        }

        @keyframes blink-error {
            0% { opacity: 1; }
            50% { opacity: 0.2; }
            100% { opacity: 1; }
        }

        .blinking-error {
            animation: blink-error 1s infinite;
        }

        /* Fixed Footer Styling */
        footer {
            position: fixed;
            left: 50%;
            bottom: 0;
            transform: translateX(-50%);
            width: fit-content; 
            max-width: 95vw; 
            min-width: 400px; 
            padding: 10px 15px; 
            display: flex;
            align-items: center;
            justify-content: center;
            white-space: nowrap; 
            background: linear-gradient(90deg, #23272F 70%, #FF3366 110%);
            color: #fff;
            font-size: 1em; 
            font-family: 'Fira Mono','JetBrains Mono','Source Code Pro',monospace;
            font-weight: 600;
            letter-spacing: 0.17px;
            box-shadow: 0px -2px 13px #1a193630;
            border-radius: 13px 13px 0 0;
            z-index: 99;
        }
    </style>
</head>
<body>
<div class="container py-5">
    <div class="text-center mb-4">
        <span style="font-size:2.2em; font-weight:900; color:#fff;
                     background: linear-gradient(90deg,#1a1a1a 55%,#ff3366 105%);
                     padding: 0.17em 1.21em 0.13em 1.21em;
                     border-radius: 25px; box-shadow:0 3px 24px #1a1a1a;">
            Bug Bounty Web Reconnaissance Platform &#x1F6F0;
        </span>
    </div>

    <div class="py-3 mb-4" style="
        background: linear-gradient(90deg, #1a1a1a 70%, #FF3366 110%);
        color: #fff;
        font-weight: bold;
        font-size: 1.09em;
        box-shadow: 0 2px 12px rgba(0,0,0,0.21);
        border-radius: 10px;
        text-align:center;
        letter-spacing: 0.7px;">
        &#x1F9E9; <span style="font-size:1.09em;">Scan Output :</span>
        <span style="font-weight:900;">Subdomains, Open Ports, Technologies, HTTP Headers, WAF/CDN, Login/Admin URLs, Sensitive Files, Open Directories, Content Discovery, Historical Data (Wayback), WHOIS, DNS Records & History, Security Headers, Google/GitHub/Shodan Dorks, Nmap/Nuclei/Nikto/SQLMap/XSS Scans, API Endpoints, Session Info, Breach Status, ASN/IP Info, Contact Details</span>
    </div>   

    <form method="GET" action="/">
      <div class="input-group input-group-lg mb-5">
        <input type="text" class="form-control search-input" name="domain"
            placeholder="Search Domain (example.com)"
            value="{{ domain if domain else '' }}"
            style="border-color: {{MAIN_COLOR}};"
            required>
        <button type="submit" id="scanButton" class="btn deep-scan-btn">
            Deep Scan
        </button>
      </div>
    </form>

    <div id="error-message" style="display: none; color: {{DANGER_COLOR}}; font-weight: bold; text-align: center; margin-top: -20px; margin-bottom: 20px;"></div>

    <div id="loading" style="display:none; margin:32px 0 8px 0; text-align:center;">
        <div class="spinner-border text-danger" 
             style="width:2.5em;height:2.5em;vertical-align:middle; border-color: {{MAIN_COLOR}}; border-right-color: transparent;" 
             role="status">
          <span class="sr-only">Loading...</span> 
        </div>

        <div style="color:{{MAIN_COLOR}}; font-size:1.17em; margin-top:15px; font-weight:600; letter-spacing:0.5px;">
          <span style="animation: blink 1.2s infinite;">Please wait few seconds...</span><br>
          <span style="animation: blink 1.2s infinite; font-size: 0.8em;">If your recon target is a large organization, it may take around 30 to 60 seconds.</span><br>
        </div>

        <style>
        @keyframes blink {
          0% { opacity: 1; }
          50% { opacity: 0; }
          100% { opacity: 1; }
        }
        </style>
    </div>

    <div id="congrats-overlay" class="congrats-overlay">
        <div class="congrats-message">Scan Complete!</div>
    </div>

    {% if info %}
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="result-title-h2 my-0">Results for: <span style="color:{{ACCENT_COLOR}};">{{info["domain"]}}</span></h2>
        
        <div class="d-flex align-items-center">
            <span class="download-tip">💾 Ctrl+S to Save Page</span>
        </div>
    </div>

    <!-- Executive Summary Section -->
    <div class="row mt-4">
        <div class="col-md-12">
            <div class="result-card">
                <h4>📊 Executive Summary</h4>
                {% if info.executive_summary %}
                    <pre>{{ info.executive_summary }}</pre>
                {% else %}
                    <p>No executive summary available.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <div class="row">
        <div class="col-md-6">
            <div class="result-card">
                <h4>&#x1F310; Infrastructure & Ports</h4>
                <ul>
                  <li><b>IP Address:</b> {{info["ip"]}}</li>
                  <li><b>ASN / Org:</b> {{info["ip_geolocation"].get("asn", "N/A")}} / {{info["ip_geolocation"].get("organization", "N/A")}}</li>
                  <li><b>Server Type / Version:</b> {{info["technology_footprint"]["server_type"]}} / {{info["technology_footprint"]["server_version"]}}</li>
                  <li><b>WAF/CDN:</b> {{info["technology_footprint"]["cdn_waf"]}}</li>
                  <li><b>DMARC:</b> {{info["dmarc_record"] | join(', ')}}</li>
                  <li><b>ASN IP Ranges:</b>
                    {% if info["asn_ip_ranges"] %}
                      <pre>{{ info["asn_ip_ranges"] | join('\\n') }}</pre>
                    {% else %}
                      N/A
                    {% endif %}
                  </li>
                  <li><b>HTTP Status:</b> {{info["http_info"]["status_code"]}} -> <a href="{{info["http_info"]["final_url"]}}" target="_blank" style="color: {{ACCENT_COLOR}};">{{info["http_info"]["final_url"] | truncate(50)}}</a></li>
                </ul>

            </div>
        </div>
        
        <div class="col-md-6">
            <div class="result-card">
                <h4>&#x1F527; Technology & Security Headers</h4>
                <b style="display: block;">Detected Technologies:</b>
                <pre>{{info["technology_footprint"]["technologies"] | join(', ') if info["technology_footprint"]["technologies"] else 'No technologies detected'}}</pre>
                
                <b style="display: block; margin-top: 15px;">Security Headers Status:</b>
                <ul class="security-list">
                    {% for header, item in info["security_headers_status"].items() %}
                        {% set status_class = 'status-applied' if item['status'].startswith('APPLIED') else 'status-missing' %}
                        <li>
                            <span style="font-weight:600;">{{header}}:</span>
                            <span class="status {{status_class}}" id="header-{{loop.index}}">
                                {{item['status']}} 
                                {% if item['value'] %}
                                    : <span class="header-value-short">{{item['value_short']}}</span>
                                    <span class="header-value-full" id="header-full-{{loop.index}}" style="display:none;">{{item['value']}}</span>
                                    {% if item['value'] | length > 70 %}
                                        <button class="show-more-btn" onclick="toggleShowMore(this)">Show More</button>
                                    {% endif %}
                                    <button class="copy-btn" onclick="copyToClipboard(document.getElementById('header-full-{{loop.index}}').innerText, this)">📋</button>
                                {% endif %}
                            </span>
                        </li>
                    {% endfor %}
                </ul>
                
            </div>
        </div>
    </div>


    
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>&#x1F4BB; JS Recon (Working URLs)</h4>
                <div class="card-body">
                    <b style="display: block;">Working JavaScript URLs ({{ info["js_urls"] | length }} Found):</b>
                    <button class="copy-btn" onclick="copyToClipboard('js-visible-list')">📋</button>
                    
                    {% set js_list = info["js_urls"] %}
                    {% set js_count = js_list | length %}
                    {% set js_limited = js_list[:JS_DISPLAY_LIMIT] %}

                    <div id="js-list" class="js-list-container">
                        <pre id="js-visible-list">
{% for url in js_limited %}{{ url }}
{% endfor %}{% if js_count == 0 %}No working JS files found.{% endif %}</pre>
                        <pre id="js-hidden-list" style="display:none;">
{% for url in js_list[JS_DISPLAY_LIMIT:] %}{{ url }}
{% endfor %}</pre>
                    </div>

                    {% if js_count > JS_DISPLAY_LIMIT %}
                    <button class="show-more-btn" data-type="js" data-total="{{ js_count }}" data-limit="{{ JS_DISPLAY_LIMIT }}" onclick="toggleShowMore(this)">Show All {{ js_count }} URLs</button>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>&#x1F50E; Parameter Finder (Path?key=)</h4>
                <div class="card-body">
                    <b style="display: block;">Unique Parameters ({{ info["found_parameters"] | length }} Found):</b>
                    <button class="copy-btn" onclick="copyToClipboard('param-visible-list')">📋</button>
                    
                    {% set param_list = info["found_parameters"] %}
                    {% set param_count = param_list | length %}
                    {% set param_limited = param_list[:JS_DISPLAY_LIMIT] %}
                    
                    <div id="param-list" class="param-list-container">
                        <pre id="param-visible-list">
{% for param in param_limited %}{{ param }}
{% endfor %}{% if param_count == 0 %}No unique parameters found in Wayback URLs.{% endif %}</pre>
                         <pre id="param-hidden-list" style="display:none;">
{% for param in param_list[JS_DISPLAY_LIMIT:] %}{{ param }}
{% endfor %}</pre>
                    </div>
                    
                    {% if param_count > JS_DISPLAY_LIMIT %}
                    <button class="show-more-btn" data-type="param" data-total="{{ param_count }}" data-limit="{{ JS_DISPLAY_LIMIT }}" onclick="toggleShowMore(this)">Show All {{ param_count }} Parameters</button>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>&#x1F4E6; GitHub Recon Dorks</h4>
                <b style="display: block;">Suggested GitHub Search:</b>
                {% for dork in info["github_dorks"] %}
                    <div class="dork-command" style="padding: 5px 10px; margin-bottom: 5px;">
                        <span class="dork-text" onclick="copyDork(this)" style="color: {{ INFO_COLOR }}; font-size:0.85em;">
                            {{ dork["command"] }}
                        </span>
                        <a href="{{ dork["link"] }}" target="_blank" class="dork-search-link" style="margin-left:5px;">&#x1F50D;</a>
                    </div>
                {% endfor %}
                {% if not info["github_dorks"] %}<pre>No common GitHub dorks generated.</pre>{% endif %}

            </div>
        </div>
    </div>

    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>📂 Open Directories</h4>
                {% if info['open_directories'] %}
                    <pre>{{ info['open_directories'] | join('\n') }}</pre>
                {% else %}
                    <p>No open directories found.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>&#x1F5DE;&#xFE0F; Subdomains & Historical Data</h4>
                <!-- 3. Subdomain count update -->
                <b style="display: block;">Live Subdomains ({{info["live_subdomains"] | length}} Found):</b> 
                <pre>{{info["live_subdomains"] | join('\n') if info["live_subdomains"] else 'No live subdomains found.'}}</pre>
                <!-- 4. Wayback URL display update -->
                <b style="display: block; margin-top: 15px;">Recent Wayback URLs (Showing {{info["wayback_urls"] | length}} of {{info["wayback_total"]}} Total):</b> 
                <pre>{{info["wayback_urls"] | join('\n') if info["wayback_urls"] else 'No wayback URLs found.'}}</pre>
            </div>
        </div>
    </div>

    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>&#x1F6A9;&#xFE0F; Path Discovery (Login/Admin & Sensitive Files)</h4>
                <div class="row">
                    <div class="col-md-6">
                        <!-- 5. Login/Admin Pages count update -->
                        <b style="display: block;">Discovered Login/Admin Pages ({{info["login_page_discovery"] | length}} Found):</b>
                        <pre>{{info["login_page_discovery"] | join('\n') if info["login_page_discovery"] else 'No common login/admin pages found.'}}</pre>
                    </div>
                    <div class="col-md-6">
                        <!-- 5. Sensitive Files count update -->
                        <b style="display: block;">Found Sensitive Files ({{info["file_checks"].values() | length}} Found):</b>
                        <pre>{{info["file_checks"].values() | join('\n') if info["file_checks"] else 'No common sensitive files found.'}}</pre>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>&#x1F5A5;&#xFE0F; Discovered API Endpoints</h4>
                <pre>{{info["api_endpoints"] | join('\n') if info["api_endpoints"] else 'No API endpoints discovered from Swagger/OpenAPI file.'}}</pre>
            </div>
        </div>
    </div>

    <div class="row">
        <div class="col-md-6">
            <div class="result-card">
                <h4>&#x1F36A; Session Management</h4>
                {% if info['session_management']['cookies'] %}
                    <pre>{% for cookie in info['session_management']['cookies'] -%}
Name: {{ cookie.name }}
Value: {{ cookie.value }}
Domain: {{ cookie.domain }}
Path: {{ cookie.path }}
Expires: {{ cookie.expires }}
Secure: {{ cookie.secure }}
HttpOnly: {{ cookie.httponly }}
SameSite: {{ cookie.samesite }}
---
                    {%- endfor %}</pre>
                {% else %}
                    <pre>No session cookies found.</pre>
                {% endif %}
            </div>
        </div>
        <div class="col-md-6">
            <div class="result-card">
                <h4>&#x1F41B; Error & Debug Analysis</h4>
                {% if info['error_analysis']['found_errors'] %}
                    <pre>{{ info['error_analysis']['found_errors'] | join('\n') }}</pre>
                {% else %}
                    <pre>No verbose error messages or debug info found.</pre>
                {% endif %}
            </div>
        </div>
    </div>

    <div class="row">
        <div class="col-md-6">
            <div class="result-card">
                <h4>&#x1F4DC; WHOIS Info</h4>
                <pre>{{info["whois"] | tojson(indent=2)}}</pre>
            </div>
        </div>
        <div class="col-md-6">
            <div class="result-card">
                <h4>&#x1F4C7; DNS Records</h4>
                {% for record_type, records_list in info["dns_records"].items() %}
                  <b style="display: block; margin-top: 10px;">{{record_type}}:</b>
                  <pre>{{records_list | join('\n')}}</pre>
                {% endfor %}
            </div>
        </div>
    </div>

    <!-- GOOGLE DORKING COMMANDS SECTION -->
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>&#x1F50D; Deep Google Dorking Commands (Manual Search)</h4>
                <!-- 1. Translation to English -->
                <p style="color: {{INFO_COLOR}}; margin-bottom: 20px;">
                    Copy the command or click the &#x1F50D; link to search directly on Google. These dorks search your target domain for **sensitive files, leaks, and misconfigurations**. (This manual method is necessary because automated Google scraping is blocked.)
                </p>
                {% if info["google_dorking"] %}
                    {% for category, commands_list in info["google_dorking"].items() %}
                        {% set category_id = category | replace(' ', '-') | replace('&', 'and') | lower %}
                        <b class="dork-category">{{ category }}</b>
                        {% for command in commands_list %}
                            <div class="dork-command">
                                <span class="dork-text" id="dork-{{ category_id }}-{{ loop.index }}">{{ command['command'] }}</span>
                                <button class="dork-copy-btn" onclick="copyDork('dork-{{ category_id }}-{{ loop.index }}', this)">Copy</button>
                                <a href="{{ command['link'] }}" target="_blank" class="dork-search-link" title="Open in Google">
                                    &#x1F50D; Search
                                </a>
                            </div>
                        {% endfor %}
                        <hr style="border-top: 1px dashed #333;">
                    {% endfor %}
                {% else %}
                    <p style="color: {{DANGER_COLOR}}; font-weight: bold;">Failed to generate Dorking Commands.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <!-- SHODAN SEARCH COMMANDS SECTION -->
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>🔍 Shodan Search Commands (Manual Search)</h4>
                <p style="color: {{INFO_COLOR}}; margin-bottom: 20px;">
                    Copy the command or click the 🔍 link to search directly on Shodan. These commands help you find <strong>exposed services, devices, and potential vulnerabilities</strong> related to your target.
                </p>
                {% if info["shodan_commands"] %}
                    {% for command in info["shodan_commands"] %}
                        <b class="dork-category">{{ command.title }}</b>
                        <div class="dork-command">
                            <span class="dork-text" id="shodan-{{ loop.index }}">{{ command['command'] }}</span>
                            <button class="dork-copy-btn" onclick="copyDork('shodan-{{ loop.index }}', this)">Copy</button>
                            <a href="{{ command['link'] }}" target="_blank" class="dork-search-link" title="Open in Shodan">
                                🔍 Search
                            </a>
                        </div>
                        <hr style="border-top: 1px dashed #333;">
                    {% endfor %}
                {% else %}
                    <p style="color: {{DANGER_COLOR}}; font-weight: bold;">Failed to generate Shodan Commands.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <!-- NMAP COMMANDS SECTION -->
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>💻 Nmap Commands (Manual Scan)</h4>
                <p style="color: {{INFO_COLOR}}; margin-bottom: 20px;">
                    Copy these Nmap commands to perform various scans on the target domain or IP address.
                </p>
                {% if info["nmap_commands"] %}
                    {% for command in info["nmap_commands"] %}
                        <b class="dork-category">{{ command.title }}</b>
                        <div class="dork-command">
                            <span class="dork-text" id="nmap-{{ loop.index }}">{{ command['command'] }}</span>
                            <button class="dork-copy-btn" onclick="copyDork('nmap-{{ loop.index }}', this)">Copy</button>
                        </div>
                        <p style="color: #ccc; font-size: 0.9em; margin-left: 15px; margin-bottom: 15px;">{{ command['description'] }}</p>
                        <hr style="border-top: 1px dashed #333;">
                    {% endfor %}
                {% else %}
                    <p style="color: {{DANGER_COLOR}}; font-weight: bold;">Failed to generate Nmap Commands.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <!-- NUCLEI COMMANDS SECTION -->
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>🎯 Nuclei Commands (Manual Scan)</h4>
                <p style="color: {{INFO_COLOR}}; margin-bottom: 20px;">
                    Copy these Nuclei commands to run template-based vulnerability scans on the target.
                </p>
                {% if info["nuclei_commands"] %}
                    {% for command in info["nuclei_commands"] %}
                        <b class="dork-category">{{ command.title }}</b>
                        <div class="dork-command">
                            <span class="dork-text" id="nuclei-{{ loop.index }}">{{ command['command'] }}</span>
                            <button class="dork-copy-btn" onclick="copyDork('nuclei-{{ loop.index }}', this)">Copy</button>
                        </div>
                        <p style="color: #ccc; font-size: 0.9em; margin-left: 15px; margin-bottom: 15px;">{{ command['description'] }}</p>
                        <hr style="border-top: 1px dashed #333;">
                    {% endfor %}
                {% else %}
                    <p style="color: {{DANGER_COLOR}}; font-weight: bold;">Failed to generate Nuclei Commands.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <!-- NIKTO COMMANDS SECTION -->
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>🚫 Nikto Commands (Manual Scan)</h4>
                <p style="color: {{INFO_COLOR}}; margin-bottom: 20px;">
                    Copy these Nikto commands to perform web server vulnerability scans.
                </p>
                {% if info["nikto_commands"] %}
                    {% for command in info["nikto_commands"] %}
                        <b class="dork-category">{{ command.title }}</b>
                        <div class="dork-command">
                            <span class="dork-text" id="nikto-{{ loop.index }}">{{ command['command'] }}</span>
                            <button class="dork-copy-btn" onclick="copyDork('nikto-{{ loop.index }}', this)">Copy</button>
                        </div>
                        <p style="color: #ccc; font-size: 0.9em; margin-left: 15px; margin-bottom: 15px;">{{ command['description'] }}</p>
                        <hr style="border-top: 1px dashed #333;">
                    {% endfor %}
                {% else %}
                    <p style="color: {{DANGER_COLOR}}; font-weight: bold;">Failed to generate Nikto Commands.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <!-- SQLMAP COMMANDS SECTION -->
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>💉 SQLMap Commands (Manual Scan)</h4>
                <p style="color: {{INFO_COLOR}}; margin-bottom: 20px;">
                    Copy these SQLMap commands to test for SQL injection vulnerabilities. Remember to replace placeholder URLs with real target URLs containing parameters.
                </p>
                {% if info["sqlmap_commands"] %}
                    {% for command in info["sqlmap_commands"] %}
                        <b class="dork-category">{{ command.title }}</b>
                        <div class="dork-command">
                            <span class="dork-text" id="sqlmap-{{ loop.index }}">{{ command['command'] }}</span>
                            <button class="dork-copy-btn" onclick="copyDork('sqlmap-{{ loop.index }}', this)">Copy</button>
                        </div>
                        <p style="color: #ccc; font-size: 0.9em; margin-left: 15px; margin-bottom: 15px;">{{ command['description'] }}</p>
                        <hr style="border-top: 1px dashed #333;">
                    {% endfor %}
                {% else %}
                    <p style="color: {{DANGER_COLOR}}; font-weight: bold;">Failed to generate SQLMap Commands.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <!-- XSSTRIKE COMMANDS SECTION -->
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>⚡ XSStrike Commands (Manual Scan)</h4>
                <p style="color: {{INFO_COLOR}}; margin-bottom: 20px;">
                    Copy these XSStrike commands to test for Cross-Site Scripting (XSS) vulnerabilities.
                </p>
                {% if info["xsstrike_commands"] %}
                    {% for command in info["xsstrike_commands"] %}
                        <b class="dork-category">{{ command.title }}</b>
                        <div class="dork-command">
                            <span class="dork-text" id="xsstrike-{{ loop.index }}">{{ command['command'] }}</span>
                            <button class="dork-copy-btn" onclick="copyDork('xsstrike-{{ loop.index }}', this)">Copy</button>
                        </div>
                        <p style="color: #ccc; font-size: 0.9em; margin-left: 15px; margin-bottom: 15px;">{{ command['description'] }}</p>
                        <hr style="border-top: 1px dashed #333;">
                    {% endfor %}
                {% else %}
                    <p style="color: {{DANGER_COLOR}}; font-weight: bold;">Failed to generate XSStrike Commands.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <!-- DALFOX COMMANDS SECTION -->
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>🦊 DalFox Commands (Manual Scan)</h4>
                <p style="color: {{INFO_COLOR}}; margin-bottom: 20px;">
                    Copy these DalFox commands to perform advanced Cross-Site Scripting (XSS) scans.
                </p>
                {% if info["dalfox_commands"] %}
                    {% for command in info["dalfox_commands"] %}
                        <b class="dork-category">{{ command.title }}</b>
                        <div class="dork-command">
                            <span class="dork-text" id="dalfox-{{ loop.index }}">{{ command['command'] }}</span>
                            <button class="dork-copy-btn" onclick="copyDork('dalfox-{{ loop.index }}', this)">Copy</button>
                        </div>
                        <p style="color: #ccc; font-size: 0.9em; margin-left: 15px; margin-bottom: 15px;">{{ command['description'] }}</p>
                        <hr style="border-top: 1px dashed #333;">
                    {% endfor %}
                {% else %}
                    <p style="color: {{DANGER_COLOR}}; font-weight: bold;">Failed to generate DalFox Commands.</p>
                {% endif %}
            </div>
        </div>
    </div>
    <!-- CONTENT DISCOVERY COMMANDS -->
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>📂 Content Discovery Commands</h4>
                <p style="color: {{INFO_COLOR}}; margin-bottom: 15px;">
                    Use these commands to brute-force directories and files. These can be time-consuming.
                </p>
                {% if info["content_discovery_commands"] %}
                    {% for command in info["content_discovery_commands"] %}
                        <b class="dork-category">{{ command.tool }} - {{ command.title }}</b>
                        <div class="dork-command">
                            <span class="dork-text" id="content-{{ loop.index }}">{{ command['command'] }}</span>
                            <button class="dork-copy-btn" onclick="copyDork('content-{{ loop.index }}', this)">Copy</button>
                        </div>
                        <p style="color: #ccc; font-size: 0.9em; margin-left: 15px; margin-bottom: 15px;">{{ command['description'] }}</p>
                        <hr style="border-top: 1px dashed #333;">
                    {% endfor %}
                {% else %}
                    <p style="color: {{DANGER_COLOR}}; font-weight: bold;">Failed to generate Content Discovery Commands.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <!-- BUG BOUNTY COMMANDS SECTION -->
    <div class="row">
        <div class="col-md-12">
            <div class="result-card">
                <h4>🐞 Bug Bounty Commands (Manual Scan)</h4>
                <p style="color: {{INFO_COLOR}}; margin-bottom: 20px;">
                    A collection of commands for various bug bounty tasks.
                </p>
                {% if info["bug_bounty_commands"] %}
                    {% for category, commands_list in info["bug_bounty_commands"].items() %}
                        <b class="dork-category">{{ category }}</b>
                        {% for command in commands_list %}
                            <div class="dork-command">
                                <span class="dork-text" id="bug-bounty-{{ category | replace(' ', '-') | lower }}-{{ loop.index }}">{{ command['command'] }}</span>
                                <button class="dork-copy-btn" onclick="copyDork('bug-bounty-{{ category | replace(' ', '-') | lower }}-{{ loop.index }}', this)">Copy</button>
                            </div>
                            <p style="color: #ccc; font-size: 0.9em; margin-left: 15px; margin-bottom: 15px;">{{ command['description'] }}</p>
                            <hr style="border-top: 1px dashed #333;">
                        {% endfor %}
                    {% endfor %}
                {% else %}
                    <p style="color: {{DANGER_COLOR}}; font-weight: bold;">Failed to generate Bug Bounty Commands.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <!-- VULNERABILITY SUMMARY SECTION -->
    <div class="row mt-4">
        <div class="col-md-12">
            <div class="result-card">
                <h4>🛡️ Vulnerability Summary</h4>
                {% if info.vulnerabilities %}
                    <table class="table table-dark table-striped" style="background-color: #2c303a;">
                        <thead>
                            <tr>
                                <th scope="col" style="width: 3%;">#</th>
                                <th scope="col" style="width: 10%;">Type</th>
                                <th scope="col" style="width: 30%;">Description</th>
                                <th scope="col" style="width: 15%;">Risk Rating / CWE</th>
                                <th scope="col" style="width: 8%;">CVSS</th>
                                <th scope="col" style="width: 18%;">Remediation</th>
                                <th scope="col" style="width: 16%;">Evidence / Reference</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for vuln in info.vulnerabilities %}
                            <tr>
                                <td>{{ vuln.number }}</td>
                                <td>{{ vuln.type }}</td>
                                <td id="vuln-desc-{{ loop.index }}">{{ vuln.description | safe }}</td>
                                <td>
                                    {% if vuln.risk_rating == 'Critical' %}
                                        <span class="badge bg-danger">Critical</span>
                                    {% elif vuln.risk_rating == 'High' %}
                                        <span class="badge bg-warning text-dark">High</span>
                                    {% elif vuln.risk_rating == 'Medium' %}
                                        <span class="badge bg-info text-dark">Medium</span>
                                    {% elif vuln.risk_rating == 'Low' %}
                                        <span class="badge bg-secondary">Low</span>
                                    {% else %}
                                        <span class="badge bg-light text-dark">Informational</span>
                                    {% endif %}
                                    {% if vuln.cwe_id %}
                                        <br><a href="https://cwe.mitre.org/data/definitions/{{ vuln.cwe_id.split('-')[1] }}.html" target="_blank" style="color: {{ ACCENT_COLOR }}; font-size: 1.1em;">{{ vuln.cwe_id | safe }}</a>
                                    {% endif %}
                                </td>
                                <td>
                                    {% set cvss_parts = vuln.cvss_score.split(' ', 1) %}{{ cvss_parts[0] }}
                                    {% if cvss_parts | length > 1 %}
                                        <button class="copy-btn" onclick="copyToClipboard('{{ cvss_parts[1] | e }}', this)" title="Copy CVSS Vector">📋</button>
                                    {% endif %}
                                </td>
                                <td><span style="color: {{ ACCENT_COLOR }};">{{ vuln.remediation | safe }}</span></td>
                                <td>
                                    {{ vuln.evidence }}
                                    {% if vuln.reference %}
                                        <br><a href="{{ vuln.reference | safe }}" target="_blank" style="color: {{ ACCENT_COLOR }}; font-size: 1.1em;">Reference Link</a>
                                    {% endif %}
                                </td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                {% else %}
                    <p>No specific vulnerabilities automatically identified.</p>
                {% endif %}
            </div>
        </div>
    </div>
    {% endif %}

</div> 

<footer>
  <span>
    Built by <span style="color:#FF3366;">Nikhil Patidar</span> for Ultimate Recon v2.3
  </span>
  <span style="margin:0 10px; color: #fff;">|</span>
  <a href="https://www.linkedin.com/in/nikhilpatidar01" target="_blank"
    style="color:#fff; text-decoration:none; font-weight:600; display:inline-flex;align-items:center;margin-right:10px;">
    <!-- LinkedIn SVG -->
    <svg width="19" height="19" style="margin-right:5px;" viewBox="0 0 24 24" fill="#0077b5" xmlns="http://www.w3.org/2000/svg">
      <path d="M4.98 3.5C4.98 5.43 6.57 7 8.5 7C10.43 7 12 5.43 12 3.5C12 1.57 10.43 0 8.5 0C6.57 0 4.98 1.57 4.98 3.5ZM.05 24V7.98H5.06V24H.05ZM15.25 24V16.36C15.25 13.32 13.42 11.71 10.85 11.71C9.23 11.71 8.25 12.61 7.77 13.42V12.09H2.78C2.85 12.76 2.89 13.52 2.89 14.32V24H7.89V16.57C7.89 16.01 8.02 15.33 9.14 15.33C10.26 15.33 10.34 16.03 10.34 16.62V24H15.35L15.25 24ZM24 24V16.36C24 13.32 22.17 11.71 19.6 11.71C17.97 11.71 16.98 12.61 16.51 13.42V12.09H11.5C11.57 12.76 11.61 13.52 11.61 14.32V24H16.61V16.57C16.61 16.01 16.74 15.33 17.86 15.33C18.98 15.33 19.06 16.03 19.06 16.62V24H24Z"/>
    </svg>
    LinkedIn
  </a>
  <a href="https://github.com/nikhilpatidar01" target="_blank"
    style="color:#fff; text-decoration:none; font-weight:600; display:inline-flex;align-items:center;">
    <!-- GitHub SVG -->
    <svg width="19" height="19" style="margin-right:5px;" viewBox="0 0 24 24" fill="#fff" xmlns="http://www.w3.org/2000/svg">
      <path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.387.6.113.82-.258.82-.577 0-.285-.008-.981-.015-1.927-3.338.724-4.042-1.611-4.042-1.611-.546-1.387-1.333-1.756-1.333-1.756-1.087-.744.084-.729.084-.729 1.205.084 1.84 1.236 1.84 1.236 1.07 1.834 2.809 1.304 3.495.997.107-.775.418-1.304.762-1.604-2.665-.305-5.467-1.332-5.467-5.931 0-1.311.469-2.381 1.236-3.222-.125-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.984-.399 3.003-.404 1.018.005 2.046.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.243 2.874.12 3.176.77.841 1.236 1.911 1.236 3.222 0 4.609-2.807 5.623-5.479 5.921.43.371.823 1.102.823 2.222 0 1.606-.014 2.898-.014 3.293 0 .321.218.694.825.576C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>
    </svg>
    GitHub
  </a>
</footer>

<script>
// --- JS for Loading & Copy Functionality ---

    function makeUrlsClickable(elementId) {
        const element = document.getElementById(elementId);
        if (!element) return;

        let html = element.innerHTML;
        // Regex to find URLs, ensuring they start with http/https and are not already part of an <a> tag
        const urlRegex = /(?<!href=")(https?:\/\/[^\s"<]+)/g; 
        html = html.replace(urlRegex, '<a href="$&" target="_blank" style="color: {{ ACCENT_COLOR }};">$&</a>');
        element.innerHTML = html;
    }

    document.addEventListener('DOMContentLoaded', function() {
        {% if info %}
            const overlay = document.getElementById('congrats-overlay');
            overlay.classList.add('show');
            const defaults = { startVelocity: 30, spread: 360, ticks: 60, zIndex: 999, origin: { y: 1 } };

            // left cone
            confetti(Object.assign({}, defaults, { particleCount: 100, origin: { x: 0 } }));
            // right cone
            confetti(Object.assign({}, defaults, { particleCount: 100, origin: { x: 1 } }));

            setTimeout(function() {
                overlay.classList.remove('show');
            }, 3000);

            {% if info and info.vulnerabilities %}
                {% for vuln in info.vulnerabilities %}
                    makeUrlsClickable('vuln-desc-{{ loop.index }}');
                {% endfor %}
            {% endif %}
        {% endif %}
    });

    function copyToClipboard(textToCopy, buttonElement) {
        const textarea = document.createElement('textarea');
        textarea.value = textToCopy;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);

        if (buttonElement) {
          buttonElement.innerText = '✅';
          setTimeout(() => { buttonElement.innerText = '📋'; }, 1500);
        }
    }

    function toggleShowMore(button) {
        const parent = button.parentElement;
        const shortValue = parent.querySelector('.header-value-short');
        const fullValue = parent.querySelector('.header-value-full');

        if (button.textContent.includes('Show More')) {
            shortValue.style.display = 'none';
            fullValue.style.display = 'inline';
            button.textContent = 'Show Less';
        } else {
            shortValue.style.display = 'inline';
            fullValue.style.display = 'none';
            button.textContent = 'Show More';
        }
    }


    // Show loading spinner
document.querySelector('form').onsubmit = function(e){
    const value = document.querySelector('input[name=domain]').value.trim();
    const errorMessageDiv = document.getElementById('error-message');
    
    // More robust regex to validate domain name
    const domainRegex = /^(?!-)(?:[a-zA-Z0-9-]{1,63}\.)+[a-zA-Z]{2,63}$/;
    const ipRegex = /^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$/;

    if (!value || (!domainRegex.test(value) && !ipRegex.test(value)) || value.includes('http')) {
        errorMessageDiv.textContent = '⚠️ Please enter a valid domain (e.g., example.com). Do not include http:// or paths.';
        errorMessageDiv.style.display = 'block';
        errorMessageDiv.classList.add('blinking-error'); // Add blinking class
        e.preventDefault();
        return false;
    }
    
    errorMessageDiv.style.display = 'none';
    errorMessageDiv.classList.remove('blinking-error'); // Remove blinking class
    document.getElementById('loading').style.display = 'block';
    document.getElementById('scanButton').disabled = true;
    return true; 
};

// Copy Dork Command to Clipboard
function copyDork(elementId, buttonElement) {
    const dorkText = document.getElementById(elementId).textContent;
    // Use modern clipboard API if available
    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(dorkText).then(() => {
            buttonElement.textContent = 'Copied!';
            setTimeout(() => {
                buttonElement.textContent = 'Copy';
            }, 1500);
        }).catch(err => {
            // Fallback for older browsers
            fallbackCopyTextToClipboard(dorkText, buttonElement);
        });
    } else {
        // Fallback for older browsers
        fallbackCopyTextToClipboard(dorkText, buttonElement);
    }
}

function fallbackCopyTextToClipboard(text, buttonElement) {
    var textArea = document.createElement("textarea");
    textArea.value = text;
    textArea.style.position = "fixed";  // Avoid scrolling to bottom
    document.body.appendChild(textArea);
    textArea.focus();
    textArea.select();

    try {
        // Use document.execCommand('copy') as navigator.clipboard.writeText() may not work due to iFrame restrictions.
        var successful = document.execCommand('copy'); 
        var msg = successful ? 'Copied!' : 'Copy Failed';
        buttonElement.textContent = msg;
        setTimeout(() => {
            buttonElement.textContent = 'Copy';
        }, 1500);
    } catch (err) {
        console.error('Fallback: Oops, unable to copy', err);
    }
    document.body.removeChild(textArea);
}
</script>

</body>
</html>
''' 
# --- FLASK ROUTES ---

# Jinja Environment setup
env = Environment(
    loader=FileSystemLoader('.'), 
    autoescape=select_autoescape(['html', 'xml'])
)
env.filters['truncate'] = lambda s, length, killwords=False, end='...': (
    s[:length] + end if len(s) > length else s
)

@app.route('/')
def index():
    """Main route to display the form and results."""
    domain = request.args.get('domain', '')
    info = None

    if domain:
        domain = re.sub(r'https?://|/.*', '', domain).strip()
        
        if domain:
            info = gather_info(domain)

    # Pass Python variables as Jinja variables in render_template_string
    return render_template_string(
        RAW_HTML_TEMPLATE,
        info=info,
        domain=domain,
        MAIN_COLOR=MAIN_COLOR,
        ACCENT_COLOR=ACCENT_COLOR,
        DANGER_COLOR=DANGER_COLOR,
        WARNING_COLOR=WARNING_COLOR,
        INFO_COLOR=INFO_COLOR,
        LINKEDIN_URL=LINKEDIN_URL,
        JS_DISPLAY_LIMIT=JS_DISPLAY_LIMIT, 
        truncate=env.filters['truncate']
    )

if __name__ == '__main__':
    # Check if required libraries are installed
    required_libraries = ['requests', 'whois', 'dnspython', 'flask', 'weasyprint']
    missing_libs = []
    
    # Simple check for the libraries used, excluding built-in ones
    try:
        import requests
    except ImportError:
        missing_libs.append("requests")
    try:
        import whois
    except ImportError:
        missing_libs.append("python-whois")
    try:
        import dns.resolver
    except ImportError:
        missing_libs.append("dnspython")
    try:
        import flask
    except ImportError:
        missing_libs.append("Flask")
    try:
        import weasyprint
    except ImportError:
        missing_libs.append("WeasyPrint (requires system libs: libffi-dev libxml2-dev libxslt1-dev)")


    if missing_libs:
        print("--- ⚠️ CRITICAL DEPENDENCY ERROR ⚠️ ---")
        print(f"The following required Python modules are missing: {', '.join(missing_libs)}")
        print("\nFix: Install them using pip:")
        print("    pip3 install requests python-whois dnspython Flask")
        print("    # For WeasyPrint (Linux), you may need system packages first:")
        print("    # sudo apt install libffi-dev libxml2-dev libxslt1-dev python3-dev")
        print("    pip3 install WeasyPrint")
        print("---------------------------------------")
        sys.exit(1)


    parser = argparse.ArgumentParser(description="Ultimate Deep Reconnaissance Tool (Flask App)")
    parser.add_argument('--host', type=str, default='0.0.0.0', help='Host IP to run the server on (default: 0.0.0.0)')
    parser.add_argument('--port', type=int, default=5000, help='Port to run the server on (default: 5000)')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    if len(sys.argv) > 1 and not ('--host' in sys.argv or '--port' in sys.argv or '--debug' in sys.argv):
        print("Running in Flask web server mode. Please access the tool via browser.")
    
    args = parser.parse_args()
    
    def open_browser():
        webbrowser.open_new(f"http://127.0.0.1:{args.port}")

    if not args.debug:
        threading.Timer(1, open_browser).start()
    
    # Run the application
    app.run(debug=args.debug, host=args.host, port=args.port)
