# Verification and limitations

## What is checked
- `VERIFY_DARKPULSE.bat` verifies installed dependencies, required SQLite columns, Analytics aggregate SQL, and read-only Flask routes used by Investigation and Analytics.
- The verification script does not insert demo events or alter existing collected records.
- Analytics values come from `events`; browser observations come from records submitted by the browser extension.
- Empty database states are legitimate and shown as empty rather than filled with invented metrics.

## Safe demonstration
The `/api/test-event` route creates a controlled demonstration event and is intended only for a clearly labelled college demo. It should never be described as a real external attack.

## Known boundaries
- This is a local defensive prototype, not a production SOC or certified threat-intelligence service.
- URL classification uses local rules and a packaged logistic-regression artifact; model quality must be independently evaluated before making performance claims.
- No live third-party reputation service, geolocation enrichment, or Tor hidden-service crawling is implemented. A `.onion` hostname is context, not proof of maliciousness.
- Browser monitoring covers only URLs submitted by the installed extension; it cannot reconstruct unobserved history or infer a search query from a homepage visit.
- Location and browser/device identity are not invented when absent.
- The verifier checks the local application environment, but it does not certify production security, privacy compliance, or model accuracy.
