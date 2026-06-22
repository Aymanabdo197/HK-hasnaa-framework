class AIEngine:
    def analyze(self, r):
        score = 100; threats = []
        if r.get("ssti"): score -= 9.8; threats.append("SSTI")
        if r.get("ssti_exploit"): score -= 15; threats.append("RCE")
        if r.get("xss"): score -= 9.8; threats.append("XSS")
        if r.get("sqli"): score -= 9.8; threats.append("SQLi")
        if r.get("race"): score -= 8.1; threats.append("Race Condition")
        if not r.get("waf"): score -= 8; threats.append("No WAF")
        return {"score": max(0, min(100, score)), "threats": threats}

def print_dashboard(results, target, duration, ai_score, threats):
    log_print("=" * 50)
    log_print(f"   Target: {target} | {duration:.2f}s | Score: {ai_score:.1f}%")
    log_print(f"   Threats: {', '.join(threats) if threats else 'None'}")
    log_print("-" * 50)
    for k, v in results.items():
        if isinstance(v, list): val = f"{len(v)} items"
        elif isinstance(v, dict): val = json.dumps(v)[:40]
        elif isinstance(v, bool): val = "YES" if v else "NO"
        else: val = str(v)[:40]
        log_print(f"   {k:<20} {val}")
    log_print("=" * 50)
    if os.path.exists(DOWNLOAD_DIR) and os.listdir(DOWNLOAD_DIR):
        log_print(f"   📥 Loot: {DOWNLOAD_DIR}")

def save_pdf(target, results, duration, ai_score, threats):
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=14, style="B")
        pdf.cell(200, 10, txt="HASNAA ZERO - ALL-IN-ONE REPORT", ln=True, align="C")
        pdf.set_font("Arial", size=10)
        pdf.cell(200, 8, txt=f"Target: {target}", ln=True)
        pdf.cell(200, 8, txt=f"Duration: {duration:.2f}s", ln=True)
        pdf.cell(200, 8, txt=f"AI Score: {ai_score:.1f}%", ln=True)
        pdf.cell(200, 8, txt=f"Threats: {', '.join(threats)}", ln=True)
        pdf.ln(5)
        for k, v in results.items():
            if isinstance(v, list): val = f"{len(v)} items"
            elif isinstance(v, dict): val = json.dumps(v)[:50]
            else: val = str(v)[:50]
            pdf.cell(200, 6, txt=f"{k}: {val}", ln=True)
        pdf.output(os.path.expanduser("~/hasnaa_report.pdf"))
        log_print("PDF: ~/hasnaa_report.pdf")
    except: pass

def save_session(results, target):
    try:
        with open(SESSION_FILE, "w") as f:
            json.dump({"target": target, "results": results, "time": str(datetime.now())}, f)
    except: pass

def load_session():
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE) as f: return json.load(f)
    return None

class HasnaaZero:
    def __init__(self, u):
        if not u.startswith(("http://", "https://")): u = "https://" + u
        self.url = u.rstrip("/"); self.d = urllib.parse.urlparse(u).hostname
        self.results = {}; self.start_time = time.time()
        import urllib3; urllib3.disable_warnings()
    def run_all(self):
        log_print(f"Scanning {self.d}...")
        if not self._reachable(): return log_print("❌ Target not reachable.")
        
        ip_intel = IPIntelligence(self.d, self.url)
        self.results["ip_intel"] = ip_intel.scan()
        
        spider = Spider(self.url, self.d)
        self.results["spider_links"] = spider.crawl()
        
        tools = {
            "ports": PortScanner(self.d).scan,
            "files": SensitiveFilesScanner(self.url).scan,
            "sitemap": SiteMapper(self.url).scan,
            "legendary": LegendaryScanner(self.url).scan,
            "advanced": AdvancedScanner(self.url).scan,
            "host_header": HostHeaderScanner(self.url).scan,
            "jwt": JWTScanner(self.url).scan,
            "subdomain": SubdomainScanner(self.d).scan,
            "race": RaceConditionExploiter(self.url).scan,
            "bank": BankScanner(self.url).scan,
            "exploit": ExploitEngine(self.url).scan,
            "waf": WAFDetector(self.url).scan,
            "dns": DNSDeepScanner(self.d).scan,
            "email": EmailSecurityScanner(self.d).scan,
            "content": ContentDiscovery(self.url).scan,
            "sensitive_data": SensitiveDataExtractor(self.url).scan,
            "xss": XSSScanner(self.url).scan,
            "sqli": SQLiScanner(self.url).scan,
        }
        with ThreadPoolExecutor(max_workers=12) as ex:
            futures = {ex.submit(func): name for name, func in tools.items()}
            for future in as_completed(futures):
                name = futures[future]
                try: self.results[name] = future.result()
                except: self.results[name] = []
        
        ssti_found = SSTIScanner(self.url).scan()
        self.results["ssti"] = ssti_found
        if ssti_found: self.results["ssti_exploit"] = SSTIRCEExploiter(self.url).exploit(ssti_found)
        else: self.results["ssti_exploit"] = None
        
        ai = AIEngine().analyze(self.results)
        print_dashboard(self.results, self.d, time.time()-self.start_time, ai["score"], ai["threats"])
        save_pdf(self.d, self.results, time.time()-self.start_time, ai["score"], ai["threats"])
        save_session(self.results, self.d)
        
    def _reachable(self):
        try: return requests.get(self.url, timeout=10, verify=False).status_code < 500
        except: return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HASNAA ZERO - All-in-One")
    parser.add_argument("url", help="Target URL")
    parser.add_argument("--silent", action="store_true")
    parser.add_argument("--deep", action="store_true")
    parser.add_argument("--cookie", help="Session cookie")
    args = parser.parse_args()
    if args.silent: SILENT = True
    if args.deep: DEEP_MODE = True
    if args.cookie:
        try:
            k, v = args.cookie.split("=", 1)
            COOKIES[k] = v
        except: pass
    HasnaaZero(args.url).run_all()
