$ErrorActionPreference = "Stop"

$helper = @'
param(
    [Parameter(Mandatory = $true)]
    [string]$LaunchUrl,
    [switch]$NoDialog
)

$ErrorActionPreference = "Stop"

$script:LaunchLog = Join-Path $env:LOCALAPPDATA "PlataformaCorporativa\syspro-launch.log"

function Write-LaunchLog {
    param([string]$Message)
    try {
        $directory = Split-Path -Parent $script:LaunchLog
        if (-not (Test-Path -LiteralPath $directory)) {
            New-Item -ItemType Directory -Force -Path $directory | Out-Null
        }
        $entry = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
        Add-Content -LiteralPath $script:LaunchLog -Value $entry -Encoding UTF8
    } catch {
        # El diagnostico local no debe impedir el lanzamiento.
    }
}

function Show-LaunchError {
    param([string]$Message)
    Write-LaunchLog ("ERROR " + $Message)
    if ($NoDialog) {
        return
    }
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
    Write-LaunchLog "START"
    $normalizedUrl = $LaunchUrl.Trim().Trim('"').Trim("'")
    $firstPart = $normalizedUrl.Substring(0, [Math]::Min(16, $normalizedUrl.Length))
    Write-LaunchLog ("ARG_LEN=" + $normalizedUrl.Length + " ARG_FIRST=" + $firstPart)
    if ($normalizedUrl -notmatch '^syspro://launch/?\?(.+)$') {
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
    Write-LaunchLog ("SERVER " + $server)
    $response = Invoke-RestMethod `
        -Uri "$server/api/external-launch/redeem" `
        -Method Post `
        -ContentType "application/json" `
        -Body (@{ token = $token } | ConvertTo-Json -Compress) `
        -TimeoutSec 15
    Write-LaunchLog "REDEEM_OK"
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
    Write-LaunchLog ("EXEC " + $executable)
    Start-Process `
        -FilePath $executable `
        -ArgumentList $argumentLine `
        -WorkingDirectory (Split-Path -Parent $executable)
    Write-LaunchLog "STARTED"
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
