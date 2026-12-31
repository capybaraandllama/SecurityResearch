# Rackspace Spot's own web presence — no longer in DNS

- checked: 2026-12-31, from a public network
- result: **both hostnames fail to resolve**

| Hostname | What it served | Result on 2026-12-31 |
|---|---|---|
| `spot.rackspace.com` | the product's home page and documentation | `NO DNS` |
| `status.spot.rackspace.com` | the status page that carried the wind-down notice | `NO DNS` |

`spot.rackspace.com` and `status.spot.rackspace.com` returned nothing at all: `getent hosts`
found no address and `curl` reported "Could not resolve host". Twenty-three days after the
service was switched off, the product's entire public web presence is gone — including the
status page on which Rackspace posted the notice that The Register and Data Center Dynamics
quoted at the time.

Nothing in this study is cited to those pages directly. Both were read through reporting that
quoted them, and this file records why the originals cannot be checked any more.
