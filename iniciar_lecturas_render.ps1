param([string]$Puerto)

$ErrorActionPreference = 'Stop'
$servidorRender = 'https://fundosancarlosapi.onrender.com'
try {
    $archivoToken = Join-Path $PSScriptRoot '.esp32-render-token'
    if (!(Test-Path -LiteralPath $archivoToken)) {
        throw 'Primero ejecuta GENERAR_TOKEN_RENDER.bat y agrega ese token como ESP32_TOKEN en Render.'
    }
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    Write-Host "Comprobando servidor: $servidorRender"
    Write-Host 'Si Render esta suspendido, el primer inicio puede tardar alrededor de un minuto.'
    $salud = Invoke-RestMethod -Uri "$servidorRender/salud/" -TimeoutSec 120 -MaximumRedirection 0
    if ($salud.ok -ne $true) { throw 'El servidor no confirmo su disponibilidad. Intenta nuevamente.' }
    Write-Host 'Servidor disponible. Mantiene el PC conectado a internet y el ESP32 por USB.'
    & (Join-Path $PSScriptRoot 'arduino/recibir_esp32.ps1') -Puerto $Puerto `
        -Servidor $servidorRender -ArchivoToken $archivoToken -TimeoutSegundos 90
} catch {
    Write-Host "No se pudieron iniciar las lecturas: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
