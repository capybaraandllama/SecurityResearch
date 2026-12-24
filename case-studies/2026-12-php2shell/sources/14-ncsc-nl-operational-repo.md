# NCSC-NL/php2shell: operational information on the 2026 php2shell vulnerabilities

- URL: https://github.com/NCSC-NL/php2shell
- Publisher: NCSC-NL
- Published: 2026-12-01 (software list status)
- Retrieved: 2026-12-23
- Snapshot note: README text only; the repository's SPDX inventory and detection files are not mirrored here.

---

# NCSC-NL/php2shell
URL: https://github.com/NCSC-NL/php2shell/

# NCSC-NL/php2shell

Operational information regarding the 2026 php2shell vulnerabilities 

- Stars: 383
- Forks: 113
- Watchers: 383
- Open issues: 0
- License: European Union Public License 1.2
- Default branch: main
- Created: 2026-10-21T10:21:40Z

## Languages

- Python
- Shell

## Top Contributors

- NCSC-NL-Sebastiaan (114 contributions)
- NCSC-NL-DFIR (42 contributions)
- NCSC-NL-Dennis (17 contributions)
- NCSC-NL-Graham (16 contributions)
- NCSC-NL-Danny (7 contributions)
- 0xG00s (6 contributions)
- dvershinin (5 contributions)
- lunar-me (3 contributions)
- jordikroon (2 contributions)
- ralph-tice (2 contributions)

---

## README

# php2shell vulnerabilities (CVE-2026-109618, CVE-2026-109619)

Operational information: 28 October 2026 16:46 CET 
Software list last status update: 1 December 2026 08:42 CET 
## TLP:CLEAR

This repository contains operational information regarding the critical PHP vulnerabilities tracked by CERT-EU as CVE-2026-109618 and CVE-2026-109619.

PHP is a widely used open-source server-side scripting language, so these vulnerabilities may affect a broad range of internet-facing web applications and products that embed or depend on PHP.

## Current status

 
This repository tracks **980 products**, including **211 vulnerable** and **222 fixed**.
 

On 21 October 2026, PHP published fixed releases for CVE-2026-109618 and CVE-2026-109619: PHP 8.5.12, 8.4.27, 8.3.36 and 8.2.35. PHP states that both vulnerabilities can allow unauthenticated remote code execution and that all PHP installations serving web requests are at risk, including PHP-FPM, Apache with mod_php, php-cgi, FrankenPHP and LiteSpeed. PHP considers the risk highest for mod_php, where an unauthenticated request can trigger exploitation before application code runs.

PHP describes CVE-2026-109618 as remote code execution via out-of-memory corruption during request cleanup, and CVE-2026-109619 as remote code execution via stale request-owned global state reused by a later request on the same worker. PHP 8.1 and older are no longer supported by the PHP project; distributions and LTS vendors may provide backported packages, and PHP has published minimal source backports for PHP 7.4, 8.0 and 8.1.

On 23 October 2026, PHP published an informational advisory suggesting `session.upload_progress.enabled=0` until the next regular bugfix release to fully protect from an unlikely RCE vector (CVE-2026-115560). PHP will publish a full advisory with the next release; this repository does not track CVE-2026-115560 separately in the software list.

The impact is not limited to websites: PHP is also embedded in appliances, network devices, management interfaces and other vendor products where administrators may not be able to update PHP directly.

## Recommended actions

- Identify PHP-based applications and their runtime versions, with priority on internet-facing systems and web-serving SAPIs.
- Update to PHP 8.5.12, 8.4.27, 8.3.36 or 8.2.35, or apply vendor-provided backported packages.
- After updating, keep `session.upload_progress.enabled=0` until the next regular PHP bugfix release (PHP informational advisory of 23 October 2026, CVE-2026-115560), unless your application needs the feature and never changes `session.serialize_handler` at runtime.
- Check third-party images, appliances and embedded runtimes separately; for products that bundle PHP, apply vendor updates as soon as they become available.
- If immediate patching is not possible, follow PHP's temporary mitigations, including disabling `session.upload_progress`, restarting workers, and reviewing the official `memory_limit`, `post_max_size` and PHP 8.5 `fatal_error_backtraces` guidance. PHP states that these measures are not complete fixes.
- Monitor vendor advisories, internet-facing logs, and public exploit activity.

For additional information see:

- CERT-EU Security Advisory 2026-018
- PHP security advisory: Critical remote code execution vulnerabilities, update now
- PHP informational advisory: Session upload progress (23 October 2026)
- List of advisories from other EU national CSIRT's
- PHP2shell observations in the wild (TU Delft)

## Repository contents

| Directory | Purpose |
| --- | --- |
| detection_mitigation | Contains detection and mitigation material for the vulnerabilities. |
| software | Contains inventory lists of software products with a PHP dependency potentially affected by the vulnerabilities. |
| tools | Contains tools for using/generating files within this repo |
| Community contributions | Community tools, tips, guides, and reference resources. |

The repository is being updated as the situation develops. Check back for updates.

## Software inventory statistics

 

Statistics as of **2026-12-01 (UTC)**, from the current SPDX inventory.

| Products tracked | Fixed | Vulnerable | Under investigation | Runtime-dependent | Not affected | Unassessed / unknown |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 980 | 222 | 211 | 92 | 240 | 214 | 1 |

Product status on the last 3 inventory update days

Counts by update day and per-CVE statistics (JSON) | Software list

 

## Latest software status updates

| Date and time | Supplier | Product | Version (see Status) | Status CVE-2026-109618 / CVE-2026-109619 | Links |
|:------------------------|:---------|:--------|:--------------------:|:----------------------:|------:|
|2026-12-01 08:42:23 +0100|EspoCRM project|EspoCRM official Docker images (PHP security rebuilds)|Rebuilt espocrm:10.0.10; espocrm/espocrm:10.0.10 and :9.3.10, announced 2026-10-22|Fix|source|
|2026-12-01 08:42:23 +0100|EspoCRM project|EspoCRM SaaS hosted service (patched PHP rollout)|Vendor-confirmed PHP patch rollout after the 2026-10-21 release|Fix|source|
|2026-12-01 08:42:23 +0100|WoltLab GmbH|WoltLab Cloud hosted service (patched PHP rollout)|PHP security rollout completed; official confirmation 2026-10-23|Fix|source|
|2026-12-01 08:42:23 +0100|XenForo Ltd|XenForo Cloud hosted service (patched PHP rollout)|PHP 8.3.36 rollout confirmed 2026-10-21|Fix|source 1 source 2|
|2026-11-19 22:15:28 +0100|Red Hat|Red Hat Enterprise Linux 9 php:8.4 module|php-8.4.27-1.module+el9.9.0+25112+f4f032cf (RHSA-2026:97880)|Fix|source|

See the full software status update history.

## Contributions welcome

If you have any additional information to share relevant to these PHP vulnerabilities, feel free to open a Pull request. New to this? Read how to contribute in GitHub's documentation.

For updates to the software list: our strong preference is to receive edits in the SPDX source files in `software/spdx/`. The Markdown list pages are generated automatically from those files. In case this proves too difficult: don't worry. We'll attempt to backport edits in the .md files to the SPDX source files, but without any guarantees. 

For a list of other contributions made by our community, see Community contributions.
