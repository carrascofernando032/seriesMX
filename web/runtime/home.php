<?php
declare(strict_types=1);

header('Vary: Accept', false);
header('Cache-Control: no-cache');
header('Link: </llms.txt>; rel="describedby"; type="text/plain", </index.md>; rel="alternate"; type="text/markdown"');
header('Allow: GET, HEAD');

$method = $_SERVER['REQUEST_METHOD'];
if ($method !== 'GET' && $method !== 'HEAD') {
    http_response_code(405);
    exit;
}

// Retain HTML for generic Accept values, and honor explicit Markdown preferences.
$accept = strtolower($_SERVER['HTTP_ACCEPT'] ?? '');
$qualities = [];
foreach (explode(',', $accept) as $entry) {
    [$type, $parameters] = array_pad(explode(';', trim($entry), 2), 2, '');
    $quality = 1.0;
    if (preg_match('/(?:^|;)\s*q\s*=\s*([^;]+)/', $parameters, $match)) {
        $value = trim($match[1]);
        $quality = preg_match('/^(?:0(?:\.\d{0,3})?|1(?:\.0{0,3})?)$/D', $value) ? (float) $value : 0.0;
    }
    $type = trim($type);
    $qualities[$type] = max($quality, $qualities[$type] ?? 0.0);
}
$markdown = $qualities['text/markdown'] ?? 0.0;
$html = $qualities['text/html'] ?? $qualities['text/*'] ?? $qualities['*/*'] ?? ($accept === '' ? 1.0 : 0.0);
if ($markdown <= 0.0 && $html <= 0.0) {
    http_response_code(406);
    exit;
}
$serveMarkdown = $markdown > 0.0 && $markdown >= $html;
header('Content-Type: ' . ($serveMarkdown ? 'text/markdown' : 'text/html') . '; charset=utf-8');
if ($method === 'GET') {
    readfile(__DIR__ . ($serveMarkdown ? '/index.md' : '/index.html'));
}
