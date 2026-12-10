param([switch]$Renovar)
$ErrorActionPreference = 'Stop'
try {
    $archivoToken = Join-Path $PSScriptRoot '.esp32-render-token'
    if ((Test-Path -LiteralPath $archivoToken) -and !$Renovar) {
        $token = [IO.File]::ReadAllText($archivoToken).Trim()
    } else {
        $bytes = New-Object byte[] 32
        $generador = [Security.Cryptography.RandomNumberGenerator]::Create()
        try { $generador.GetBytes($bytes) } finally { $generador.Dispose() }
        $token = [Convert]::ToBase64String($bytes).TrimEnd('=').Replace('+', '-').Replace('/', '_')
        [IO.File]::WriteAllText($archivoToken, $token, [Text.UTF8Encoding]::new($false))
    }
    if ($token -cnotmatch '^[A-Za-z0-9_-]{43}$') {
        throw 'El archivo del token no es valido. Ejecuta generar_token_render.ps1 -Renovar para reemplazarlo.'
    }
    Set-Clipboard -Value $token
    Write-Host 'Token copiado al portapapeles. Pegalo en Render como valor de ESP32_TOKEN.'
    Write-Host 'Se guardo una copia privada en .esp32-render-token, excluida de Git.'
    Write-Host 'Este archivo no cambia el token del Django local.'
} catch {
    Write-Host "No se pudo preparar el token: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
