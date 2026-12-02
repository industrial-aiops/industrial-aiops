# Upstream draft — not submitted; compile and endpoint validation pending

The MVC multipart upload converts both node-set and values streams using the
MemoryStream backing-buffer capacity. Limit decoding to actual written bytes by
using ToArray at the two existing conversion sites. Add a focused authorized
multipart upload test using small Unicode JSON, and verify the stored values
exactly match the submitted content with no NUL padding.

The proposal is distinct from closed #326's URL/query-size issue. Authentication,
audit ordering, file validation and request policies remain in place. Only an
isolated stream-expression observation exists so far; the actual HTTP/storage
regression and broader upload suite must be validated on a private test instance
before this proposal is submitted or described as a confirmed server defect.
