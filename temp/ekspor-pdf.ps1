param(
  [string]$Docx = "C:\laragon\www\smart-learning-analytic\docs\SKPPL-EduTrack-FormatContoh.docx",
  [string]$Pdf  = "C:\laragon\www\smart-learning-analytic\docs\SKPPL-EduTrack-FormatContoh.pdf"
)
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($Docx, $false, $false)

  # Perbarui seluruh field (termasuk membuat entri daftar isi)
  $doc.Fields.Update() | Out-Null
  if ($doc.TablesOfContents.Count -ge 1) { $doc.TablesOfContents.Item(1).Update() | Out-Null }

  # Rapatkan format entri daftar isi (Word menimpa gaya dengan format langsung)
  if ($doc.TablesOfContents.Count -ge 1) {
    foreach ($p in $doc.TablesOfContents.Item(1).Range.Paragraphs) {
      $lvl1 = ($p.Style.NameLocal -match "1$")
      $p.Range.Font.Name = "Arial"
      $p.Range.Font.Size = 10.5
      $p.Range.Font.Bold = $lvl1
      $p.Format.SpaceBefore = 0
      $p.Format.SpaceAfter = 1
      $p.Format.LineSpacingRule = 0
    }
  }
  $doc.Repaginate()

  # Perbarui hanya nomor halaman (PAGEREF) agar nomor mengikuti halaman baru
  foreach ($f in $doc.Fields) {
    if ($f.Type -eq 37) { $f.Update() | Out-Null }
  }
  $doc.Repaginate()
  $doc.Save()
  $doc.ExportAsFixedFormat($Pdf, 17)
  Write-Output ("PDF dibuat. Halaman: " + $doc.ComputeStatistics(2))
  $doc.Close(0)
} finally {
  $word.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
