class PortScanner:
    def __init__(self, d): self.d = d
    def scan(self):
        op = []
        for p in [21,22,25,53,80,443,3306,8080,8443]:
            try:
                sk = socket.socket(); sk.settimeout(0.5)
                if sk.connect_ex((self.d, p)) == 0: op.append(p)
                sk.close()
            except: pass
        return op

class Spider:
    def __init__(self, url, domain, max_depth=None, max_pages=None):
        self.url = url; self.d = domain
        self.max_depth = max_depth if max_depth else 100
        self.max_pages = max_pages if max_pages else 100000
    def crawl(self):
        visited = set(); all_links = set(); all_forms = []
        queue = [(self.url, 0)]
        while queue and len(visited) < self.max_pages:
            url, depth = queue.pop(0)
            if depth > self.max_depth or url in visited: continue
            visited.add(url)
            r = safe_request("GET", url)
            if not r: continue
            for link in re.findall(r'href=["\'](.*?)["\']', r.text):
                if link.startswith("/"): link = urllib.parse.urljoin(self.url, link)
                elif not link.startswith("http"): continue
                if self.d in link and link not in visited: all_links.add(link); queue.append((link, depth+1))
            for form in re.findall(r"<form.*?>(.*?)</form>", r.text, re.DOTALL):
                action = re.search(r'action=["\'](.*?)["\']', form)
                inputs = re.findall(r'<input.*?name=["\'](.*?)["\']', form)
                if inputs: all_forms.append({"action": action.group(1) if action else "", "fields": inputs})
        return list(all_links), all_forms

class SensitiveFilesScanner:
    def __init__(self, url): self.url = url
    def scan(self):
        found = []
        for f in [".env","wp-config.php","config.php",".git/config","phpinfo.php"]:
            r = safe_request("GET", f"{self.url}/{f}", allow_redirects=False)
            if r and r.status_code == 200 and len(r.text) > 0: found.append(f)
        return found

class SiteMapper:
    def __init__(self, url): self.url = url
    def scan(self):
        urls = []
        r = safe_request("GET", f"{self.url}/robots.txt")
        if r:
            urls = re.findall(r"Disallow:\s*(/\S*)", r.text)[:10]
            urls.extend(re.findall(r"Sitemap:\s*(http\S+)", r.text))
        if DEEP_MODE:
            r2 = safe_request("GET", f"{self.url}/sitemap.xml")
            if r2: urls.extend(re.findall(r"<loc>(.*?)</loc>", r2.text)[:50])
        return list(set(urls))

class LegendaryScanner:
    def __init__(self, url): self.url = url
    def scan(self):
        issues = []
        r = safe_request("GET", f"{self.url}/?q=1&q=2")
        if r and "1" in r.text and "2" in r.text: issues.append("HPP")
        return issues

class AdvancedScanner:
    def __init__(self, url): self.url = url
    def scan(self):
        issues = []
        r = safe_request("GET", self.url)
        if r:
            if "X-Frame-Options" not in r.headers: issues.append("Clickjacking")
            if "Strict-Transport-Security" not in r.headers: issues.append("Missing HSTS")
        r2 = safe_request("GET", f"{self.url}/%0d%0aSet-Cookie:crlf=1", allow_redirects=False)
        if r2 and "crlf=1" in r2.text: issues.append("CRLF Injection")
        for redir in ["https://evil.com", "//evil.com"]:
            r3 = safe_request("GET", f"{self.url}/?redirect={urllib.parse.quote(redir)}", allow_redirects=False)
            if r3 and r3.status_code in (301,302) and "evil.com" in r3.headers.get("Location",""): issues.append("Open Redirect"); break
        return issues

class HostHeaderScanner:
    def __init__(self, url): self.url = url
    def scan(self):
        vulns = []
        for h in ["X-Forwarded-Host", "Host", "X-Host"]:
            r = safe_request("GET", self.url, headers={h: "evil.com"})
            if r and "evil.com" in r.text: vulns.append(h)
        return vulns

class JWTScanner:
    def __init__(self, url): self.url = url
    def scan(self):
        tokens = []
        r = safe_request("GET", self.url)
        if r:
            for t in re.findall(r"eyJ[A-Za-z0-9\-_=]+\.[A-Za-z0-9\-_=]+\.?[A-Za-z0-9\-_.+/=]*", r.text):
                try:
                    h, p, _ = t.split(".")
                    h = json.loads(base64.urlsafe_b64decode(h + "==").decode())
                    p = json.loads(base64.urlsafe_b64decode(p + "==").decode())
                    tokens.append({"header": h, "payload": p})
                    if h.get("alg") == "none": tokens.append("ALG:NONE VULNERABLE")
                except: pass
        return tokens

class SubdomainScanner:
    SIGNS = {"AWS S3":"NoSuchBucket","Heroku":"no such app","GitHub Pages":"There isn't a GitHub Pages site here."}
    def __init__(self, d): self.d = d
    def scan(self):
        found = []
        for sub in ["www","mail","admin","api","dev","staging"]:
            h = f"{sub}.{self.d}"
            try:
                ip = socket.gethostbyname(h)
                r = safe_request("GET", f"http://{h}")
                if r:
                    for sv, sg in self.SIGNS.items():
                        if sg.lower() in r.text.lower(): found.append({"sub":h,"service":sv}); break
            except: pass
        try:
            crt = requests.get(f"https://crt.sh/?q=%25.{self.d}&output=json", timeout=10)
            if crt.status_code == 200:
                names = set(e.get("name_value","") for e in crt.json())
                for name in list(names)[:30]:
                    try:
                        ip = socket.gethostbyname(name)
                        r = safe_request("GET", f"http://{name}")
                        if r:
                            for sv, sg in self.SIGNS.items():
                                if sg.lower() in r.text.lower(): found.append({"sub":name,"service":sv}); break
                    except: pass
        except: pass
        return found

print("✅ تم تثبيت القسم 3 من 5")
