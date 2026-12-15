# Changelog

## 2.2.0

This release builds on the archived [sivel/speedtest-cli](https://github.com/sivel/speedtest-cli) project.

### Server discovery

- Prefer the nearby-server JSON directory and retain XML fallbacks.
- Retry other directories if automatic selection finds only servers more than 100 km away. Keep the nearest available list in sparsely served regions.
- Respect explicit server IDs, exclusions, probe timeouts and HTTPS directory settings.
- Reject unreachable servers, prefer consistent responses and clear stale selections between lookups.

### Transfers and error handling

- Coordinate concurrent transfers through a completion queue and propagate worker failures.
- Pass cancellation signals to transfer workers and stop scheduling new requests after cancellation or timeout.
- Match upload payload lengths to their headers, exclude failed uploads and honor smaller server acknowledgements.
- Report an error if a requested transfer produces no measurable data. Python callers can catch `SpeedtestTransferError`.
- Report missing or invalid configuration fields without a traceback. Preserve the command parser's exit status of 2 for invalid arguments.

### Maintenance

- Add regression tests and local HTTP transfer tests. Replace Travis CI with GitHub Actions for Python 3.10 through 3.14.
- Update installation instructions, package links and the manual for this fork.
- Fix timestamp and output stream warnings on Python 3.14.

### Measurement notes

The displayed ping keeps the historical half-HTTP-time estimate. Interrupted uploads can be undercounted.
The `--secure` flag covers Speedtest.net configuration and directory requests. Test servers can still use HTTP.
