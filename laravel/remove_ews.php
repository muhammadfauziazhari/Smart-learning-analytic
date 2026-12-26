<?php
$file = "resources/views/Kaprodi/Dashboard.blade.php";
$content = file_get_contents($file);
$start = "<!-- Konten: EWS -->";
$end = "<!-- Konten: LAPORAN -->";
$posStart = strpos($content, $start);
$posEnd = strpos($content, $end);
if ($posStart !== false && $posEnd !== false) {
    $endPos = $posEnd + strlen($end);
    $newContent = substr($content, 0, $posStart) . substr($content, $endPos);
    file_put_contents($file, $newContent);
    echo "Removed EWS panel section\n";
} else {
    echo "Pattern not found\n";
}