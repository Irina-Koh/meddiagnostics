$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$project = Split-Path -Parent $root
$pptx = Get-ChildItem -Path $project -Filter '*.pptx' | Select-Object -First 1
$out = Join-Path $root 'preview'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($pptx.FullName, $true, $false, $false)
$pres.Export($out, 'PNG', 1280, 720)
$count = $pres.Slides.Count
$pres.Close()
$app.Quit()
Write-Output "Exported $count slides to $out"
