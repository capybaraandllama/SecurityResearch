# Hunting queries

Field names differ per platform; the logic is what matters. Tested shapes are
marked. Nothing here is copy-pasted from vendor blogs - these are written
against the artefacts published for this CVE.

## 1. Microsoft Defender XDR / Sentinel (KQL)

### 1.1 Compiler launched by the IIS worker

```kql
DeviceProcessEvents
| where Timestamp > ago(30d)
| where InitiatingProcessFileName =~ "w3wp.exe"
| where FileName in~ ("vbc.exe", "csc.exe")
| project Timestamp, DeviceName, AccountName, FileName,
          ProcessCommandLine, InitiatingProcessCommandLine
| order by Timestamp desc
```

A compiler launch means a page was compiled. Combine with the shell rule
below: the pair within a few seconds is the exploit's fingerprint.

### 1.2 Shell or reconnaissance spawned by the IIS worker

```kql
DeviceProcessEvents
| where Timestamp > ago(30d)
| where InitiatingProcessFileName =~ "w3wp.exe"
| where FileName in~ ("cmd.exe", "powershell.exe", "whoami.exe", "hostname.exe",
                     "net.exe", "net1.exe", "netstat.exe", "ipconfig.exe",
                     "tasklist.exe", "route.exe", "certutil.exe", "bitsadmin.exe")
| project Timestamp, DeviceName, FileName, ProcessCommandLine
| order by Timestamp desc
```

### 1.3 Compiled payload assemblies for pages nobody asked for

```kql
DeviceFileEvents
| where Timestamp > ago(30d)
| where ActionType == "FileCreated"
| where FolderPath has "Temporary ASP.NET Files"
| where FileName startswith "App_Web_"
| summarize count(), min(Timestamp), max(Timestamp) by DeviceName, FileName
| order by max_Timestamp desc
```

`App_Web_default.aspx.*.dll` on a host whose site has no `default.aspx` is a
strong signal; the legitimate case is "the app actually has that page".

### 1.4 Exposed but unpatched inventory

Microsoft's guidance keys on the ASP.NET version below the fixed build
(4.8.4813.0 / 4.8.9366.0 / 4.8.10011.0 depending on the OS line) plus an
active managed handler:

```kql
DeviceTvmSoftwareInventory
| where SoftwareName has "ASP.NET"
| extend v = parse_version(SoftwareVersion)
| where v < parse_version("4.8.4813.0")
| project DeviceName, SoftwareName, SoftwareVersion
```

## 2. Sentinel W3CIISLog (if you ship IIS logs)

```kql
W3CIISLog
| where TimeGenerated > ago(30d)
| where CsUriStem matches regex @"(?i)(%E2%80%9[DCF]|%E2%80%A8|\(X\(|/\.\.\./)"
     or CsUriStem has "aspnet_webadmin"
| extend decoded = url_decode(CsUriStem)
| project TimeGenerated, cIP, csMethod, scStatus, TimeTaken, CsUriStem, decoded
| order by TimeGenerated desc
```

## 3. Elastic / generic ECS

```json
{
  "query": {
    "bool": {
      "filter": [
        { "term": { "event.category": "process" } },
        { "term": { "process.parent.name": "w3wp.exe" } },
        { "terms": { "process.name": ["vbc.exe", "csc.exe"] } }
      ]
    }
  }
}
```

## 4. Splunk (IIS or proxy sourcetype)

```
index=web sourcetype=iis
  (cs_uri_stem="*%E2%80%9D*" OR cs_uri_stem="*%E2%80%A8*" OR cs_uri_stem="*(X(*")
| eval len=len(cs_uri_stem)
| stats count min(_time) as first max(_time) as last values(sc_status) as status
        max(len) as max_len by c_ip
| where count > 0
| sort - count
```

## 5. Parsing hazard: U+2028 in `cs-uri-stem`

IIS logs the **decoded** path, so a NemesIIS payload puts a literal U+2028
(LINE SEPARATOR) inside `cs-uri-stem`. Python's `str.splitlines()`,
`str.split()` and several log shippers treat U+2028 as a line break, which
tears the record apart and shifts every field after it — the source IP ends
up looking like it is part of the URI. Read logs as bytes, split on `\r\n`
only, and decode afterwards. `triage_iis_logs.py` does this; the first version
of it did not, and reported the payload as the client address on a real
capture.

## 6. Triage checklist for a positive hit

1. Was the request a `probe` or did a payload follow? Look for a second
   request from the same source within minutes, then for `w3wp.exe` children.
2. Did the host compile anything? `App_Web_*.dll` timestamps in the ASP.NET
   temp directory, `vbc.exe` process creation.
3. What did the worker spawn? `cmd.exe` with `%TEMP%\o` / `%TEMP%\e`
   redirection, `certutil -decode`, `powershell -EncodedCommand`, `MSBuild.exe`
   with a `project.xml` under `C:\ProgramData\`.
4. Persistence? New scheduled tasks, new local admins, WinRM/RDP enabled,
   webshells in web roots.
5. Secrets? `machineKey` reads, `web.config` access, connection strings.
   Rotate keys and credentials whether or not you find the read.
