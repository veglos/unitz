param([string]$Model = 'shield', [string]$Reference)
$ErrorActionPreference = 'Stop'
if ($Model -notmatch '^[a-zA-Z0-9_-]+$') { throw 'Invalid model name' }
$blender = $env:BLENDER_EXE
if (!$blender) { $blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' }
$script = (Resolve-Path -LiteralPath "$PSScriptRoot\models\$Model.py").Path
$blenderArgs = @('--background','--factory-startup','--python-exit-code','1','--python',"$PSScriptRoot\unitz.py",'--',$script)
if ($Reference) { $blenderArgs += (Resolve-Path -LiteralPath $Reference).Path }
& $blender @blenderArgs
if ($LASTEXITCODE -ne 0) { throw "Blender exited with code $LASTEXITCODE" }
