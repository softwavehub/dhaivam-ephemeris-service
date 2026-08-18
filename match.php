<?php
/**
 * Dhaivam Ephemeris Service — Kundali matching (Ashtakoot) HTTP front door.
 * Same AGPL-3.0-or-later disclosure as index.php - see
 * https://github.com/softwavehub/dhaivam-ephemeris-service
 *
 * POST / with JSON body: {"boy": {date,time,tz_offset,lat,lon}, "girl": {...}}
 */

header('Content-Type: application/json');
header('X-Source-Code: https://github.com/softwavehub/dhaivam-ephemeris-service');

const PYTHON_BIN = '/opt/alt/python311/bin/python3.11';
const SCRIPT_PATH = __DIR__ . '/match.py';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['error' => 'Use POST with a JSON body: {boy: {...}, girl: {...}}']);
    exit;
}

$payload = json_decode(file_get_contents('php://input'), true);

if (!is_array($payload) || !isset($payload['boy'], $payload['girl'])) {
    http_response_code(400);
    echo json_encode(['error' => 'Missing required fields: boy, girl']);
    exit;
}

$descriptors = [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']];
$process = proc_open([PYTHON_BIN, SCRIPT_PATH], $descriptors, $pipes);

if (!is_resource($process)) {
    http_response_code(500);
    echo json_encode(['error' => 'Failed to start calculation process']);
    exit;
}

fwrite($pipes[0], json_encode($payload));
fclose($pipes[0]);

$stdout = stream_get_contents($pipes[1]);
$stderr = stream_get_contents($pipes[2]);
fclose($pipes[1]);
fclose($pipes[2]);

$exitCode = proc_close($process);

if ($exitCode !== 0) {
    http_response_code(500);
    echo json_encode(['error' => 'Calculation failed', 'detail' => trim($stderr ?: $stdout)]);
    exit;
}

echo $stdout;
