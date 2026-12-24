# <CVE id> — <short title> (<product>)

**Course case study — 4th year undergraduate security module**
Module fit: <web security | host internals | network> · Lab time: <n> hours
Last research pass: <date>

---

## 1. At a glance

| | |
|---|---|
| Name | |
| CVE | |
| Component | |
| Reachable through | |
| Class | |
| CVSS | |
| Auth required | |
| Fixed | |
| Exploited in the wild | |
| Discoverer | |
| Related | |

One paragraph: what the vulnerability is, who it affects, and the single
sentence a student should remember.

---

## 2. Why this case is worth teaching

3–5 numbered reasons that tie the incident to the module's learning
objectives. Be specific: "it separates X from Y" beats "it is interesting".

---

## 3. Background

Only what a student needs to read the exploit. Component architecture,
relevant defaults, the configuration knob that matters, and the prior bugs
that set the precedent. Diagrams over prose where possible.

---

## 4. How the vulnerability works

Walk the chain. For each gadget: what the code does, what the check assumes,
how the assumption breaks, and a minimal code excerpt from the vendor or
researcher's own analysis (attributed).

### 4.x Exploit anatomy

| Fragment | Job it does | Component confused |
|---|---|---|

Include the canonical request/response, then a second subsection on the
failure modes that look like success (e.g. 500 on the wire).

---

## 5. Timeline

| Date | Event |
|---|---|

Discovery → disclosure → patch → first exploitation → follow-on activity.
Include the delta between patch and exploitation; that number is the lesson.

---

## 6. Impact and real-world telemetry

Who was hit, at what scale, with what follow-on (webshells, ransomware, data
theft, credential/key theft, worms). Use vendor numbers and attribute them.

### Indicators worth knowing

Command lines, file paths, process relationships, network artefacts. Quote
exactly; these are used in the detection lab.

---

## 7. Detection

Three layers (request / process / file), each with what it sees, what it
misses, and the false positives. Point at the runnable artefacts in
`lab/detection/`.

---

## 8. Mitigation

Ordered by what actually works, with the uncomfortable parts kept in: reboot
requirements, configuration hardening that removes the gadget, secrets that
survive patching, platforms with no fix left.

---

## 9. The lab

What the lab builds, what it proves, what is deliberately out of scope.
Link: `lab/LAB-GUIDE.md`. Restate the safety rules in one line.

---

## 10. Exercises

5–8 numbered tasks, each with an artefact the student hands in and a sentence
on what it demonstrates. Include at least one task that requires breaking
their own detection rule.

---

## 11. Discussion prompts

4 short seminar questions without answers. Aim for disagreement.

---

## 12. References

Primary sources first (vendor advisory, researcher write-up, national CERT),
then telemetry/analysis vendors, then public tooling. Annotate each with one
line on why it is worth reading. `references.md` holds the long version.

---

*Educational use only. Running any of this against systems you do not own or
have written permission to test is a criminal offence in most jurisdictions.*
