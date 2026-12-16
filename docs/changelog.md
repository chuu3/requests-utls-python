# Full changelog

## 0.3.3 — 2026-12-16

- `Profile.from_peet()` uses Chrome's four GREASE ECH payload sizes even
  with older ABI 1 engines. Existing native profiles keep their configured sizes.

- Import structured tls.peet.ws outer ECH and trust anchor lists alongside
  legacy hex payloads. Trust anchors still require `allow_opaque=True`.

- Bundle Go engine v0.3.3 (`9d47c053d0bf5ec05ecdf9c04811338379f6049a`)
  built with Go 1.27.5, x/net v0.65.0 and updated compression dependencies.
  Native ABI remains 1.

## 0.3.2 — 2026-10-09

- Use the engine with x/net v0.60.0 HTTP/2 security fixes and Go 1.27.2. H2
  responses omit unsafe framing headers while preserving normal duplicates.

- Anonymize source identifiers in archived profile acceptance reports.

- Add `max_connection_age` and `connection_age_jitter` to Session and AsyncSession,
  with finite/range validation and native millisecond mapping.
- Disabled by default; retains Session state and TLS resumption.
- Restore H2 idle cleanup after response bodies and canceled reservations finish.
- Bundle engine `c2505382021bfcd62bc1685080610d28bd87bde3`; native ABI remains 1.

## 0.3.1 — 2026-10-02

- Fix proxy CONNECT failures being classified as invalid responses when a socket
  deadline fires before the context timer. They now consistently raise Timeout
  with stage `proxy_connect`; raw proxy response text remains suppressed.
- Fetch the public Go engine without a deploy key, including in fork PR checks.
- Bundle engine `8fee11c9e4579426ae059e6d92825972aeba11bb` with clarified third-party notices.
- No public API, TLS profile or timeout-default changes. Native ABI remains 1.

## 0.3.0 — 2026-10-02

- Add `connect_timeout`, `proxy_connect_timeout`, `tls_handshake_timeout`,
  `response_header_timeout` and `body_timeout` to Session and AsyncSession.
- Expose `stage` and `elapsed_ms` on request errors; consistently classify socket
  deadline failures as Timeout and isolate HTTP/2 header/body timeouts per stream.
- Connection setup now uses separate 10-second connect, proxy CONNECT and TLS
  budgets instead of one combined budget. The existing total request timeout
  still bounds all phases; `timeout=None` does not disable these phase defaults.
  Header/body phase limits remain disabled by default.
- Bundle engine `2d2ffad802b09954d88a946c93689cc55e1eb4d0`, with x/net v0.59.0,
  updated compression libraries and unchanged ABI 1.
- Batch ordinary dependency updates monthly, refresh pinned CI actions and
  simplify documentation. Redirects and Cookie state remain caller-owned.

See [timeout semantics](timeouts.md) for defaults and error stage definitions.

## 0.2.2 — 2026-09-07

- Normalize request headers in Go after actual protocol selection: HTTP/2 maps
  Host to `:authority`, removes connection-specific and Connection-nominated
  fields, and retains only `TE: trailers`. Other legal duplicates keep their
  ordering. HTTP/1.1 preserves allowed fields and sends Host first unless the
  request's order explicitly places it. Generic validation and unsupported
  HTTP/1.1 framing/upgrade checks remain enforced.
- Bundle Chrome 150 and 152 from a single maintained engine profile index;
  validate every declared profile and its hash while retaining legacy ABI 1
  artifact compatibility. Both profiles can be loaded offline with Profile.builtin.
- Combine multiple Cookie fields with `; ` only after actual HTTP/1.1 selection,
  retaining the first ordered occurrence's spelling and position. HTTP/2 keeps
  separate Cookie fields. Ordering refers to occurrences before combining.
- Normalize malformed headers, proxy authentication, excessive timeouts and
  invalid request encoding inputs to InvalidRequestError. Add regressions for
  asynchronous lifecycle and certificate trust through H1/H2 CONNECT routes.
- Handle generated H1 field ordering after ALPN when the peer selects H2.
- Run Linux native integration tests on pushes and pull requests using the exact
  engine lock, alongside the Python 3.11–3.14 unit matrix. Include validation and
  async lifecycle tests in the unit job; public engine checkouts need no secret.
- Document contributions, compatibility and source tags, confidential security
  reporting, and Charles proxy/certificate behavior. Retain historical evidence
  and record the published 0.2.1 wheel checks separately.
- Bound automatic response decoding to four non-identity layers in the updated
  engine, while retaining limits on encoded, intermediate and final body bytes.

This release bundles Go engine `bfa312493c7fc8f5843444757aa627b91fe2c561`
and retains ABI version 1. Protocol normalization is implemented in Go; the
Python request API remains unchanged.

## 0.2.1

- Calculate request Content-Length from the final body bytes for HTTP/1.1 and
  HTTP/2, replacing a supplied value while preserving its position and HTTP/1.1
  field name spelling. Multiple Content-Length fields remain invalid.
- Include automatically generated Content-Length in request-level
  `headers_order`, even when absent from the supplied headers. Nonempty bodies
  and POST/PUT/PATCH requests receive a length, including zero for empty bodies.
- Verify ordering among repeated cookie fields, connection reuse, and concurrent
  requests without modifying caller headers or Session defaults. HTTP/1.1 keeps
  persistent connections by default without injecting a Connection header;
  explicitly supplied Connection fields follow `headers_order`.

This release bundles the updated engine and retains ABI version 1.

## 0.2.0

- Decode gzip, zlib/raw deflate, Brotli and Zstandard responses by default in the
  native engine, including stacked codings. Limits cover encoded, decoded and
  intermediate bytes. `decode_content=False` returns original bytes;
  `Response.decoded` identifies decoded bodies without replacing wire headers.
- Expose independent immutable `Response.cookies`, including attributes and
  same-name cookies with different domains or paths. Responses never mutate a
  shared Session cookie jar.
- Add `random_ja3=False` and `force_http1=False`. Extension shuffling applies to
  new connections; open connections retain their original handshake.
- Support HTTP/1.1 with automatic ALPN fallback, ordered duplicate fields,
  original field name spelling, authenticated CONNECT, concurrent pooling and
  TLS ticket resumption. Request-level header order remains isolated.
- Expand Peet import with the IANA cipher registry, numeric cipher IDs,
  additional typed and explicitly opted-in static extensions, HTTP/1 captures,
  preserved repeated signatures, and corrections for historical Peet Ed448
  labels and padding length units. Algorithm advertisement does not implement
  cryptography missing from uTLS; profile limitations remain explicit.
- Add the [bulk profile acceptance command](../docs/profile-acceptance.md), which
  checks cold handshakes, complete TLS fingerprints and stable extension data.
  Captured PSK state is excluded; contradictory legacy JA4 values remain failed
  comparisons with a documented cause.

Existing sessions must use the updated bundled engine. This release retains ABI
version 1 and adds JSON configuration/response fields that old engines reject.

## 0.1.0

Initial public platform wheels with the concurrent Go engine, HTTP/2 duplicate
headers, explicit authenticated proxies, immutable profiles and TLS resumption.
