<div align="center">

<img src="assets/flow.svg" alt="labledger workflow" width="100%">

# LabLedger

**Keep experiment context, observations and measurements together in a portable notebook.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Runtime](https://img.shields.io/badge/runtime-standard%20library-16A34A) ![License](https://img.shields.io/badge/license-MIT-8B5CF6)

</div>

Lab notes lose value when measurements are separated from experiment context. LabLedger links timestamped observations to named experiments and exports a readable Markdown record.

## Features

- Create named experiments with stable numeric IDs.
- Log observations, numeric measurements and units.
- List entries chronologically.
- Export one experiment as a Markdown report.

## Quick start

Python 3.10 or newer. No third-party packages are required.

```bash
python3 main.py new "LED thermal test"
python3 main.py log 1 temperature 42.5 --unit C --note "After 10 minutes"
python3 main.py list 1
python3 main.py export 1 --output led-test.md
```

Run python3 main.py --help for the full command reference.

## Verify

```bash
python3 main.py --self-test
python3 -m unittest discover -s tests -v
```

Tests use temporary files or databases and synthetic records.

## Data and privacy

All processing happens locally. There are no network calls, telemetry or API keys.

## Project layout

- main.py — application and built-in self-test.
- tests/test_main.py — automated core checks.
- assets/flow.svg — animated workflow mark.
- LICENSE — MIT.

## Contributing

Include a small reproducible input with bug reports. Keep pull requests focused and run the test suite before submitting.

## License

MIT. See [LICENSE](LICENSE).
