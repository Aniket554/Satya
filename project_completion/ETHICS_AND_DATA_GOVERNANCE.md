# Ethics and data governance status

**Current status: PENDING.** No approval, exemption, or “not human-subjects research” determination is asserted in this package.

## Planned phase

The current phase is restricted to existing public datasets whose terms permit the intended research use. The project does not plan to collect private SMS messages, contact alleged senders, or recruit human annotators in this phase. Existing public posts may still include usernames, phone numbers, URLs, names, or contextual identifiers. The project will minimise retained information, redact where appropriate and permitted, and avoid publishing raw records unless rights and privacy review explicitly allow it.

## Request to institution

The author should ask the authorised institutional office to determine:
1. Whether analysis of existing public datasets is within institutional human-subjects research policy.
2. Whether any ethics review, exemption, or formal “not required” determination is needed.
3. Whether additional data-protection, copyright, or information-security review is required.
4. Whether the planned redaction, storage, access, retention and release procedure is appropriate.
5. Whether the use of public online reports that may mention real people requires additional steps.

The office's written answer and any conditions should be preserved. Do not independently self-classify the study as exempt or not required.

## Data handling rules
- Keep an immutable copy of each source archive and record a SHA-256 hash.
- Store raw downloads in a restricted local folder; avoid sending unredacted messages to annotators or public repositories.
- Use only fields needed for analysis.
- Remove or mask phone numbers, email addresses, personal names, addresses, account references and live URLs from public examples unless there is a clear lawful basis and source permission.
- Keep a separate mapping between source record identifiers and analysis IDs if required for takedown/withdrawal requests.
- Document retention period and deletion process after institutional advice.
- Do not scrape private groups, accounts or conversations.
