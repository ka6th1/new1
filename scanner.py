import time
from urllib.parse import urljoin, urlparse, urldefrag
import requests
from bs4 import BeautifulSoup

USER_AGENT = "SiteSentry/1.0 (+https://github.com/yourusername/smart-website-testing-platform)"
TIMEOUT = 12

def _normalise_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Please enter a valid http:// or https:// website URL.")
    return url

def _check_link(url: str) -> dict:
    try:
        response = requests.head(
            url, allow_redirects=True, timeout=TIMEOUT,
            headers={"User-Agent": USER_AGENT}
        )
        # Some servers reject HEAD; retry with a small GET.
        if response.status_code in {403, 405, 501}:
            response = requests.get(
                url, allow_redirects=True, timeout=TIMEOUT,
                headers={"User-Agent": USER_AGENT}, stream=True
            )
            response.close()
        return {
            "url": url,
            "status_code": response.status_code,
            "ok": response.status_code < 400,
            "final_url": response.url,
        }
    except requests.RequestException as exc:
        return {"url": url, "status_code": None, "ok": False, "error": str(exc)}

def scan_website(url: str, max_links: int = 30) -> dict:
    url = _normalise_url(url)
    started = time.perf_counter()
    response = requests.get(
        url, timeout=TIMEOUT, allow_redirects=True,
        headers={"User-Agent": USER_AGENT}
    )
    elapsed_ms = round((time.perf_counter() - started) * 1000)

    soup = BeautifulSoup(response.text, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    description_tag = soup.find("meta", attrs={"name": "description"})
    description = description_tag.get("content", "").strip() if description_tag else ""

    headers_to_check = [
        "strict-transport-security",
        "content-security-policy",
        "x-content-type-options",
        "x-frame-options",
        "referrer-policy",
    ]
    response_headers = {key.lower(): value for key, value in response.headers.items()}
    security_headers = [
        {"name": name, "present": name in response_headers,
         "value": response_headers.get(name, "")}
        for name in headers_to_check
    ]

    base_url = response.url
    base_host = urlparse(base_url).netloc.lower()
    seen = set()
    internal_links = []
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href or href.startswith(("mailto:", "tel:", "javascript:")):
            continue
        absolute = urldefrag(urljoin(base_url, href))[0]
        parsed = urlparse(absolute)
        if parsed.scheme not in {"http", "https"} or parsed.netloc.lower() != base_host:
            continue
        if absolute not in seen:
            seen.add(absolute)
            internal_links.append(absolute)
        if len(internal_links) >= max_links:
            break

    link_results = [_check_link(link) for link in internal_links]
    broken_links = [item for item in link_results if not item["ok"]]

    checks = [
        {"name": "HTTP response", "status": "pass" if response.status_code < 400 else "fail",
         "detail": f"Main page returned HTTP {response.status_code}"},
        {"name": "Page title", "status": "pass" if title else "warning",
         "detail": title if title else "No page title found"},
        {"name": "Meta description", "status": "pass" if description else "warning",
         "detail": description if description else "No meta description found"},
        {"name": "HTTPS", "status": "pass" if urlparse(base_url).scheme == "https" else "warning",
         "detail": "HTTPS is enabled" if urlparse(base_url).scheme == "https" else "Website did not resolve to HTTPS"},
        {"name": "Broken internal links", "status": "pass" if not broken_links else "fail",
         "detail": f"{len(broken_links)} broken link(s) found out of {len(link_results)} checked"},
    ]

    return {
        "scanned_url": url,
        "final_url": base_url,
        "scanned_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "summary": {
            "http_status": response.status_code,
            "response_time_ms": elapsed_ms,
            "links_checked": len(link_results),
            "broken_links": len(broken_links),
            "security_headers_present": sum(1 for h in security_headers if h["present"]),
            "security_headers_total": len(security_headers),
        },
        "page": {"title": title, "description": description},
        "checks": checks,
        "security_headers": security_headers,
        "links": link_results,
        "broken_link_details": broken_links,
        "note": "This is a basic automated scan, not a full security audit or browser-based visual test."
    }
