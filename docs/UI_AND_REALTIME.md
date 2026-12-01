# UI and Real-Time Behavior

The visual design is based on the supplied DarkPulse/SOC references: dark navy/black panels, red security accents, blue/cyan telemetry, left navigation, top status bar, threat map, threat feed, severity donut, charts, and analyst workflow.

Data is live/local: SQLite event records, psutil telemetry and browser-extension URL events.

The browser UI is not automatically full-page reloaded. Background polling updates the current view in place every five seconds. A high/critical event creates a security toast while the user remains on the current page.
