# Read-only Windows PowerShell 5.1 diagnostics.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$VmxPath)
$folder = Split-Path -Parent (Resolve-Path -LiteralPath $VmxPath).ProviderPath
Get-Service -Name vmci,VMUSBArbService,VMAuthdService -ErrorAction SilentlyContinue |
    Format-Table Name,Status,StartType
Select-String -LiteralPath $VmxPath -Pattern '^\s*usb\.autoConnect\.device\d+' |
    ForEach-Object { $_.Line.Trim() }
$log = Join-Path $folder 'vmware.log'
if (Test-Path -LiteralPath $log) {
    Select-String -LiteralPath $log -Pattern 'SET_AUTO_CONNECT|Search for USB devices to connect|Module DevicePowerOn|VMFeature|VMCIDev' |
        Select-Object -Last 30 | ForEach-Object { $_.Line }
}
