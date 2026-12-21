# Weekly Plan Versions

The plain approval service decides whether a validated weekly plan proposal
can become a version. It returns the next version number or the ID of the
version created by an earlier approval. It performs no writes.

## Approval rules

- Approval requires an explicit boolean confirmation.
- A pending proposal records its base version, the digest of its source inputs,
  and the digest of its validated plan content. The current source digest and
  active version must match the proposal before a new version can be created.
- The first version is numbered 1. Each replacement uses the active version's
  number plus 1. The previous version remains in history.
- Retrying an approved proposal returns its original version, including after
  that version has been superseded. An inconsistent or foreign version fails.

## Persistence boundary

The future storage transaction must resolve ownership from the session, lock
the owner's profile and current plan, and recompute the source digest from
current validated inputs and policy versions. It must verify the stored plan
content against its digest and revalidate the content before calling the
approval service. These digests are computed by the server from a defined
canonical representation. Browser supplied digests cannot establish trust.

The transaction must create the version and mark the proposal approved
atomically, with unique owner/version and proposal constraints and a partial
unique index for one active version per owner. A superseded version remains
readable. Concurrent approvals must use the same lock order. No plan may be
deactivated without a replacement under the current numbering contract.

The service currently has no storage or API. Exercise suitability, dosage,
food composition, and allergy checks still require reviewed evidence before
weekly plan content can be generated or approved.
