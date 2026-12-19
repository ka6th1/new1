# SiteSentry — Smart Website Testing & Bug Detection Platform

SiteSentry is an open-source website health checker built with **FastAPI, Python, HTML, CSS, and JavaScript**. It gives developers a quick view of common website quality issues from a clean dashboard.

## Features

- Check the main page's HTTP response status.
- Measure approximate response time.
- Extract the page title and meta description.
- Check for HTTPS and five common security response headers.
- Discover and check a configurable number of same-host internal links.
- Highlight links that return an HTTP error or cannot be reached.
- Export the scan result as a JSON report.
- Responsive dark dashboard; no frontend build step required.

## Screenshots

Run the app locally and capture a screenshot of the dashboard to add here:

```md
![SiteSentry dashboard](docs/screenshot.png)
```

## Tech stack

| Layer | Technology |
|---|---|
| Backend API | Python, FastAPI |
| HTTP checks | Requests |
| HTML parsing | BeautifulSoup |
| Frontend | HTML, CSS, vanilla JavaScript |
| API docs | OpenAPI / Swagger UI |

## Requirements

- Python 3.10 or newer
- pip
- Internet access to scan public websites

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/smart-website-testing-platform.git
cd smart-website-testing-platform
```

### 2. Create and activate a virtual environment

**Windows PowerShell**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt**
```bat
py -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Start the server

```bash
uvicorn app.main:app --reload
```

### 5. Open the app

Visit **http://127.0.0.1:8000** in your browser.

Interactive API documentation is available at **http://127.0.0.1:8000/docs**.

## API

### `GET /api/health`

Returns service health:

```json
{
  "status": "ok",
  "service": "SiteSentry"
}
```

### `POST /api/scan`

Request:

```json
{
  "url": "https://example.com",
  "max_links": 30
}
```

`max_links` must be between 1 and 100. The endpoint returns the scan URL, timestamp, summary metrics, page metadata, checks, security headers, and link results.

## Project structure

```text
smart-website-testing-platform/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── scanner.py
│   └── static/
│       ├── index.html
│       ├── styles.css
│       └── app.js
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Important limitations and safe use

- Only scan websites you own or have permission to test.
- This first version performs HTTP and HTML checks; it does not execute JavaScript, interact with forms, or render pages in a real browser.
- Link checks are sequential and use a timeout. Large sites may take longer.
- A server may block automated requests, reject `HEAD`, rate-limit scans, or return different results to bots.
- Missing security headers are signals to review, not proof of a vulnerability. This tool is not a penetration tester or a substitute for a professional security audit.
- Do not use this service to overload websites. Keep the link limit modest and respect the target site's terms and rate limits.

## Roadmap ideas

- [ ] Browser-based UI and visual regression testing with Playwright.
- [ ] Scheduled scans and scan history.
- [ ] Lighthouse performance and accessibility integration.
- [ ] CSV and PDF report export.
- [ ] Authentication and multi-project workspaces.
- [ ] Configurable crawl depth and domain allowlists.
- [ ] CI integration and GitHub Actions status checks.

## Contributing

Contributions are welcome!

1. Fork the repository.
2. Create a branch: `git checkout -b feature/your-feature`.
3. Commit your changes: `git commit -m "Add your feature"`.
4. Push the branch and open a pull request.

Please include clear reproduction steps for bug reports and tests for new behavior where practical.

## License

Released under the [MIT License](LICENSE).
