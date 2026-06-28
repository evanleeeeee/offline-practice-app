# Ensure Python 3.10+ (system -> winget -> embedded portable)
$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$RuntimeDir = Join-Path $ProjectRoot "runtime\python"
$MarkerFile = Join-Path $ProjectRoot "runtime\.python-ready"
$MinVersion = [version]"3.10.0"

function Test-PythonExe([string[]]$CmdArgs) {
    if (-not $CmdArgs -or -not $CmdArgs[0]) { return $false }
    try {
        $exe = $CmdArgs[0]
        $rest = @()
        if ($CmdArgs.Length -gt 1) { $rest = $CmdArgs[1..($CmdArgs.Length - 1)] }
        $out = & $exe @rest -c "import sys; print('%s.%s.%s' % sys.version_info[:3])" 2>$null
        return ([version]$out -ge $MinVersion)
    } catch { return $false }
}

function Find-SystemPython {
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py -and (Test-PythonExe @("py", "-3"))) { return @("py", "-3") }
    $python = Get-Command python -ErrorAction SilentlyContinue
    if ($python -and (Test-PythonExe @($python.Source))) { return @($python.Source) }
    return $null
}

function Install-EmbeddedPython {
    Write-Host '(setup) Downloading portable Python...'
    $version = "3.11.9"
    $zipUrl = "https://www.python.org/ftp/python/$version/python-$version-embed-amd64.zip"
    $zipPath = Join-Path $ProjectRoot "runtime\python-embed.zip"
    $null = New-Item -ItemType Directory -Force -Path $RuntimeDir

    Invoke-WebRequest -Uri $zipUrl -OutFile $zipPath -UseBasicParsing
    Expand-Archive -Path $zipPath -DestinationPath $RuntimeDir -Force
    Remove-Item $zipPath -Force

    $pthFile = Get-ChildItem $RuntimeDir -Filter "python*._pth" | Select-Object -First 1
    if ($pthFile) {
        $content = Get-Content $pthFile.FullName -Raw
        $content = $content -replace "#import site", "import site"
        if ($content -notmatch "Lib\\site-packages") {
            $content += "`nLib\site-packages`n"
        }
        Set-Content -Path $pthFile.FullName -Value $content -Encoding ASCII
    }

    $null = New-Item -ItemType Directory -Force -Path (Join-Path $RuntimeDir "Lib\site-packages")
    $getPip = Join-Path $ProjectRoot "runtime\get-pip.py"
    Invoke-WebRequest -Uri "https://bootstrap.pypa.io/get-pip.py" -OutFile $getPip -UseBasicParsing
    $pyExe = Join-Path $RuntimeDir "python.exe"
    & $pyExe $getPip --no-warn-script-location
    Remove-Item $getPip -Force -ErrorAction SilentlyContinue
    Write-Host '(setup) Portable Python ready'
    return @($pyExe)
}

function Install-WingetPython {
    $winget = Get-Command winget -ErrorAction SilentlyContinue
    if (-not $winget) { return $null }
    Write-Host '(setup) Installing Python 3.11 via winget...'
    & winget install -e --id Python.Python.3.11 --accept-package-agreements --accept-source-agreements --silent 2>&1 | Out-Null
    Start-Sleep -Seconds 5
    $localPy = "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe"
    if (Test-PythonExe @($localPy)) { return @($localPy) }
    return (Find-SystemPython)
}

# --- main ---
$pythonArgs = Find-SystemPython
if (-not $pythonArgs) {
    $pythonArgs = Install-WingetPython
}
if (-not $pythonArgs) {
    $embedded = Join-Path $RuntimeDir "python.exe"
    if (-not (Test-PythonExe @($embedded))) {
        $pythonArgs = Install-EmbeddedPython
    } else {
        $pythonArgs = @($embedded)
    }
}

if (-not $pythonArgs) {
    Write-Error 'Cannot setup Python. Install Python 3.10+ from https://www.python.org/downloads/'
    exit 1
}

$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$VenvDir = Join-Path $ProjectRoot ".venv"

if (-not (Test-Path $VenvPython)) {
    Write-Host '(setup) Creating virtual environment...'
    $venvOk = $false
    try {
        if ($pythonArgs[0] -eq "py") {
            & py -3 -m venv $VenvDir 2>$null
        } else {
            & $pythonArgs[0] -m venv $VenvDir 2>$null
        }
        if (Test-Path $VenvPython) { $venvOk = $true }
    } catch { $venvOk = $false }

    if (-not $venvOk) {
        Write-Host '(setup) venv unavailable, using portable Python directly'
        $VenvPython = $pythonArgs[0]
    }
}

Write-Host '(setup) Installing dependencies...'
& $VenvPython -m pip install -r (Join-Path $ProjectRoot "requirements.txt") -q
if ($LASTEXITCODE -ne 0) {
    Write-Error 'pip install failed'
    exit 1
}

$null = New-Item -ItemType Directory -Force -Path (Join-Path $ProjectRoot "runtime")
Set-Content -Path $MarkerFile -Value "ok" -Encoding ASCII
Write-Host '(setup) Python environment ready'
exit 0
