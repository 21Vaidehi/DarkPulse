# DarkPulse — Local Defensive Threat Monitoring Prototype

## Start on Windows
1. Extract this complete folder.
2. Optional: double-click `INSTALL_DESKTOP_SHORTCUT.bat` to add a DarkPulse desktop shortcut with the bundled shield icon.
3. Double-click `START_DARKPULSE.bat`. First launch creates `.venv` and installs dependencies (internet is needed if packages are not cached).
3. The launcher waits for the local health endpoint and checks the exact build identifier before opening `http://127.0.0.1:5000`.
4. Create a local analyst account on the welcome screen.
5. To test Investigation and Analytics API routes, double-click `VERIFY_DARKPULSE.bat`.

## Main sections
Dashboard, Live Monitoring, Threat Intelligence, Threat Analysis, Alerts, Investigation, Analytics, Reports, System Status and Settings.

## Data integrity
Metrics are derived from local telemetry and SQLite records. Empty data is shown as empty; no random attack counts or attacker locations are invented. Use the controlled demo event only when you label it as a demonstration.

## Browser extension
Load the unpacked `browser-extension` folder from your browser's extension developer mode, then allow it to send observed HTTP/HTTPS URLs to the local analyzer. Follow `docs/BROWSER_INTEGRATION.md`. Extension installation is a one-time manual browser step.

## Troubleshooting
- If startup fails, open `darkpulse_launcher.log` in this folder.
- If Investigation or Analytics fails, run `VERIFY_DARKPULSE.bat` and save the output.
- Keep your existing `database/darkpulse.db` before replacing a project folder. Do not run multiple DarkPulse builds simultaneously.

## Scope
This is a B.Tech project prototype for local defensive monitoring and analyst workflows, not a production SOC, live threat-intelligence subscription, or guarantee of malicious-site detection.


First launch: double-click START_DARKPULSE.bat. It creates a local .venv, installs the three required packages if needed, starts the Flask backend, checks /api/health, and opens the browser. Internet is required if the packages are not already installed. Keep the launcher window open while using the app.


Browser protection note (v4.1): load browser-extension as an unpacked extension in Chromium. High-risk navigation is redirected to a DarkPulse warning interstitial after URL analysis returns; this prototype is not a kernel/network filter and cannot guarantee pre-request blocking before a page begins loading. Start the desktop app first.

## Native desktop companion

The launcher now opens `native_app.py`, a standalone Tkinter desktop window, rather than opening the browser dashboard as the main UI. The local Flask service remains the backend and the browser extension remains a separate install-once component.

Browser activity is collected only when the user explicitly installs/enables the extension. It records completed HTTP/HTTPS navigation URLs that the extension can observe. For supported search-engine URLs, the desktop app displays the query parameter contained in that URL. It does not capture keystrokes, unsubmitted text, passwords, cookies, private messages, or encrypted page contents. High-risk URL navigation is redirected to a warning page based on local scoring; this prototype cannot guarantee detection or block every harmful site.
