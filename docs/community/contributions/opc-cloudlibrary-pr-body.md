Multipart uploads decode the full `MemoryStream` capacity via `GetBuffer()`. A short values JSON part therefore includes trailing NUL bytes, and the PostgreSQL-backed storage rejects an otherwise valid upload (`22021: invalid byte sequence for encoding UTF8: 0x00`). The nodeset XML path has the same capacity/length error.

Decode the written bytes with `ToArray()` for both parts. Add an integration regression using the existing authorized test client, the real multipart endpoint and a unique synthetic namespace. Verify exact Unicode JSON round-trip and absence of NUL characters; delete only that test’s accepted upload.

Validated on current main `5df6c0c`, SDK 11.0.101 / net11.0 and an isolated disposable PostgreSQL 16 fixture (no public service uploads):
- Unmodified controller + final regression: 99 passed, 1 failed; new multipart case reproduces PostgreSQL 22021.
- Candidate controller + same final tests: 100 passed, 0 failed, 0 skipped (`CloudLibClient.Tests`).
- `dotnet restore` completed with dependency auditing enabled; no audit suppression, authentication or request-limit changes.

Reproduction: set the existing `CLOUDLIB_TEST_CONNECTIONSTRING` to a disposable test database, then run `dotnet test --project Tests/CloudLibClientTests/CloudLibClient.Tests.csproj --configuration Release` using the repository toolchain. Existing project fixtures also write their test namespaces; do not point this at shared production data.
