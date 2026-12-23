$ErrorActionPreference = "Stop"

$helper = @'
param(
    [Parameter(Mandatory = $true)]
    [string]$LaunchUrl
)

$ErrorActionPreference = "Stop"

function Show-LaunchError {
    param([string]$Message)
    try {
        Add-Type -AssemblyName PresentationFramework
        [System.Windows.MessageBox]::Show(
            $Message,
            "Plataforma Corporativa - SYSPRO",
            "OK",
            "Warning"
        ) | Out-Null
    } catch {
        # El lanzador puede ejecutarse sin interfaz grafica.
    }
}

function Quote-ProcessArgument {
    param([string]$Value)
    if ($Value -notmatch '[\s"]') {
        return $Value
    }
    $escaped = [regex]::Replace($Value, '(\\*)"', '$1$1\"')
    $escaped = [regex]::Replace($escaped, '(\\+)$', '$1$1')
    return '"' + $escaped + '"'
}

try {
    if ($LaunchUrl -notmatch '^syspro://launch\?(.+)$') {
        throw "Enlace de lanzamiento SYSPRO invalido."
    }
    $query = @{}
    foreach ($part in ($Matches[1] -split '&')) {
        $pair = $part -split '=', 2
        if ($pair.Count -eq 2) {
            $query[[uri]::UnescapeDataString($pair[0])] = [uri]::UnescapeDataString($pair[1])
        }
    }
    $token = [string]$query["token"]
    $server = ([string]$query["server"]).TrimEnd('/')
    if ([string]::IsNullOrWhiteSpace($token) -or $server -notmatch '^https?://') {
        throw "Token o servidor de lanzamiento invalido."
    }
    $response = Invoke-RestMethod `
        -Uri "$server/api/external-launch/redeem" `
        -Method Post `
        -ContentType "application/json" `
        -Body (@{ token = $token } | ConvertTo-Json -Compress) `
        -TimeoutSec 15
    $executable = [string]$response.ejecutable
    if ($executable -notmatch '^[A-Za-z]:\\SYSPRO[^\\]*\\BASE\\IMPCSC\.EXE$') {
        throw "El ejecutable recibido no es un cliente SYSPRO permitido."
    }
    $arguments = @()
    foreach ($argument in @($response.argumentos)) {
        $value = [string]$argument
        if ($value -match '[\r\n\x00]') {
            throw "Argumento de lanzamiento invalido."
        }
        if ($value -notmatch '^(/WCF=|/BASEDIR=|/oper=|/pass=|/comp=|/F$)') {
            throw "Argumento de lanzamiento no permitido."
        }
        $arguments += $value
    }
    $argumentLine = (($arguments | ForEach-Object { Quote-ProcessArgument $_ }) -join ' ')
    Start-Process `
        -FilePath $executable `
        -ArgumentList $argumentLine `
        -WorkingDirectory (Split-Path -Parent $executable)
} catch {
    Show-LaunchError $_.Exception.Message
    exit 1
}
'@

$targetDir = Join-Path $env:LOCALAPPDATA "PlataformaCorporativa"
New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
$helperPath = Join-Path $targetDir "syspro-launch.ps1"
Set-Content -LiteralPath $helperPath -Value $helper -Encoding UTF8

$powershell = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
$protocolCommand = (
    '"' + $powershell +
    '" -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "' +
    $helperPath + '" "%1"'
)
New-Item -Path "HKCU:\Software\Classes\syspro" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\syspro" -Name "(default)" -Value "URL:SYSPRO Launcher"
Set-ItemProperty -Path "HKCU:\Software\Classes\syspro" -Name "URL Protocol" -Value ""
New-Item -Path "HKCU:\Software\Classes\syspro\shell\open\command" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\syspro\shell\open\command" -Name "(default)" -Value $protocolCommand

Write-Host "Lanzador SYSPRO instalado para el usuario actual."
Write-Host "El portal ya puede abrir SYSPRO con el boton Abrir."
