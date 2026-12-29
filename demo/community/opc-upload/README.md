# UA Cloud Library multipart stream-length candidate

Development draft against `OPCFoundation/UA-CloudLibrary`
`327821e8859c5131b85de55f801f8eb4b0eba68f`. No tests/builds/HTTP requests are run
by preparing this pack. Do not submit an upstream defect report until the private
service reproduction succeeds.

Old issue #326 is closed and its request-body/large-value tests already exist.
This candidate instead targets the MVC multipart web upload, where both stream
conversions read `GetBuffer()` capacity rather than the written length. The proposed
patch uses `ToArray()` at those two existing call sites, preserving auth, audit,
request/size policies, validation and storage ordering.

The patch also adds `MultipartValuesContainNoUnusedBufferCapacity` to the existing
`UploadWithValues` integration test class. It sends small Unicode JSON through the
actual authorized multipart endpoint, uses a unique synthetic model URI, checks
stored values through the existing storage helper, and cleans its own namespace.
No public server, authentication bypass, certificate suppression or database wipe
is part of the candidate.

Artifacts:

- `docs/community/contributions/opc-cloudlibrary-multipart-buffer.patch`
- Adjacent metadata JSON with exact commit/source hashes and pending gates.
- `docs/evidence/community/2026-12-02/opc-stream-*`: historical expression-only probe.

The expression probe found capacity padding; its XML parser accepted the padded
XML and its JSON parser rejected padded JSON. This does not establish that the
complete web upload or storage path fails. That distinction must remain explicit.

## Weekend application and validation

1. Use a clean upstream checkout at the pinned commit. Inspect current upstream
   work first; do not duplicate an existing fix. Preserve original source/license.
2. Provision a **dedicated private test database and local service**. Explicitly set
   `CLOUDLIB_TEST_CONNECTIONSTRING` to that disposable database using a protected
   local environment. Never point integration fixtures at a shared/public database.
3. Apply the patch, compile the real test project, and run the new multipart test
   plus existing `UploadValuesRequestTests` and `UploadWithValues` tests using the
   project's configured test runner. Record SDK/runtime and database versions.
4. Demonstrate original versus fixed stored-value bytes/lengths. If the original
   endpoint does not reproduce a failure, retain that finding and reconsider the
   patch rather than claiming the isolated expression proved a server bug.
5. Review request authorization/audit records and cleanup outcomes. A failed
   upload can leave partial lab state; preserve it for diagnosis and dispose of
   the dedicated fixture database through the lab's normal lifecycle afterward.
6. Only after review, submit the small patch and focused reproduction. PR text is
   drafted separately and contains no invented passing test result.
