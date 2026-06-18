# BigQuery Release Notes Web App

A clean, responsive web application modeled after the official **Google Cloud Documentation** that fetches, structures, and displays the latest Google BigQuery release notes from the live Google Developers Atom XML feed. 

This application parses daily consolidated updates into individual granular items (such as features, announcements, breaking changes, and issues) and allows developers to query logs, filter by section, and compile updates to share on **𝕏 (formerly Twitter)** or copy to the clipboard.

## Live Repository
🔗 **GitHub Repository**: [akaijoy-event-talks-app](https://github.com/akai-joy/akaijoy-event-talks-app)

---

## Technical Features

*   **Google Cloud Documentation Styling**: Implements the official typography (Roboto and Roboto Mono), navigation sidebars, breadcrumbs, search widgets, and status-color launch badges (Feature, Announcement, Breaking Change, Minor Change, Known Issue).
*   **Structural HTML Parsing**: Leverages Python's standard `html.parser.HTMLParser` class inside the backend to extract text blocks, translate list tags (`<li>` -> `• `) and preserve math tags (like `<` or `>`) that standard regex strippers would delete.
*   **Thread-Safe Cache Layer**: Features a server-side lock (`threading.Lock`) that shields the caching dictionary (5-minute TTL) from thread race conditions under concurrent client requests.
*   **Responsive Desktop Layout**: Employs an asymmetrical grid dividing the main release list column from the sticky control sidebar. On smaller screens, the layout folds into a compact single-column format.
*   **Client-Side Pagination**: Implements a "Show older updates" button to chunk DOM rendering by 10 items, preventing DOM bloat and minimizing scroll latency.
*   **Integrated Share Composer**: Highlights selected updates with a Google Blue border, opening a bottom composition drawer that automatically slices text and links to fit 𝕏's 280-character limit, complete with live character counting.

---

## Directory Structure

```
bq-releases-notes/
├── app.py                # Flask server, RSS feed fetcher, XML parser, and caching logic
├── README.md             # Project documentation
├── .gitignore            # Git exclusion rules for caches, venv, logs, and DS_Store
├── static/
│   └── css/
│       └── style.css     # Google Cloud Developer CSS theme and styling assets
└── templates/
    └── index.html        # HTML layout, breadcrumbs, and JavaScript state controller
```

---

## Getting Started

### Prerequisites
Make sure Python 3.x is installed on your system.

### 1. Install Dependencies
Install Flask and the Requests package:
```bash
pip install flask requests
```

### 2. Start the Server
Run the Flask application from the project directory:
```bash
python app.py
```
*The server will start in debug mode by default on port `5001`.*

### 3. Open the App
In your web browser, navigate to:
```
http://localhost:5001/
```
