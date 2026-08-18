<?php
/**
 * Dhaivam Ephemeris Service — HTTP front door.
 *
 * A thin wrapper around calculate.py (Swiss Ephemeris via pyswisseph, sidereal
 * Lahiri ayanamsa). This entire service is published under AGPL-3.0-or-later
 * because it links against the free (AGPL) build of Swiss Ephemeris — see
 * https://github.com/softwavehub/dhaivam-ephemeris-service for source.
 *
 * POST /  with JSON body: {"date":"YYYY-MM-DD","time":"HH:MM","tz_offset":5.5,"lat":..,"lon":..}
 */

header('Content-Type: application/json');
header('X-Source-Code: https://github.com/softwavehub/dhaivam-ephemeris-service');

const PYTHON_BIN = '/opt/alt/python311/bin/python3.11';
const SCRIPT_PATH = __DIR__ . '/calculate.py';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode([
        'error' => 'Use POST with a JSON body: {date, time, tz_offset, lat, lon}',
        'source' => 'https://github.com/softwavehub/dhaivam-ephemeris-service',
    ]);
    exit;
}

$input = file_get_contents('php://input');
$payload = json_decode($input, true);

if (!is_array($payload) || !isset($payload['date'], $payload['time'], $payload['lat'], $payload['lon'])) {
    http_response_code(400);
    echo json_encode(['error' => 'Missing required fields: date, time, lat, lon']);
    exit;
}

$descriptors = [
    0 => ['pipe', 'r'],
    1 => ['pipe', 'w'],
    2 => ['pipe', 'w'],
];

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

$result = json_decode($stdout, true);
if ($result === null) {
    http_response_code(500);
    echo json_encode(['error' => 'Invalid output from calculation engine', 'raw' => $stdout]);
    exit;
}

$result['source'] = 'https://github.com/softwavehub/dhaivam-ephemeris-service';
echo json_encode($result);
