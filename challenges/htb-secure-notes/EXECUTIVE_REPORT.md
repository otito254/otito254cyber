# Secure Notes :  Executive Report

## Summary
The Secure Notes web application contains a critical access-control bypass. An unauthenticated attacker can retrieve the application flag by abusing an unfiltered MongoDB update operation to perform JavaScript prototype pollution, which spoofs the client's network address and tricks the server into treating an external request as local.

## Risk rating
- **Severity:** Critical
- **Authentication required:** None
- **User interaction required:** None
- **Impact:** Full disclosure of the application flag (and potentially any other localhost-restricted internal endpoint).

## Root cause
`POST /update` calls `Note.findByIdAndUpdate(noteId, req.body)` with the entire, unsanitised request body as the MongoDB update document. This permits injection of update operators such as `$rename`. Renaming document fields into `__proto__._peername.*` causes Mongoose to assign `Object.prototype._peername`, polluting the global prototype.

Node's `Socket.remoteAddress` getter lazily resolves the peer address only when `_peername` is absent. The polluted prototype supplies a truthy `_peername = { address: "127.0.0.1" }`, so the real socket lookup is skipped and `req.connection.remoteAddress` evaluates to `127.0.0.1`.

The `GET /flag` endpoint gates the flag solely on that address being localhost, so the forged address grants access.

## Remediation
1. Never pass user-controlled input directly into a MongoDB update operator. Use an explicit, whitelisted field set (e.g. `{ $set: { title, content } }`).
2. Validate/sanitise the update payload and reject keys containing `__proto__`, `constructor`, or prototype-related paths.
3. Do not base access-control decisions on `req.connection.remoteAddress` alone; use proper authentication/authorisation, and if IP-based gating is required, validate through a trusted proxy with `trust proxy` and `X-Forwarded-For` handling rather than the raw socket address.
4. Enable Mongoose strict mode and consider object-key sanitisation to prevent prototype pollution.

## Verification
- `/flag` returns `403 Access denied` from an unauthenticated external client (baseline).
- After the `$rename` pollution, `/flag` returns `HTB{m0ng00s3_pr0t0typ3_p0llus10n_c0mb1n3d_w1th_1nt3rn4l_n0d3_g4dg3ts!}` with `200 OK`.
