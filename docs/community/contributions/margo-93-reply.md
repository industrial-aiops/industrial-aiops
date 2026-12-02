# Reply draft — complete receipts before posting

Thanks for checking. The intended case uses the same application ID and
`metadata.name`, but two distinct descriptor versions and OCI manifest digests.
The reviewed EasyCLI generator always selects `tag: latest`, so I am preparing
separate laboratory repository aliases whose latest tags resolve to the two
unchanged signed packages. That avoids accidentally importing the same version twice.

The review pack records resolved digests and exact EasyCLI arguments, then requires
separate authoritative package IDs/states and sanitized NBI receipts for original
versus candidate WFM. CLI completion alone is not onboarding acceptance. I will
share those lab receipts once the environment is available. The incomplete-package
409/no-restart case remains independent of the displayName conversion decision.
