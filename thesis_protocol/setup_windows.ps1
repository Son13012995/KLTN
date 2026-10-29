[CmdletBinding()]
param(
    [switch]$SkipNode,
    [switch]$SkipVSCode,
    [switch]$SkipPackages
)

$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$auditDir = Join-Path $PSScriptRoot 'environment'
New-Item -ItemType Directory -Path $auditDir -Force | Out-Null
$logPath = Join-Path $auditDir ('setup_' + (Get-Date -Format 'yyyyMMdd_HHmmss') + '.log')
Start-Transcript -LiteralPath $logPath | Out-Null

function Refresh-ProcessPath {
    $machinePath = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    $env:Path = $machinePath + ';' + $userPath + ';' + $env:Path
}

function Invoke-WinGetInstall([string]$Id, [switch]$UserScope, [switch]$Repair) {
    $argsList = @('install', '--id', $Id, '--exact', '--source', 'winget', '--silent',
        '--accept-package-agreements', '--accept-source-agreements', '--disable-interactivity')
    if ($UserScope) { $argsList += @('--scope', 'user') }
    if ($Repair) { $argsList += '--force' }
    & winget @argsList
    if ($LASTEXITCODE -ne 0 -and $LASTEXITCODE -ne -1978335189) {
        throw "WinGet could not install $Id (exit $LASTEXITCODE). See $logPath"
    }
    Refresh-ProcessPath
}

function Find-Python312 {
    $candidatePaths = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'),
        (Join-Path $env:ProgramFiles 'Python312\python.exe')
    )
    $pythonCommand = Get-Command python.exe -ErrorAction SilentlyContinue
    if ($pythonCommand) { $candidatePaths += $pythonCommand.Source }
    foreach ($candidatePath in $candidatePaths) {
        if (Test-Path -LiteralPath $candidatePath -PathType Leaf) {
            try {
                $versionCheck = & $candidatePath -c "import sys,struct; print(sys.version_info[:2]==(3,12) and struct.calcsize('P')==8)" 2>$null
                if ($LASTEXITCODE -eq 0 -and $versionCheck -eq 'True') { return $candidatePath }
            } catch { }
        }
    }
    return $null
}

function Find-Code {
    $codePaths = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\Microsoft VS Code\bin\code.cmd'),
        (Join-Path $env:ProgramFiles 'Microsoft VS Code\bin\code.cmd')
    )
    $codeCommand = Get-Command code.cmd -ErrorAction SilentlyContinue
    if ($codeCommand) { $codePaths += $codeCommand.Source }
    foreach ($codePath in $codePaths) {
        if (Test-Path -LiteralPath $codePath -PathType Leaf) {
            $codeExe = Join-Path (Split-Path (Split-Path $codePath -Parent) -Parent) 'Code.exe'
            if (Test-Path -LiteralPath $codeExe -PathType Leaf) { return $codePath }
        }
    }
    return $null
}

try {
    Refresh-ProcessPath
    Write-Host '1/5: Checking Windows Package Manager...'
    if (-not (Get-Command winget.exe -ErrorAction SilentlyContinue)) {
        throw 'WinGet is unavailable. Install/update Microsoft App Installer, then run this script again: https://learn.microsoft.com/windows/package-manager/winget/'
    }
    & winget --version
    if ($LASTEXITCODE -ne 0) { throw 'WinGet cannot start in this terminal. Run this script in your normal PowerShell terminal.' }

    Write-Host '2/5: Checking Python 3.12 x64...'
    $python312 = Find-Python312
    if (-not $python312) {
        Invoke-WinGetInstall -Id 'Python.Python.3.12' -UserScope
        $python312 = Find-Python312
    }
    if (-not $python312) { throw 'Python 3.12 x64 was not found after installation.' }
    & $python312 --version

    Write-Host '3/5: Checking Node.js and VS Code...'
    if (-not $SkipNode) {
        $nodeCommand = Get-Command node.exe -ErrorAction SilentlyContinue
        if (-not $nodeCommand) { Invoke-WinGetInstall -Id 'OpenJS.NodeJS.LTS' }
        $nodeCommand = Get-Command node.exe -ErrorAction SilentlyContinue
        if (-not $nodeCommand) { throw 'Node.js was not found after installation. Reopen PowerShell and rerun setup.' }
        & $nodeCommand.Source --version
    }
    $code = Find-Code
    if (-not $SkipVSCode) {
        if (-not $code) {
            # Repair is limited to VS Code when its runnable executable is missing.
            Invoke-WinGetInstall -Id 'Microsoft.VisualStudioCode' -UserScope -Repair
            $code = Find-Code
        }
        if (-not $code) { throw 'VS Code is still incomplete. Finish/restart its installer, then rerun setup.' }
        foreach ($extensionId in @('ms-python.python', 'ms-python.debugpy')) {
            & $code --install-extension $extensionId
            if ($LASTEXITCODE -ne 0) { throw "Could not install VS Code extension $extensionId" }
        }
    }

    Write-Host '4/5: Preparing the separate thesis environment...'
    $venvPath = Join-Path $projectRoot '.venv-thesis'
    $venvPython = Join-Path $venvPath 'Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
        & $python312 -m venv $venvPath
        if ($LASTEXITCODE -ne 0) { throw 'Could not create .venv-thesis. See the setup log.' }
    }
    & $venvPython -m pip --version
    if ($LASTEXITCODE -ne 0) {
        & $venvPython -m ensurepip --upgrade --default-pip
        if ($LASTEXITCODE -ne 0) { throw 'Could not initialize pip in .venv-thesis.' }
    }
    if (-not $SkipPackages) {
        & $venvPython -m pip install --disable-pip-version-check -r (Join-Path $PSScriptRoot 'requirements.txt')
        if ($LASTEXITCODE -ne 0) { throw 'Package installation failed. No historical environment was modified.' }
    }
    & $venvPython -m pip check
    if ($LASTEXITCODE -ne 0) { throw 'The new environment has inconsistent dependencies.' }

    Write-Host '5/5: Verifying the environment...'
    & $venvPython -X utf8 -c "import sys,numpy,scipy,sklearn,numba,lda,joblib,igraph,yaml; print(sys.executable); print({p.__name__:getattr(p,'__version__','loaded') for p in [numpy,scipy,sklearn,numba,lda,joblib,igraph,yaml]})"
    if ($LASTEXITCODE -ne 0) { throw 'A required Python package could not be imported.' }
    Write-Host ''
    Write-Host 'Setup complete. In VS Code open this project folder:'
    Write-Host $projectRoot
    Write-Host 'Open CHAY_THUC_NGHIEM.py and click Run Python File. See PROTOCOL_THUC_NGHIEM.md.'
    Write-Host ('Log: ' + $logPath)
} finally {
    Stop-Transcript | Out-Null
}
