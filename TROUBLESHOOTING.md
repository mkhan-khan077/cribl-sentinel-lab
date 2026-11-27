# Troubleshooting log

Problems I actually hit while building this, what I saw, and what fixed it.

| # | What I saw | Cause / fix |
| --- | --- | --- |
| 1 | Custom table wizard failed on the schema page | My sample file had a `ts` field but no `TimeGenerated` column, which Log Analytics tables need. Added a transformation: `source \| extend TimeGenerated = todatetime(ts)`. |
| 2 | New table `AuthLogs_CL` missing from the Tables list right after creating it | It took a few minutes to appear; refreshing the page fixed it. |
| 3 | Cribl destination form: `Invalid or unexpected token` on Client ID | The field takes a JavaScript expression. A bare GUID is not valid JavaScript, so it must be quoted: `'xxxxxxxx-...'`. |
| 4 | Datagen source had no way to pick my uploaded sample file | The dropdown listed Cribl's own generator files, not my Preview sample. Switched to a REST collector that fetches the file from a raw GitHub URL. |
| 5 | KQL error at `first` | `first` is a reserved word in KQL; renamed the columns to `first_seen` / `last_seen`. |
| 6 | Query returned nothing for my events / row counts looked wrong | The portal time-range picker filters on `TimeGenerated`. My events are dated Nov 20 but I loaded them Nov 27, so the range has to cover the ingestion day, not the event dates. |
| 7 | `TimeGenerated` showed the arrival time (Nov 27), not the `ts` event time (Nov 20) | I did not find out why my wizard transformation did not set it. Workaround: the detections use the `ts` column (already a `datetime`) for all time logic. |
| 8 | Cribl Monitoring showed two passes (2.17k events in, 1.37k out) but the table held one pass | Sentinel had 684 rows, 684 unique, so nothing was duplicated, but I did not determine why the other pass did not land. Re-running a collector job does not track what it already sent, so duplicates are possible. |
