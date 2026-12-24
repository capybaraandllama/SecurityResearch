# setup.ps1 - turn a fresh Windows Server 2022 eval install into the
# deliberately vulnerable NemesIIS lab host.
#
# Runs once from FirstLogonCommands (see autounattend.xml). Everything it
# does is local, offline and reversible: rebuild the VM from the ISO when
# you are done with it.
#
# Vulnerability configuration (both halves matter):
#   1. IIS + ASP.NET 4.8 are installed (platform is what is broken).
#   2. The site's web.config targets .NET Framework 4.5, which turns on
#      Switch.System.IO.UseLegacyPathHandling=true, which is what makes
#      "..." behave like "..".
#
# Windows Update is disabled so the box stays vulnerable. Never connect
# this VM to a network with inbound access.

$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
$root = 'C:\inetpub\wwwroot'
Start-Transcript -Path 'C:\lab-setup.log' -Append

Write-Host '[lab] disabling Windows Update'
$au = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU'
New-Item -Path $au -Force | Out-Null
Set-ItemProperty -Path $au -Name NoAutoUpdate -Value 1 -Type DWord -Force
Set-Service wuauserv -StartupType Disabled -ErrorAction SilentlyContinue
Stop-Service wuauserv -Force -ErrorAction SilentlyContinue

Write-Host '[lab] installing IIS + ASP.NET 4.8'
$features = @(
  'Web-Server', 'Web-WebServer', 'Web-Common-Http', 'Web-Default-Doc',
  'Web-Static-Content', 'Web-Http-Errors', 'Web-Http-Logging',
  'Web-ISAPI-Ext', 'Web-ISAPI-Filter', 'Web-Net-Ext45', 'Web-Asp-Net45',
  'Web-Mgmt-Console', 'NET-Framework-45-ASPNET', 'NET-Framework-45-Core'
)
Install-WindowsFeature -Name $features -ErrorAction Continue | Out-Null

Write-Host '[lab] writing site configuration (targetFramework 4.5)'
@'
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <system.web>
    <!-- The whole lab: a pre-4.6.2 target keeps legacy path handling on. -->
    <httpRuntime targetFramework="4.5" />
    <compilation targetFramework="4.5" />
  </system.web>
  <system.webServer>
    <defaultDocument enabled="true" />
    <directoryBrowse enabled="false" />
  </system.webServer>
</configuration>
'@ | Set-Content -Path "$root\web.config" -Encoding UTF8

# A page that compiles as VB.NET with no Language directive. Used by the
# "page" variant of the PoC; it is also the most realistic student target.
@'
<%@ Page Language="VB" %>
<!DOCTYPE html>
<html><body>
<p>Contoso inventory service</p>
<p>Server time: <%= DateTime.Now.ToString("u") %></p>
</body></html>
'@ | Set-Content -Path "$root\v.aspx" -Encoding UTF8

# Mirror the IIS log tree into the web root so the host can pull evidence
# over HTTP (/logs/u_ex*.log) without mounting the disk image.
New-Item -ItemType Directory -Path "$root\logs" -Force | Out-Null

Write-Host '[lab] collecting version + WinSxS landing-page candidates'
$dotnet = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full' -ErrorAction SilentlyContinue).Version
$os = (Get-CimInstance Win32_OperatingSystem).Caption
$lines = @(
  "os=$os",
  "dotnet_framework=$dotnet",
  "hostname=$env:COMPUTERNAME",
  "generated=$(Get-Date -Format o)",
  ''
)
$lines += 'candidate WinSxS web-admin pages (DCS = first four bytes are DCS\x01):'
foreach ($d in Get-ChildItem 'C:\Windows\WinSxS' -Directory -Filter '*aspnet_webadmin*' -ErrorAction SilentlyContinue) {
  $page = Join-Path $d.FullName 'default.aspx'
  if (-not (Test-Path $page)) { continue }
  $bytes = [System.IO.File]::ReadAllBytes($page)[0..3]
  $magic = -join ($bytes | ForEach-Object { if ($_ -ge 32 -and $_ -lt 127) { [char]$_ } else { '.' } })
  $lines += ("{0}  size={1}  magic={2}" -f $d.Name, (Get-Item $page).Length, $magic)
}
$lines | Set-Content -Path "$root\lab-report.txt" -Encoding UTF8

# Keep the copy in the web root fresh (cheap, 60 s) so triage can be run
# against a real log without touching the disk image.
schtasks /Create /TN LabLogSync /SC MINUTE /MO 1 /RU SYSTEM /F /TR `
  "cmd /c copy /y C:\inetpub\logs\LogFiles\W3SVC1\u_ex*.log C:\inetpub\wwwroot\logs\ >nul 2>&1" | Out-Null

'ready' | Set-Content -Path 'C:\lab-ready.txt'
Write-Host '[lab] done - report at http://<vm>/lab-report.txt'
Stop-Transcript
