# Changelog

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

See [timeout semantics](docs/timeouts.md) for defaults and error stage definitions.

## 0.2.2

- Protocol-aware Host and Cookie handling, ordered headers and Chrome 150/152 profiles.
- Improved validation, native CI and bounded response decoding.
- Bundles engine `bfa312493c7fc8f5843444757aa627b91fe2c561`, ABI 1.

See the [full changelog](docs/changelog.md) for release details and earlier versions.
