# Compile and Run Java Backend
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $ScriptDir

Write-Host "Compiling Java Backend..." -ForegroundColor Cyan
if (-not (Test-Path "bin")) { New-Item -ItemType Directory -Path "bin" }
javac -d bin src/com/forum/*.java

if ($LASTEXITCODE -eq 0) {
    Write-Host "Java Backend Compiled Successfully!" -ForegroundColor Green
    Write-Host "Starting Java Service on http://localhost:8080..." -ForegroundColor Yellow
    java -cp bin com.forum.MainApplication
}
else {
    Write-Host "Compilation Failed!" -ForegroundColor Red
}

Pop-Location
