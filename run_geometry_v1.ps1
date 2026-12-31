[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('check','setup','source','forecast','target','score')]
    [string]$Stage,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$sourceIds = 'q25','q35','smol'
$targetIds = 'liquid','tiny'
function Invoke-GeometryStage {
    param([string]$Operation, [string]$Checkpoint)
    $arguments = @('-B', (Join-Path $PSScriptRoot 'geometry_v1.py'), $Operation)
    if ($Checkpoint) { $arguments += $Checkpoint }
    Write-Output "$Operation $Checkpoint"
    & $Python @arguments
    if ($LASTEXITCODE -ne 0) { throw "Failed $Operation $Checkpoint" }
}
Push-Location -LiteralPath $PSScriptRoot
try {
    switch ($Stage) {
        'check' { foreach ($v in ($sourceIds + $targetIds)) { Invoke-GeometryStage check $v } }
        'setup' {
            Invoke-GeometryStage init
            foreach ($v in ($sourceIds + $targetIds)) { Invoke-GeometryStage probe $v }
        }
        'source' { foreach ($v in $sourceIds) { Invoke-GeometryStage generate $v } }
        'forecast' { Invoke-GeometryStage forecast }
        'target' { foreach ($v in $targetIds) { Invoke-GeometryStage generate $v } }
        'score' { Invoke-GeometryStage score }
    }
} finally { Pop-Location }
