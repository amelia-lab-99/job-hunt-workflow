# Creates a Windows Task Scheduler job that runs the job search every Monday 8am.
# Run once:   powershell -ExecutionPolicy Bypass -File .\setup-schedule.ps1
# Remove:     Unregister-ScheduledTask -TaskName "JobHuntWizard" -Confirm:$false

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$bat  = Join-Path $root "run_weekly.bat"

if (-not (Test-Path $bat)) { throw "run_weekly.bat not found at $bat" }

$action  = New-ScheduledTaskAction -Execute $bat
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 8:00am
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -DontStopOnIdleEnd `
            -ExecutionTimeLimit (New-TimeSpan -Hours 1)

Register-ScheduledTask -TaskName "JobHuntWizard" -Action $action -Trigger $trigger `
    -Settings $settings -Description "Weekly job search fetch -> Obsidian" -Force

Write-Host "Scheduled 'JobHuntWizard' for every Monday 8:00am." -ForegroundColor Green
Write-Host "Edit/remove it in Task Scheduler, or rerun this script to update."
