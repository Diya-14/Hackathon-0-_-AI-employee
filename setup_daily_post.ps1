# This script sets up a scheduled task to run the daily_marketing.py script.
# Gold Tier Upgrade: Path uses central config.

Write-Host "Setting up Daily Marketing Task..." -ForegroundColor Cyan

# Define the full path to the daily_marketing.py script
$scriptPath = Join-Path (Get-Item -Path ".\daily_marketing.py").Directory.FullName "daily_marketing.py"

# Ensure the path is correct even if the script is moved
if (-not (Test-Path $scriptPath)) {
    Write-Error "daily_marketing.py not found at $scriptPath. Please check the path."
    exit 1
}

$Action = New-ScheduledTaskAction -Execute "python" -Argument "$scriptPath" -WorkingDirectory (Get-Item -Path ".\").FullName
$Trigger = New-ScheduledTaskTrigger -Daily -At 9am
$Principal = New-ScheduledTaskPrincipal -UserId "$env:USERNAME" -LogonType Interactive
$Settings = New-ScheduledTaskSettingsSet

Register-ScheduledTask -TaskName "AI_Employee_Daily_Marketing" -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "Generates a daily marketing post task for the AI Employee." -Force # -Force to overwrite if exists

Write-Host "Task 'AI_Employee_Daily_Marketing' created. It will run daily at 9 AM." -ForegroundColor Green
Write-Host "To run it now manually: Start-ScheduledTask -TaskName 'AI_Employee_Daily_Marketing'" -ForegroundColor Yellow