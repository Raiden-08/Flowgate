Write-Host ""
Write-Host "Starting FlowGate..."
Write-Host ""

docker compose up -d

docker compose -f docker-compose.dev.yml up --build