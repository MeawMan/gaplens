# Rebuilds gaplens.zip from the package source in src\gaplens (run after editing any .py file).
# Zip entries use forward slashes (gaplens/methods/base.py) so Pyodide unpacks them correctly;
# PowerShell's Compress-Archive would write backslashes on Windows PowerShell 5.1.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$src = Join-Path $here 'src'
$out = Join-Path $here 'gaplens.zip'
if (-not (Test-Path (Join-Path $src 'gaplens\__init__.py'))) { Write-Host "src\gaplens was not found next to this script."; exit 1 }
# The Python web server (python -m gaplens.webapp) serves the same page as index.html, without the Pyodide bridge.
# Keep src\gaplens\static\index.html in step with index.html.
$page = [IO.File]::ReadAllText((Join-Path $here 'index.html'))
$static = [regex]::Replace($page, '<script src="bridge\.js"></script>\r?\n?', '')
New-Item -ItemType Directory -Force (Join-Path $src 'gaplens\static') | Out-Null
Copy-Item (Join-Path $here 'import.js') (Join-Path $src 'gaplens\static\import.js') -Force
[IO.File]::WriteAllText((Join-Path $src 'gaplens\static\index.html'), $static, (New-Object Text.UTF8Encoding $false))
if (Test-Path $out) { Remove-Item $out -Force }
$zip = [IO.Compression.ZipFile]::Open($out, 'Create')
try {
    Get-ChildItem -Path (Join-Path $src 'gaplens') -Recurse -File |
        Where-Object { $_.FullName -notmatch '\\__pycache__\\' -and $_.FullName -notmatch '\\gaplens\\static\\' -and $_.Extension -ne '.pyc' } |
        ForEach-Object {
            $rel = $_.FullName.Substring($src.Length + 1).Replace('\', '/')
            [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $_.FullName, $rel, 'Optimal')
        }
} finally { $zip.Dispose() }
$n = ([IO.Compression.ZipFile]::OpenRead($out)).Entries.Count
Write-Host "gaplens.zip rebuilt: $n files"
