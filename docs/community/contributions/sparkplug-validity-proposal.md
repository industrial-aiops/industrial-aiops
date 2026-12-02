# Proposal draft — not submitted

A small diagnostic example could demonstrate why a cached value is not necessarily
a usable current observation: historical replay must not refresh live expiry,
parent NDEATH invalidates child observations, and rebirth must not silently revive
removed metrics. The proposed example reports observed/readable/refused states
without labelling a missing observation as equipment failure.

The current development uses synthetic protobufs with a controlled monotonic clock
and the existing iaiops engine. Before proposing it upstream I will compare its
cases with the maintained Tahu examples and an independent encoder/broker run.
It is not a TCK, a certification claim or a replacement client. Would a standalone,
evidence-oriented diagnostic example be useful to the community?
