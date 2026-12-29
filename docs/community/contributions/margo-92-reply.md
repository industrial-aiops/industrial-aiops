# Reply draft — do not post before weekend review

Thanks, Viresh. The scenario is a concurrent poll during replacement, rather than
the normal sequential rebuild:

1. A device already has bundle version 5.
2. WFM begins replacing it with version 6. The original path deletes the stored
   row before the replacement is written.
3. A concurrent `ShouldReplaceBundle` poll sees NotFound and initializes version 1.

`TestBundleReplacementNeverAppearsMissingToPoller` gates that exact write and calls
the real poller. With a single Upsert, the poller should continue seeing version 5
until 6 commits. This deterministic fixture uses MemoryStateProvider, not a running
device or Redis. The device's rollback guard remains unchanged; the locking scope
is one WFM process. I will attach the original/fixed receipts after rerunning the
pinned review workflow.
