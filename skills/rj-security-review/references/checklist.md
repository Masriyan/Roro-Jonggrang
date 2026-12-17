# Security review checklist

Mark each line: finding, clean (cases tried) or not covered.

## Identity and sessions
- Sign-in, reset and registration do not reveal whether an account exists, by text, status or timing
- Slow password hash with the current cost; second factor cannot be replayed; recovery codes are single use and stored hashed
- Session ID renewed at sign-in; sessions revoked on password, role or membership change
- Cookies: HttpOnly, Secure, SameSite
- Recent sign-in required for sensitive actions, checked again inside the transaction

## Access control
- Each object read and write checks ownership, as user A against user B's ID
- Lists, search, statistics, exports, caches and notifications respect the same rule
- Role rules enforced on the server; direct URL tried for every admin page
- Feature switch off means the endpoint refuses

## Input and output
- Database: values bound; names of columns and sort orders from an allowlist
- HTML: escaped for the context (text, attribute, script, URL)
- Arrays, nesting, oversized values and broken Unicode give a clean 4xx, not a 500
- Commands, templates, deserialisation, XML entities, spreadsheet formulas
- Uploads: type by content, size, count, archive expansion, name, storage outside the web root

## Outbound requests
- Private, loopback, link-local, metadata, carrier-grade NAT, mapped IPv6, NAT64 and 6to4 forms blocked
- Address pinned between check and connection; every redirect hop validated again
- Protocols and ports limited, in production configuration as well
- Certificate checks stay on when the CA bundle is missing: the request fails
- Stored credentials sent only to the endpoint they were saved for

## Requests and browser
- State changes need POST and an anti-forgery token; no state change on GET
- Redirect targets: schemes, `//`, backslashes and control characters rejected
- Host header validated before it is used in links or redirects
- Content security policy, framing and MIME headers present on real responses

## Abuse and availability
- Limits on sign-in, reset, mail, search, export and expensive jobs; IPv6 limited by prefix
- Client address taken from a header only when the peer is a known proxy
- Pattern matching, recursion and fan-out bounded

## Secrets and data
- No secrets in repository, history, archive, client code, logs, errors or exports
- Configuration has no working default secret; missing secret stops the feature
- Data directories, logs, backups and reports unreachable over the web, also when the CDN is bypassed
- Retention and deletion work, including copies

## Dependencies and pipeline
- Known vulnerabilities checked for installed versions, then for reachability
- Lockfile used; install scripts and third-party actions reviewed and pinned
- Build tokens have the least permission needed

## AI features, when present
- Text from users, pages and documents is treated as data, never as instructions
- Scope and permission enforced by code outside the model
- Private data is not sent to a model provider without a decision by the owner
- Model output is escaped and validated; a model opinion is labelled and never counted as verification
