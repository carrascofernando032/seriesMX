<?php
declare(strict_types=1);

function reply($id, array $payload, int $status = 200): void
{
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode(['jsonrpc' => '2.0', 'id' => $id] + $payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
}

function rpcError($id, int $code, string $message, int $status = 200): void
{
    reply($id, ['error' => ['code' => $code, 'message' => $message]], $status);
}

header('Cache-Control: no-store');
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '' && $origin !== 'https://seriesmx.com.mx') {
    http_response_code(403);
    exit;
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Allow: POST');
    http_response_code(405);
    exit;
}
$contentType = strtolower(trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0]));
if ($contentType !== 'application/json') {
    http_response_code(415);
    exit;
}
$body = file_get_contents('php://input', false, null, 0, 65537);
if ($body === false || strlen($body) > 65536) {
    http_response_code(413);
    exit;
}
$request = json_decode($body);
if (json_last_error() !== JSON_ERROR_NONE) {
    rpcError(null, -32700, 'Parse error', 400);
    exit;
}
$id = $request->id ?? null;
if (!is_object($request) || ($request->jsonrpc ?? null) !== '2.0'
    || !is_string($request->method ?? null)
    || (property_exists($request, 'id') && !is_string($id) && !is_int($id))
) {
    rpcError(null, -32600, 'Invalid Request', 400);
    exit;
}

$card = json_decode(file_get_contents(__DIR__ . '/.well-known/mcp/server-card.json'));
$supported = [$card->protocolVersion, '2025-06-18'];
$version = $_SERVER['HTTP_MCP_PROTOCOL_VERSION'] ?? '2025-06-18';
if (!in_array($version, $supported, true)) {
    rpcError($id, -32600, 'Unsupported MCP protocol version', 400);
    exit;
}
if (!property_exists($request, 'id')) {
    http_response_code(202);
    exit;
}
$params = $request->params ?? new stdClass();
if (!is_object($params)) {
    rpcError($id, -32602, 'Invalid params');
    exit;
}
$portal = json_decode(file_get_contents(__DIR__ . '/portal-tool.json'));
switch ($request->method) {
    case 'initialize':
        $requested = $params->protocolVersion ?? null;
        if (!is_string($requested) || !is_object($params->capabilities ?? null)
            || !is_object($params->clientInfo ?? null)
        ) {
            rpcError($id, -32602, 'Invalid initialization parameters');
            break;
        }
        reply($id, ['result' => [
            'protocolVersion' => in_array($requested, $supported, true) ? $requested : $card->protocolVersion,
            'capabilities' => $card->capabilities,
            'serverInfo' => $card->serverInfo,
        ]]);
        break;
    case 'ping':
        reply($id, ['result' => new stdClass()]);
        break;
    case 'tools/list':
        reply($id, ['result' => ['tools' => [$portal->tool]]]);
        break;
    case 'tools/call':
        $arguments = $params->arguments ?? new stdClass();
        if (($params->name ?? null) !== $portal->tool->name || !is_object($arguments)
            || get_object_vars($arguments) !== []
        ) {
            rpcError($id, -32602, 'Unknown tool or invalid arguments');
            break;
        }
        reply($id, ['result' => ['content' => [[
            'type' => 'text',
            'text' => json_encode($portal->pages, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES),
        ]]]]);
        break;
    default:
        rpcError($id, -32601, 'Method not found');
}
