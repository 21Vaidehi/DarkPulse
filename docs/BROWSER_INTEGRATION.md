# Browser integration

Chromium: Chrome, Edge, Brave and Opera/other Chromium browsers can load `browser-extension` as an unpacked extension. Firefox uses `browser-extension-firefox`. The extension analyzes HTTP/HTTPS navigation through the local DarkPulse API and shows a warning for high-risk URLs. Restricted browser pages such as chrome:// are not accessible to ordinary extensions. Safari on Windows is not supported by this package.
