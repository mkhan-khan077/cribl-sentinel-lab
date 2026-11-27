# Cribl pipeline: what I built

Goal: take raw auth logs (`data/auth_logs.jsonl`), clean and reduce them in Cribl Stream, and send them to Microsoft Sentinel (a Log Analytics custom table).
Built on Cribl.Cloud's free tier and an Azure free account.

## Pipeline `auth_to_sentinel` (functions in order)
1. **Drop**: filter `level == 'DEBUG'`. Removes 400 of 1,084 events.
2. **Mask**: match regex `.*`, replace expression `'REDACTED'`, applied to field `auth_token` only.
3. **Eval**: `outcome = outcome.toLowerCase()`, and remove fields `_raw`, `cribl_breaker`, `cribl_pipe`, `level`, `host`, `source`.
   `_raw` has to go: it still holds the original line, including the unmasked token, so masking `auth_token` alone does not protect it.
   Cribl re-adds `cribl_pipe` on exit, so it still shows in the output.

## How the data got into Cribl
- Cribl Preview: imported `auth_logs.jsonl` as sample data to build and measure the pipeline.
- Real run: a **REST collector** fetched the file from this repo's raw GitHub URL (event breaker: the built-in newline-delimited JSON ruleset, Discover type None, Send to Routes off, pipeline `auth_to_sentinel`, destination the Sentinel destination).
  I first tried a Datagen source, but my uploaded sample file was not available to it.

## Azure side
- Resource group, Log Analytics workspace, Microsoft Sentinel enabled (free trial).
- Data collection endpoint (DCE), custom table `AuthLogs_CL` created with the portal wizard (schema from a sample JSON file), data collection rule (DCR).
- Entra app registration with a client secret, and the **Monitoring Metrics Publisher** role on the DCR.
- Cribl destination: Azure Microsoft Sentinel, endpoint configuration by ID (DCE URL, DCR immutable ID, stream name `Custom-AuthLogs_CL`), OAuth login URL with the tenant ID, client ID entered as a quoted JavaScript expression, client secret stored in Cribl's secret store.

## Cleanup
Delete the Azure resource group, delete or let expire the client secret, and check the Azure cost page after a day.
