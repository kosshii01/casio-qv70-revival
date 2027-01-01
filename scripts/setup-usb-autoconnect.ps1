# Windows PowerShell 5.1. Preview by default. Close VMware Workstation before applying.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$VmxPath,
    [ValidatePattern('^[0-9a-fA-F]{4}$')][string]$Vid = '0403',
    [ValidatePattern('^[0-9a-fA-F]{4}$')][string]$PidHex = '6015',
    [switch]$Apply
)
$ErrorActionPreference = 'Stop'
$path = (Resolve-Path -LiteralPath $VmxPath).ProviderPath
if ([IO.Path]::GetExtension($path) -ne '.vmx') { throw 'Expected a .vmx file.' }
# Latin-1 provides a reversible mapping of bytes, including existing UTF-8 sequences.
$encoding = [Text.Encoding]::GetEncoding(28591)
$bytes = [IO.File]::ReadAllBytes($path)
$contents = $encoding.GetString($bytes)
if ($contents.Contains([char]0)) { throw 'Unsupported encoding or invalid VMX; no changes made.' }
$rule = 'usb.autoConnect.device0 = "vid:{0} pid:{1} autoclean:0"' -f $Vid.ToLowerInvariant(), $PidHex.ToLowerInvariant()
$rules = @([regex]::Matches($contents, '(?im)^\s*usb\.autoConnect\.device\d+\s*=.*$') | ForEach-Object { $_.Value.Trim() })
if ($rules.Count -eq 1 -and $rules[0] -eq $rule) { Write-Output 'Rule already configured.'; return }
if ($rules.Count -gt 0) { throw 'Existing USB autoConnect rules detected. Review them manually; no changes made.' }
Write-Output "Proposed rule: $rule"
if (-not $Apply) { Write-Output 'Preview only. Supply -Apply after a full guest shutdown and closing Workstation.'; return }
if (Get-Process -Name 'vmware','vmware-vmx' -ErrorAction SilentlyContinue) { throw 'Close VMware Workstation and shut down its VMs before applying.' }
$newline = if ($contents.Contains("`r`n")) { "`r`n" } else { "`n" }
$backup = "$path.bak.$(Get-Date -Format 'yyyyMMdd-HHmmss-fff')"
[IO.File]::Copy($path, $backup, $false)
$updated = $contents.TrimEnd([char]13,[char]10) + $newline + $rule + $newline
[IO.File]::WriteAllBytes($path, $encoding.GetBytes($updated))
if (-not ([IO.File]::ReadAllText($path, $encoding).Contains($rule))) { throw "Verification failed. Backup: $backup" }
Write-Output "Updated: $path"
Write-Output "Backup: $backup"
