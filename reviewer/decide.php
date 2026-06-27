<?php
// Minimal fallback. Edit path if needed.
$base = 'C:/Users/Austi/set4lyfe-mock';
$id = $_GET['id'] ?? '';
$status = $_GET['status'] ?? '';

header('Content-Type: application/json');

if ($id && $status) {
  echo json_encode(['ok' => false, 'error' => 'Use server.py for approval actions.']);
  exit;
}

echo json_encode(['ok' => false, 'error' => 'No action']);
?>
