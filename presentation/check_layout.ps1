$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$project = Split-Path -Parent $root
$pptx = Get-ChildItem -Path $project -Filter '*.pptx' | Select-Object -First 1
$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($pptx.FullName, $true, $false, $false)
$issues = @()
foreach ($slide in $pres.Slides) {
    foreach ($sh in $slide.Shapes) {
        if ($sh.HasTextFrame -and $sh.TextFrame.HasText) {
            $tf = $sh.TextFrame2
            $tw = $tf.TextRange.BoundWidth
            $th = $tf.TextRange.BoundHeight
            $sw = $sh.Width
            $sh_h = $sh.Height
            if ($th -gt $sh_h + 4 -or $tw -gt $sw + 4) {
                $txt = $sh.TextFrame.TextRange.Text.Replace("`r", ' | ')
                if ($txt.Length -gt 70) { $txt = $txt.Substring(0, 70) }
                $issues += ("slide {0}: overflow textH={1:N0}>{2:N0} textW={3:N0}>{4:N0} :: {5}" -f `
                    $slide.SlideIndex, $th, $sh_h, $tw, $sw, $txt)
            }
        }
    }
}
$pres.Close()
$app.Quit()
if ($issues.Count -eq 0) { Write-Output 'NO TEXT OVERFLOW DETECTED' }
else { $issues | ForEach-Object { Write-Output $_ }; Write-Output "ISSUES: $($issues.Count)" }
