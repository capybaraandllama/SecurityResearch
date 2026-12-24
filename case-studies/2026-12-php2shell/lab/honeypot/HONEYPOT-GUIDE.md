# Honeypot — `php2shell_decoy.py`

A single-file decoy that looks like a PHP 8.4.26 site, records every probe it
gets, and answers the memory-pressure shapes with a PHP-style fatal error so
a scanner believes it found something worth a second request.

```
./php2shell_decoy.py --port 8080 --log decoy.jsonl
./php2shell_decoy.py --port 8080 --log decoy.jsonl --tarpit 3
```

It never executes PHP and never touches the filesystem beyond the log.
Recorded per request: time, peer, method, path, User-Agent, Content-Type,
body length, body SHA-256, the first 4 KiB base64-encoded, and marker hits.

## Markers

| Marker | Meaning |
|---|---|
| `upload_progress` | `PHP_SESSION_UPLOAD_PROGRESS` in the body |
| `nested_names` | four or more bracket levels in a field name |
| `empty_file_part` | `filename=""` — the cheap memory-pressure shape |
| `tool_boundary` | `shellflow`, `nuclei` or `NeoMM2026` in the multipart boundary |
| `object_injection` | `|O:<n>:"` in a filename |
| `php_in_filename` | `<?php` in a filename |
| `huge_field_name` | a single field name over 1 MiB |
| `oversize` | body at or above `--max-body` (default 8 MiB) |

Tested here on 2026-12-23: a `GET /` returns 200 with
`X-Powered-By: PHP/8.4.26`; the multipart trigger produced
`markers: ["upload_progress","nested_names","empty_file_part"]` and a 500 with
a PHP fatal body; the urlencoded 2 MB trigger produced
`markers: ["huge_field_name"]` and the same 500.

## Using it

- Point it at a port that is not your real site, and give it its own log.
- Read `decoy.jsonl` for `markers` non-empty; that is your queue.
- `--tarpit` slows replies for the low-interaction variant, at the cost of
  occupying a thread per connection.
- Bodies are truncated on purpose: a real probe can carry credentials, and
  you rarely need more than the head to classify it. The SHA-256 lets you
  match captures without storing them.

What it is not: an exploit detector. It sees the request shapes that public
tools use [9][15]; a custom client that speaks plain multipart will look
boring here and still be an attack.
