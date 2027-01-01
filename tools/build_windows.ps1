param(
    [string]$Python = "python",
    [string]$Iscc = "",
    [switch]$TestInstall
)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
function Invoke-Checked {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed with exit code $LASTEXITCODE" }
}
$version = (& $Python -c "from identity import VERSAO; print(VERSAO)").Trim()
if ($LASTEXITCODE -ne 0) { throw "Version check failed" }
if ($version -notmatch '^\d+\.\d+\.\d+$') { throw "Invalid VERSION: $version" }
if (-not $Iscc) {
    $cmd = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($cmd) { $Iscc = $cmd.Source }
    else { $Iscc = Join-Path ${env:ProgramFiles(x86)} "Inno Setup 6\ISCC.exe" }
}
if (-not (Test-Path $Iscc)) { throw "Install Inno Setup 6 or specify -Iscc." }
Invoke-Checked $Python @("-m","venv",".build-venv")
$py = Join-Path (Get-Location) ".build-venv\Scripts\python.exe"
Invoke-Checked $py @("-m","pip","install","-r","requirements-build.txt")
$env:SDL_VIDEODRIVER = "dummy"
$env:SDL_AUDIODRIVER = "dummy"
Invoke-Checked $py @("-m","pytest","-q")
Invoke-Checked $py @("main.py","--smoke-test")
Invoke-Checked $py @("tools/build_portable.py")
function Test-GameExe {
    param([string]$Executable)
    $process = Start-Process -FilePath $Executable -ArgumentList "--smoke-test" -PassThru
    if (-not $process.WaitForExit(60000)) {
        $process.Kill()
        throw "Game smoke test timed out: $Executable"
    }
    if ($process.ExitCode -ne 0) { throw "Packaged game failed: $($process.ExitCode)" }
}
Test-GameExe "dist\TLC-CIV\TLC-CIV.exe"
Invoke-Checked $Iscc @("/DMyAppVersion=$version","installer\TLC-CIV.iss")
$setup = "dist-installer\TLC-CIV-Setup-$version-x64.exe"
if (-not (Test-Path $setup)) { throw "Installer missing: $setup" }
# A silent install/launch/uninstall verifies the actual setup, not just the bundle.
if ($TestInstall) {
    $testDir = Join-Path $env:TEMP ("TLC-CIV-Test-" + [guid]::NewGuid().ToString())
    try {
        $install = Start-Process -FilePath $setup -ArgumentList @("/VERYSILENT","/SUPPRESSMSGBOXES","/NORESTART","/DIR=`"$testDir`"","/NOICONS") -Wait -PassThru
        if ($install.ExitCode -ne 0) { throw "Installer failed: $($install.ExitCode)" }
        Test-GameExe (Join-Path $testDir "TLC-CIV.exe")
        $uninstall = Join-Path $testDir "unins000.exe"
        $process = Start-Process -FilePath $uninstall -ArgumentList @("/VERYSILENT","/SUPPRESSMSGBOXES","/NORESTART") -Wait -PassThru
        if ($process.ExitCode -ne 0) { throw "Uninstaller failed: $($process.ExitCode)" }
    } finally {
        if (Test-Path $testDir) { Remove-Item $testDir -Recurse -Force }
    }
}
Get-FileHash $setup -Algorithm SHA256
Write-Host "Installer: $setup"
