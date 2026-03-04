# This script sets up a scheduled task to run the weekly_twitter_report.py script.
# Gold Tier Upgrade: Path uses central config.

Write-Host "Setting up Weekly Twitter (X) Report Task..." -ForegroundColor Cyan

# Define the full path to the weekly_twitter_report.py script
$scriptPath = Join-Path (Get-Item -Path ".\weekly_twitter_report.py").Directory.FullName "weekly_twitter_report.py"

# Ensure the path is correct even if the script is moved
if (-not (Test-Path $scriptPath)) {
    Write-Error "weekly_twitter_report.py not found at $scriptPath. Please check the path."
    exit 1
}

# IMPORTANT: You need to specify the Twitter User ID for the report.
# This can be hardcoded here, or ideally passed as an argument.
# For this example, we'll pass it as an argument. Replace with the target user's ID.
$twitterUserId = "YOUR_TWITTER_USER_ID" # <<< REPLACE THIS with the Twitter User ID you want to analyze. e.g. "2244994945" for TwitterDev

if ($twitterUserId -eq "YOUR_TWITTER_USER_ID") {
    Write-Error "Please update 'setup_weekly_twitter_report.ps1' with a valid Twitter User ID."
    exit 1
}


$Action = New-ScheduledTaskAction -Execute "python" -Argument "$scriptPath --user_id $twitterUserId" -WorkingDirectory (Get-Item -Path ".").FullName
$Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Tuesday -At "04:00" # Run every Tuesday at 4 AM
$Principal = New-ScheduledTaskPrincipal -UserId "$env:USERNAME" -LogonType Interactive
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName "AI_Employee_Weekly_Twitter_Report" -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "Generates a weekly Twitter (X) engagement report for the AI Employee." -Force # -Force to overwrite if exists

Write-Host "Task 'AI_Employee_Weekly_Twitter_Report' created. It will run every Tuesday at 4 AM." -ForegroundColor Green
Write-Host "To run it now manually: Start-ScheduledTask -TaskName 'AI_Employee_Weekly_Twitter_Report'" -ForegroundColor Yellow