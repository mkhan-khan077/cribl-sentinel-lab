# Cribl pipeline: what to build

Goal: take raw auth logs (data/auth_logs.jsonl), clean and reduce them in Cribl Stream, and send them to Microsoft Sentinel.
Use Cribl.Cloud's free tier (or any Stream instance you control) and an Azure free account for Sentinel.

## Steps
1. **Load sample data.** In Stream, open Data > Sample Data (or the pipeline's preview) and upload `data/auth_logs.jsonl`. Confirm you see ~1,084 events.
2. **Create a pipeline** (for example `auth_to_sentinel`) with these functions, in order. Check the function names in your Stream version:
   - **Drop**: filter `level == 'DEBUG'`. Expect 400 events dropped, 684 left (see `data/expected.json`).
   - **Mask**: replace the `auth_token` value with a fixed string (for example `REDACTED`). Confirm no `tok_` values remain in the preview.
   - **Eval**: add or normalize fields, for example `outcome = outcome.toLowerCase()`, and remove fields you don't want to pay to store (such as `level`).
   - **Remove / Rename fields** as needed to match your Sentinel table's columns.
3. **Measure the reduction.** Compare events and bytes in vs out in the preview. Write the real numbers in the README.
4. **Send real events through.** Create an HTTP-type source (or use the preview-to-destination capture), post `auth_logs.jsonl` to it with curl, and add a route that sends matching events through the pipeline.
5. **Add the Sentinel destination.** Create a Microsoft Sentinel destination in Stream and follow Cribl's current docs for the Azure side (app registration, data collection endpoint and rule, custom table). Azure setup is where most people get stuck.
6. **Verify in Sentinel.** In Logs, run `AuthLogs_CL | count` and compare it with the number Cribl reports sending. Then run the three queries in `kql/detections.kql`.

## Keep a troubleshooting log as you go
For every problem you hit (permissions, a rejected payload, a table that stays empty, a column name mismatch), write one line: what you saw, what you tried, what fixed it.
That log is the best part of the project. It's your answer to "tell me about a time you troubleshot a pipeline or an Azure problem."

## Cleanup (avoid surprise charges)
When you're done, delete the Azure resource group, or at least the Log Analytics workspace, and stop any running Cribl workers.
Check the cost page in the Azure portal after a day.
