# Cribl to Microsoft Sentinel: auth log pipeline and KQL detections (practice project)

Practice project on synthetic data. A Cribl Stream pipeline cleans, masks and reduces authentication logs and routes them to Microsoft Sentinel,
where three KQL detections look for brute force, password spray and success-after-failures.
This is a lab, not production experience.

## What it does
1. `gen_auth_logs.py` creates synthetic JSON auth logs with debug noise and two planted attacks (a brute force and a password spray).
2. A Cribl pipeline drops debug events, masks tokens, normalizes fields, and sends the rest to a Sentinel custom table.
3. `kql/detections.kql` holds three detections run against that table.

## Results (fill in from your real run, only what you observed)
| Step | Expected | What I got |
| --- | --- | --- |
| Events in | 1,084 | |
| Debug events dropped | 400 | |
| Events sent to Sentinel | 684 | |
| Bytes in vs out | | |
| Brute force query | 203.0.113.50 / user05@example.com, 30 failures | |
| Password spray query | 203.0.113.77, 15 users | |
| Success after failures query | user05@example.com from 203.0.113.50 | |

## Problems I hit and how I fixed them
(copy from your troubleshooting log, this is the most valuable section)

## Limitations
- Synthetic data I generated, with attacks I planted, so detections finding them proves the pipeline works, not that the rules would work in production.
- Thresholds are my own guesses and were not tuned against a real baseline.
- Free-tier and trial limits apply; one small data set.

## Run it
    python3 gen_auth_logs.py          (Python 3.8+, standard library only)
    then follow cribl/PIPELINE_NOTES.md and run kql/detections.kql in Sentinel
