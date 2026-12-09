$ErrorActionPreference = 'Stop'
$path = 'C:\laragon\www\smart-learning-analytic\docs\SKPPL-EduTrack.docx'
$pdf  = 'C:\laragon\www\smart-learning-analytic\docs\SKPPL-EduTrack.pdf'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($path, $false, $false)
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
    $doc.Repaginate()
    Write-Output ("Halaman: " + $doc.ComputeStatistics(2))
    $doc.Save()
    $doc.ExportAsFixedFormat($pdf, 17)
    $doc.Close($false)
    Write-Output "PDF tersimpan: $pdf"
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
