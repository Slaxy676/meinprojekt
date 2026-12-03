# Mein erstes GitHub-Projekt

## Defensive DDoS Detection Lab

A small, local learning project for finding unusually high request counts in **synthetic data**. This lab does not send network traffic, capture packets, open a service, or change firewall settings.

### Project files

- `data/synthetic_traffic.csv` — invented measurements, including two marked sample spikes.
- `src/detector.py` — a simple anomaly detector written with Python's standard library.
- `requirements.txt` — documents that no third-party packages are needed.

The local `.venv/` environment is intentionally not part of this repository.

### Run the detector

Python 3.10 or newer is recommended. From the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python src/detector.py
```

You can also pass a CSV file and change the threshold:

```bash
python src/detector.py data/synthetic_traffic.csv --sigma 3
```

The detector expects a `timestamp` and `requests_per_second` column. If a `label` column exists, rows labeled `normal` form the baseline. Without labels, all rows form the baseline.

### How it works

The detector calculates the baseline mean and standard deviation, then flags a row when its request count is above:

```
mean + (sigma × standard deviation)
```

The default `sigma` is 3. The sample file includes 28 normal rows and two synthetic spikes; the detector should flag those two spikes.

### Limits and safe practice

A high request count is only a signal to investigate. It does not prove that a DDoS attack is happening. Real services need a representative baseline, checks for false alarms, and other context such as endpoint, time of day, error rate, and latency. This starter project does not inspect live traffic.

Keep exercises local and use synthetic data. Do not generate disruptive traffic or test systems unless you own them and have clear permission.
