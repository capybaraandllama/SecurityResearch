<?php
// The entire application. It prints a line and does nothing else: no input
// handling, no session_start(), no file upload code. That is the point of the
// case study — the vulnerable code runs in request startup, before this file.
header('Content-Type: text/plain');
echo "ok sapi=" . PHP_SAPI . " php=" . PHP_VERSION . "\n";
