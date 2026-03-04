# This script assumes the project root is the current working directory.
# It starts all core Python and Node.js services.

# Gold Tier Upgrade: This now runs the supervisor, which manages other processes.

Write-Host "Starting Gold Tier AI Employee Supervisor..." -ForegroundColor Yellow

$supervisorProcess = Start-Process -FilePath "python" -ArgumentList "supervisor.py" -PassThru -NoNewWindow
Write-Host "Supervisor started (PID: $($supervisorProcess.Id))" -ForegroundColor Green

Write-Host "The Supervisor is now managing all core agent processes." -ForegroundColor Yellow
Write-Host "To stop the entire AI Employee, terminate the Supervisor process (PID: $($supervisorProcess.Id))." -ForegroundColor Yellow