# This script sets up a scheduled task to run the weekly_financial_audit.py script.
# Gold Tier Upgrade: Path uses central config.

Write-Host "Setting up Weekly Financial Audit Task..." -ForegroundColor Cyan

# Define the full path to the weekly_financial_audit.py script
$scriptPath = Join-Path (Get-Item -Path ".\weekly_financial_audit.py").Directory.FullName "weekly_financial_audit.py"

# Ensure the path is correct even if the script is moved
if (-not (Test-Path $scriptPath)) {
    Write-Error "weekly_financial_audit.py not found at $scriptPath. Please check the path."
    exit 1
}

$Action = New-ScheduledTaskAction -Execute "python" -Argument "$scriptPath" -WorkingDirectory (Get-Item -Path ".").FullName
$Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At "02:00" # Run every Sunday at 2 AM
$Principal = New-ScheduledTaskPrincipal -UserId "$env:USERNAME" -LogonType Interactive
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName "AI_Employee_Weekly_Financial_Audit" -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "Generates a weekly financial audit report for the AI Employee." -Force # -Force to overwrite if exists

Write-Host "Task 'AI_Employee_Weekly_Financial_Audit' created. It will run every Sunday at 2 AM." -ForegroundColor Green
Write-Host "To run it now manually: Start-ScheduledTask -TaskName 'AI_Employee_Weekly_Financial_Audit'" -ForegroundColor Yellow