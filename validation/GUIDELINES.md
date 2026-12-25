# Data collection and annotation guidelines

For priority 1 (independent data), priority 2 (native-speaker validation) and priority 4 (explanation annotation). Written for you and any helpers; adapt after a pilot.

## 1. What makes data "independent"
A message counts as independent only if **all** hold: it came from someone other than the developer and was not written by an AI assistant for this project; nobody looked at it while writing rules or tuning models; two people labelled it separately without seeing the engine's answer; it is not a copy or near-copy of any development message (`check_data.py` tests this). Messages from the same scam campaign or sender share one `campaign` id and are always split together.

## 2. Where messages can come from
Allowed: messages people donate to you with their informed consent; your own and your family's received messages (with their consent for theirs); public datasets whose licence allows research use (record the name, URL, licence and download date in `source_type`/`notes`); scam examples published by banks, telecom regulators and cyber-crime units where reuse is allowed. **Not allowed:** scraping private groups, chats or social-media accounts; anything you cannot document permission for.
Before collecting from people, check your institution's rules on human-subjects or data ethics review and follow them. Get the consent in writing (a message is enough), say what the data are for and that people may withdraw them.
Aim for variety: different banks, telecoms, wallets (eSewa, Khalti, Paytm, UPI), services, years, writing styles, and genuine messages that look alarming (real bank alerts, OTP notices, courier updates, family messages about money). Honest messages are as important as scams; false alarms are the product's biggest risk.

## 3. Anonymise before it leaves the phone
Replace names with `<NAME>`, phone numbers with `<PHONE>`, account/card/ID numbers with `<ACCOUNT>`, addresses with `<ADDRESS>`. Keep the rest of the wording exactly. Defang live scam links (`hxxp://`) only if you must; say so in `notes`. Do not collect anything you would not be comfortable seeing published.

## 4. File format (`validation/data/collected.csv`)
`id,text,campaign,source_type,language,label_1,label_2,label_final,notes`
- `id`: unique. `campaign`: same id for messages of the same scam wave or sender; a unique id if unknown. `source_type`: one of `real_received`, `public_verbatim`, `public_paraphrase`, `translation`, `constructed`, `unknown` (see the provenance section at the end; put the dataset name, URL and licence in notes as `ref:` / `licence:`).
- `language` (human label): `en`, `hi`, `ne` (Devanagari), `hinglish`, `ne-roman` (Nepali in English letters), `mixed`, `other`.
- `label_1`, `label_2`: two people, working separately: `scam`, `ok` or `unsure`. `label_final`: filled by a third person only where they disagree.
Run `python3 validation/tools/check_data.py validation/data/collected.csv --out validation/data/clean.csv`.

## 4b. Stress-test tags (honest messages that look suspicious)
A tool people rely on must not cry wolf. Deliberately collect genuine messages that contain alarming-looking content and tag them in `notes` with `stress:<category>`: `otp-safety` (real OTP messages and "never share your OTP" advice), `bank-notice` (genuine account notifications), `school-fee`, `parcel-update` (real courier messages), `payment-request` (ordinary requests for money between people or from real services), `govt-notice`. The final report gives the false-alarm rate per category. Aim for at least 30 per category you intend to claim anything about.

## 5. Labels
**scam**: a message sent to deceive the reader into giving money, secrets, access or personal data, or into doing something that benefits the sender at the reader's cost. **ok**: everything else, including real bank, telecom and courier messages, advertising, and personal messages, even if urgent. Unsure after discussion → `unsure` (dropped). Judge the *message as received*, not what you would do about it.
Pilot first: both labellers label the same 50 messages, compare, discuss the disagreements, fix these rules, then label the rest. Report kappa (the checker prints it).

## 6. Tactic definitions (for the explanation study)
Mark a tactic present only when the wording itself carries it.
| Tactic | Present when the message… |
|---|---|
| urgency (Rushing you) | sets a deadline or demands immediate action |
| threat (Threatening you) | threatens loss, blocking, arrest, fines or harm |
| authority (Claiming authority) | claims to be a bank, officer, agency or company to gain trust |
| secret (Asking for secrets) | asks for an OTP, PIN, password or card details |
| isolation (Cutting you off) | tells you to keep it secret or not to talk to others (scam-style, not safety advice such as "never share your OTP") |
| payment (Asking for money) | asks you to send money or pay a fee |
| lure (Promising a reward) | promises a prize, gift, refund or job |
| link (Pushing a link or app) | pushes you to open a link or install an app |
| newnumber (Claiming a new number) | claims to be a known person on a new number |
| mistake (Asking you to return money) | claims money was sent by mistake and asks for it back |
| invest (Promising unusual returns) | promises unusually high or guaranteed returns |
| kyc (Claiming a problem with your account) | claims a problem with your account or KYC |
| parcel (Claiming a problem with a parcel) | claims a problem with a delivery or customs |
| remote (Asking for control of your phone) | asks you to install remote-control software or share your screen |
Several tactics can be present in one message. A tactic the system does not list but you see (for tactic recall) goes in the free-text `notes` in the recall sheet so the taxonomy can be extended.

## 7. Rules for annotators and reviewers
Work alone, without seeing each other's answers or any system output (except the explanation sheet, which by design shows the quoted evidence). Do not search for the messages online. Record doubts in `notes`. Native-speaker reviewers: rate naturalness 1 (no native speaker would write this) to 5 (completely natural), say which language each message is, and mark patterns whose meaning is wrong or unnatural in `patterns_review.csv`.

## Provenance fields checked by `check_data.py` (v5.3)
`source_type` must be one of: `real_received` (needs `consent:yes` and `receipt:yes` in notes: the recipient confirmed they received it and agreed to its use), `public_verbatim`, `public_paraphrase`, `translation` (each needs `ref:<where it came from>` in notes; add `licence:<name>` when reusing a dataset), `constructed`, `unknown`. Never mark a message `real_received` without the recipient's confirmation. Text that may contain personal data blocks the file unless the row's notes say `pii-reviewed` after you have checked it. Keep `unknown` and `constructed` rows out of the sealed test unless the protocol says otherwise.

## 8. v5.5 independent tactic annotation (replaces the v1.4 scam-only instruction)
For the v1.5 study, tactic labels are required on **every sealed-test message, scam and honest**. This is necessary to measure tactic-level false alarms on genuine service notices and ordinary messages. The annotator's sheet deliberately hides `label_final`, campaign, provenance and all detector output.

Run `python validation/tools/make_tactic_annotation.py validation/data/test_SEALED.csv --out validation/review/tactics`. Give each annotator only their own CSV. For each message, fill `tactics_present` with semicolon-separated IDs or `none`. Judge whether the wording uses a tactic as social-engineering manipulation. Do not label a real bank warning or an OTP-safety warning as a secret request/authority tactic merely because it mentions an OTP or bank.

When `span_reviewed=yes`, provide exact, shortest complete quotes as `tactic=quote`, separated by ` || `; use `none` if no tactic applies. When `span_reviewed=no`, leave the span field blank. The default stratified span sample covers 25% of all rows (minimum 150 where available), sampled by language only and independently of scam/ok labels. Both annotators independently mark the same selected rows.

Merge with `merge_tactic_annotations.py`. Exact matches are auto-merged; disagreements go to a third adjudicator in `tactic_adjudication.csv`. The completed output must be `validation/data/test_tactics.csv` and must pass `validate_tactic_annotations.py` before `freeze.py`. The freeze tool refuses to run without this file. Never give annotators `span_sampling_KEY_DO_NOT_SEND.csv`.
