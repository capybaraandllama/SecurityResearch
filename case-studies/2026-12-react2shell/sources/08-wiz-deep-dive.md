# 08 — Wiz: React2Shell technical deep-dive and in-the-wild exploitation

- URL: https://wiz.io/blog/nextjs-cve-2025-55182-react2shell-deep-dive
- Publisher: Wiz Research
- Published: December 2025
- Retrieved: 2026-12-28
- Role: the fileless backdoor, the non-Next.js exposure, and the PoC breakdown.

## Passages used

> One of the more sophisticated technique we have observed involves "monkey patching" the Node.js runtime to implant a persistent backdoor directly into the memory of the application server.

> Instead of running a one-off command or dropping a malicious file to disk, this payload dynamically imports core modules (node:http, node:url) and overrides the http.Server.prototype.emit method. This effectively hooks into every incoming HTTP request at the lowest level of the Node.js stack, bypassing Next.js routing entirely.

> The payload functions as a "magic path" webshell. It passively monitors traffic until it detects a specific, URL path (/favicon.login.ico). When triggered, it executes commands provided via query parameters; otherwise, it passes traffic normally to the application, making it nearly invisible to standard log analysis.

Post-exploitation description, in the post's own terms: walks /root and /home/*, targets .ssh, .aws, .kube, .config/gcloud and crypto wallets, collects env/OS/interfaces/`ps aux`/`netstat -anpt`, bundles them and uploads over HTTP POST using curl, wget or python.

On scope beyond Next.js, quoting the post's example of a manual RSC server:

```js
import { decodeReply } from 'react-server-dom-webpack/server';
app.post('/my-rsc-endpoint', async (req, res) => {
  const args = await decodeReply(req.body);
});
```

PoC breakdown as the post gives it — `'0': '$1'`, a fake chunk with `'status':'resolved_model'`, `'then':'$2:then'`, and a response object whose `_prefix` is `console.log(7*7+1)//` and whose `_formData.get` is `'$3:constructor:constructor'`:

> An array's constructor is Array. Array.constructor is the native Function() constructor. This Function() constructor is the primary RCE gadget, as it behaves similarly to eval(), creating a callable function from a string of JavaScript.

## Why it matters for the case study

§4.2 and §4.3's gadget table follow this analysis. The `/favicon.login.ico` magic path is used as the triage script's backdoor-path rule and as the example of detection blindness in §7; the manual-decoder snippet is why the case study says the bug is not Next.js-specific.
