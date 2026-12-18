# Archive AI Lab: arranque local de API e interfaz para Windows 11.
# Iniciar_Archive_AI_Local.cmd ejecuta este archivo con doble clic.
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $raiz
$api = $null
$interfaz = $null

try {
    Write-Host ""
    Write-Host "ARCHIVE AI LAB | EDICION LOCAL SIN DOCKER" -ForegroundColor Magenta
    Write-Host "Instalacion y ejecucion solo en este computador." -ForegroundColor Cyan

    # Python 3.11 recomendado. 3.12-3.13 se admiten como alternativa.
    $pythonComando = $null
    $pythonArgumentos = @()
    $candidatos = @(
        @{ comando = "py"; argumentos = @("-3.11") },
        @{ comando = "py"; argumentos = @("-3.12") },
        @{ comando = "py"; argumentos = @("-3.13") },
        @{ comando = "python"; argumentos = @() }
    )
    foreach ($candidato in $candidatos) {
        if (-not (Get-Command $candidato.comando -ErrorAction SilentlyContinue)) { continue }
        $argsPy = @($candidato.argumentos)
        try {
            & $candidato.comando @argsPy -c "import sys; sys.exit(0 if (3,11) <= sys.version_info[:2] <= (3,13) else 1)" 2>$null
            if ($LASTEXITCODE -eq 0) {
                $pythonComando = $candidato.comando
                $pythonArgumentos = $argsPy
                break
            }
        } catch { continue }
    }
    if (-not $pythonComando) {
        throw "No se encontro Python 3.11, 3.12 o 3.13. Instala Python 3.11 para Windows y vuelve a ejecutar."
    }

    $virtual = Join-Path $raiz ".venv-local"
    $python = Join-Path $virtual "Scripts\python.exe"
    if (-not (Test-Path $python)) {
        Write-Host "[1/4] Creando entorno Python local..."
        & $pythonComando @pythonArgumentos -m venv $virtual
        if ($LASTEXITCODE -ne 0) { throw "No se pudo crear el entorno Python." }
    } else { Write-Host "[1/4] Entorno local encontrado." }

    $requisitos = Join-Path $raiz "requirements-local.txt"
    $firma = (Get-FileHash $requisitos -Algorithm SHA256).Hash
    $marca = Join-Path $virtual ".requirements-local.sha256"
    $instalado = (Test-Path $marca) -and ((Get-Content $marca -Raw).Trim() -eq $firma)
    if (-not $instalado) {
        Write-Host "[2/4] Instalando las dependencias locales (primera ejecucion)..."
        & $python -m pip install --disable-pip-version-check -r $requisitos
        if ($LASTEXITCODE -ne 0) { throw "Fallo la instalacion de dependencias. Revisa el error mostrado arriba." }
        Set-Content -Path $marca -Value $firma -Encoding ascii
    } else { Write-Host "[2/4] Dependencias listas." }

    # Desde Windows, Ollama atiende localhost; host.docker.internal era exclusivo
    # del contenedor Docker. Las claves Gemini se cargan de .env, sin mostrarlas.
    $env:PYTHONUTF8 = "1"
    $env:PYTHONPATH = $raiz
    $env:ARCHIVE_AI_MODO = "demo"
    $env:OLLAMA_URL = "http://127.0.0.1:11434"
    $env:API_URL = "http://127.0.0.1:8765"

    Write-Host "[3/4] Iniciando API y visor web en puertos locales..."
    try {
        $api = Start-Process -FilePath $python -WorkingDirectory $raiz -ArgumentList @(
            "-m", "uvicorn", "servicio.local_app:app",
            "--host", "127.0.0.1", "--port", "8765"
        ) -PassThru
    } catch {
        throw "No se pudo abrir el proceso de la API en el puerto 8765."
    }

    $lista = $false
    for ($intento = 1; $intento -le 40; $intento++) {
        if ($api.HasExited) { throw "La API se cerro antes de responder. Revisa la ventana de Python abierta." }
        try {
            $respuesta = Invoke-RestMethod -Uri "http://127.0.0.1:8765/salud" -TimeoutSec 1
            if ($respuesta.estado -eq "ok") { $lista = $true; break }
        } catch { Start-Sleep -Milliseconds 500 }
    }
    if (-not $lista) { throw "La API no respondio en el puerto 8765. Revisa si el puerto esta ocupado." }

    $interfaz = Start-Process -FilePath $python -WorkingDirectory (Join-Path $raiz "interfaz") -ArgumentList @(
        "-m", "uvicorn", "app:app",
        "--host", "127.0.0.1", "--port", "8088"
    ) -PassThru

    $lista = $false
    for ($intento = 1; $intento -le 40; $intento++) {
        if ($interfaz.HasExited) { throw "La interfaz se cerro antes de responder. Revisa la ventana de Python abierta." }
        try {
            $respuesta = Invoke-RestMethod -Uri "http://127.0.0.1:8088/salud" -TimeoutSec 1
            if ($respuesta.estado -eq "ok") { $lista = $true; break }
        } catch { Start-Sleep -Milliseconds 500 }
    }
    if (-not $lista) { throw "La interfaz no respondio en el puerto 8088." }

    Write-Host "[4/4] Archive AI Lab disponible." -ForegroundColor Green
    Write-Host ""
    Write-Host "ABRIR: http://127.0.0.1:8088/" -ForegroundColor Green
    Write-Host "Qwen requiere Ollama instalado y el modelo descargado en este PC."
    Write-Host "Gemini requiere GEMINI_API_KEY en .env; usa red externa."
    Start-Process "http://127.0.0.1:8088/"
    Write-Host ""
    [void](Read-Host "Presiona ENTER en esta ventana para detener Archive AI Lab")
}
catch {
    Write-Host ""
    Write-Host ("ERROR: " + $_.Exception.Message) -ForegroundColor Red
    Write-Host "No se han alterado tus documentos ni el proyecto en GitHub." -ForegroundColor Yellow
    [void](Read-Host "Presiona ENTER para cerrar")
    exit 1
}
finally {
    foreach ($proceso in @($interfaz, $api)) {
        if ($null -ne $proceso) {
            try {
                if (-not $proceso.HasExited) {
                    Stop-Process -Id $proceso.Id -Force -ErrorAction SilentlyContinue
                }
            } catch {}
        }
    }
    Pop-Location
}
