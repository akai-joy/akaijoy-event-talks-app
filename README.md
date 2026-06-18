# BigQuery Release Notes Tracker

A modern, responsive web application built with **Python Flask** and **Vanilla HTML/CSS/JavaScript** that fetches, parses, and formats the latest Google BigQuery release notes from the official Google Cloud RSS feed. It allows you to search, filter by release types (Features, Announcements, Breaking, Issues, Changes), select updates, and share them directly to **𝕏 (formerly Twitter)**.

## Project Structure
- `app.py`: Flask application that handles backend routing, RSS fetching, parsing, and caching.
- `templates/index.html`: The HTML structure of the page, containing the JavaScript filtering, selection, and share logic.
- `static/css/style.css`: Custom CSS styling for the interface, including animations, responsive grid layout, and a sleek dark theme.

## Features
- **Live RSS Fetching & Parsing:** Automatically retrieves the latest Atom XML feed and parses it into granular release note updates.
- **Client-Side Search & Filters:** Search updates in real-time or filter by specific type badges (Feature, Breaking, Issue, etc.).
- **Interactive Tweet Composer:** Select any update card to open a custom composer at the bottom. It handles character formatting and provides direct sharing/copy options.
- **Quick-Share Buttons:** Quick "Share Update" buttons directly on each card for fast tweeting.
- **Caching:** The backend caches feed responses for 5 minutes to ensure fast load times and minimize external requests.

## How to Run
1. Make sure Python 3 is installed.
2. Install the dependencies:
   ```bash
   pip install flask requests
   ```
3. Run the Flask server:
   ```bash
   python app.py
   ```
4. Access the web app in your browser at:
   ```
   http://localhost:5001/
   ```
