import ipaddress, re, socket
from datetime import datetime
from urllib.parse import urljoin, urlparse
import requests, whois
from bs4 import BeautifulSoup

FEE = re.compile(r"(?:registration|certificat\w+|enrol\w*|training|application|joining|processing|security)\s*(?:fees?|charges?|deposit|amount)|पंजीकरण शुल्क|प्रमाणपत्र शुल्क|பதிவு கட்டணம்|రిజిస్ట్రేషన్ ఫీజు|রেজিস্ট্রেশন ফি", re.I)
NEG_BEFORE = re.compile(r"\b(no|without|zero|never charge)\b[^.!?]{0,25}$", re.I)
NEG_AFTER = re.compile(r"^[^.!?]{0,20}(\bnil\b|waived|not required|is free|नहीं|இல்லை)", re.I)

def safe_get(url, limit=1_000_000):
    """Fetch a public web page only (blocks local/private addresses)."""
    for _ in range(4):
        p = urlparse(url)
        if p.scheme not in ("http", "https") or not p.hostname or p.port not in (None, 80, 443):
            raise ValueError("Enter a normal http or https website link.")
        for info in socket.getaddrinfo(p.hostname, None):
            if not ipaddress.ip_address(info[4][0]).is_global:
                raise ValueError("That address is not a public website.")
        r = requests.get(url, timeout=8, allow_redirects=False, stream=True,
                         headers={"User-Agent": "InternshipChecker/1.0"})
        if r.is_redirect:
            url = urljoin(url, r.headers["location"])
            continue
        r.raise_for_status()
        return url, r.raw.read(limit, decode_content=True)
    raise ValueError("Too many redirects.")

def domain_age_days(host):
    try:
        d = whois.whois(host).creation_date
        d = d[0] if isinstance(d, list) else d
        return (datetime.now() - d.replace(tzinfo=None)).days
    except Exception:
        return None

def fee_mentions(text):
    found = []
    for m in FEE.finditer(text):
        if NEG_BEFORE.search(text[max(0, m.start() - 40):m.start()]) or NEG_AFTER.search(text[m.end():m.end() + 30]):
            continue
        found.append(text[max(0, m.start() - 60):m.end() + 60])
    return found[:3]

def collect(url):
    url, body = safe_get(url)
    soup = BeautifulSoup(body, "html.parser")
    host = urlparse(url).hostname
    links = [urljoin(url, a["href"]) for a in soup.find_all("a", href=True)
             if re.search(r"apply|regist|fee|enrol", a.get_text() + a["href"], re.I)]
    hidden = [m.get("content", "") for m in soup.select('meta[name="description"]')]
    hidden += [s.string or "" for s in soup.select('script[type="application/ld+json"]')]
    texts, pages = [" ".join([soup.get_text(" ", strip=True)] + hidden)], [url]
    for link in [l for l in dict.fromkeys(links) if urlparse(l).hostname == host and l != url][:2]:
        try:
            texts.append(BeautifulSoup(safe_get(link)[1], "html.parser").get_text(" ", strip=True))
            pages.append(link)
        except Exception:
            pass
    text = " ".join(texts)
    if len(text) < 500:
        try:
            from .render import render_text
            text = render_text(url)
        except Exception as e:
            print("RENDER ERROR:", repr(e))
    return {"url": url, "host": host, "text": text, "pages": pages,
            "fees": fee_mentions(text), "age": domain_age_days(host),
            "https": url.startswith("https")}
