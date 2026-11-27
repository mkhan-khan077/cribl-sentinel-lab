# Cribl to Microsoft Sentinel: auth log pipeline and KQL detections (practice project)

Practice project on synthetic data. A Cribl Stream pipeline drops debug noise, masks tokens, and trims fields, then sends authentication logs to a Microsoft Sentinel
(Log Analytics) custom table, where three KQL detections look for brute force, password spray and success-after-failures.
This is a lab, not production experience.

## What it does
1. `gen_auth_logs.py` creates synthetic JSON auth logs with debug noise and two planted attacks (a brute force and a password spray).
2. A Cribl pipeline (`cribl/PIPELINE_NOTES.md`) drops debug events, masks tokens, normalizes `outcome`, and removes fields I don't want to pay to store.
3. A Cribl REST collector fetches the file from this repo and sends the result to a custom table in Microsoft Sentinel's Log Analytics workspace.
4. `kql/detections.kql` holds three detections run against that table.

## Results (what I observed)
| Step | Expected | What I got |
| --- | --- | --- |
| Events in | 1,084 | 1,084 |
| Debug events dropped | 400 | 400 |
| Events sent to Sentinel | 684 | 684 rows in the table, 684 unique |
| Size, in vs out (Cribl Preview, full event) | n/a | 537.62 KB to 146.35 KB (-72.78%); Drop alone -33.01%, Drop + Mask -35.49% |
| Brute force query | 203.0.113.50 / user05@example.com, 30 failures | matched |
| Password spray query | 203.0.113.77, 15 users | matched (30 failures) |
| Success after failures query | user05@example.com from 203.0.113.50 | matched (30 prior failures, success at 10:05:10 UTC) |

The size figures are from Cribl's preview statistics on this 1,084-event sample, not from an Azure ingestion bill.

<img width="1421" height="802" alt="Success_After_Failures" src="https://github.com/user-attachments/assets/58df655a-db39-45da-b07c-b860024057a7" />
<img width="1423" height="805" alt="Spray" src="https://github.com/user-attachments/assets/bfa21dfc-cbb9-482a-8efe-5f73cceb7e77" />
<img width="1423" height="804" alt="row_count" src="https://github.com/user-attachments/assets/9930cf2e-c2f7-4a14-aa54-89e2431320af" />
<img width="1418" height="805" alt="Brute_Force" src="https://github.com/user-attachments/assets/c1d7c05c-a12a-4feb-b58a-e678877db40b" />
<img width="1422" height="805" alt="cribl_diagnostics_table" src="https://github.com/user-attachments/assets/9d7d31dd-c4ce-4822-8c84-8a9267dd46a8" />
<img width="1423" height="799" alt="cribl_eval_function" src="https://github.com/user-attachments/assets/e029a025-1664-44a6-bb66-120f7aa7e28b" />


## Problems I hit and how I fixed them
See [TROUBLESHOOTING.md](TROUBLESHOOTING.md). Highlights: the custom-table wizard needing a `TimeGenerated` column, a Cribl field that takes a JavaScript expression (so a quoted client ID),
and `TimeGenerated` holding arrival time instead of event time, so the detections use the `ts` column.

## Limitations
- Synthetic data I generated, with attacks I planted, so detections finding them proves the pipeline works, not that the rules would work in production.
- Thresholds are my own guesses and were not tuned against a real baseline.
- Free-tier and trial limits apply; one small data set, one run that landed in the table.
- I did not find out why `TimeGenerated` held ingestion time, or why a second collector pass did not land (see the troubleshooting log).

## Run it
    python3 gen_auth_logs.py          (Python 3.8+, standard library only)
    then follow cribl/PIPELINE_NOTES.md and run kql/detections.kql in Log Analytics
