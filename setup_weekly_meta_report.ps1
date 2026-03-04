# This script sets up a scheduled task to run the weekly_meta_report.py script.
# Gold Tier Upgrade: Path uses central config.

Write-Host "Setting up Weekly Meta Performance Report Task..." -ForegroundColor Cyan

# Define the full path to the weekly_meta_report.py script
$scriptPath = Join-Path (Get-Item -Path ".\weekly_meta_report.py").Directory.FullName "weekly_meta_report.py"

# Ensure the path is correct even if the script is moved
if (-not (Test-Path $scriptPath)) {
    Write-Error "weekly_meta_report.py not found at $scriptPath. Please check the path."
    exit 1
}

$Action = New-ScheduledTaskAction -Execute "python" -Argument "$scriptPath" -WorkingDirectory (Get-Item -Path ".").FullName
$Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At "03:00" # Run every Monday at 3 AM
$Principal = New-ScheduledTaskPrincipal -UserId "$env:USERNAME" -LogonType Interactive
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName "AI_Employee_Weekly_Meta_Report" -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "Generates a weekly social media performance report for the AI Employee." -Force # -Force to overwrite if exists

Write-Host "Task 'AI_Employee_Weekly_Meta_Report' created. It will run every Monday at 3 AM." -ForegroundColor Green
Write-Host "To run it now manually: Start-ScheduledTask -TaskName 'AI_Employee_Weekly_Meta_Report'" -ForegroundColor Yellow