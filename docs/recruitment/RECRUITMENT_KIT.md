# Satya annotator recruitment kit (v1.0)

Internal. Sections 5 to 7 are the annotator-facing parts; send those and the consent form, never this whole file. Nothing here states a budget, an ethics approval or a named partner: fill the bracketed fields yourself.

## 1. Team structure
| Role | Who | Notes |
|---|---|---|
| Annotator A, Annotator B | two independent fluent speakers per language variety | label the same messages blind, never discuss labels |
| Adjudicator | a third person per variety, not the developer if avoidable | sees only disagreements; reasons recorded in a separate column |
| Native-language reviewer | a Nepali speaker (and a Hindi speaker for Devanagari rules) | reviews language, context and the detection patterns |
Varieties: English, Hindi, Nepali (Devanagari), Romanised Nepali, Hinglish. Hindi and Hinglish are different tasks: Hinglish needs someone fluent in natural Hindi-English code-switching. One person may cover two varieties only if the fluency form and the screening test support it, and the paper says so.

## 2. Where to look (leads to check, not confirmed sources)
University language or linguistics departments and NLP labs in Nepal and India (for example Kathmandu University's language-processing group, Tribhuvan University's linguistics department); academic participant platforms with language filters (Prolific); freelance marketplaces for a paid qualification pilot (Upwork); language-service vendors. Whether any of these has suitable people, accepts research tasks or permits this use is **unchecked**: read each one's terms, and check what your own institution requires before paying or recruiting anyone. Start with a pilot: two Romanised Nepali and two Hindi annotators and one adjudicator, 30 to 50 messages, before recruiting more.

## 3. Workflow
1. Send the invitation (section 5) and the fluency form (section 6).
2. Screening: send `screening_blind.xlsx/csv` (never the key). Score with `score_screening.py --languages ...`; default bar 90% agreement with the reference on the candidate's language rows, but read every miss: the reference labels are the developer's and the Romanised Nepali and Hinglish sets are small.
3. Consent: the candidate signs the annotator guide and consent (`Annotator_Guide_and_Consent.docx`).
4. Pilot labelling on 30 to 50 messages; kappa before adjudication (`merge_labels.py` / `score_annotator2.py`). Kappa below 0.60: fix the instructions first.
5. Scale up only after the pilot.
6. Adjudication by the third person; originals never overwritten.
Never recruit people to write scam messages and then count them as received messages; constructed messages stay `constructed`.

## 4. Payment and ethics fields to fill
Rate or compensation: [decide]. Payment method: [decide]. Data-handling and storage location: [decide]. Institutional ethics decision: [state it or "not yet sought"; do not claim approval]. Withdrawal: candidates may stop at any time; offer a skip option for distressing messages.

## 5. Invitation message (annotator-facing)
Subject: Seeking native-language annotators for a research project on scam messages

Hello,

I am an independent researcher working on Satya, a project on explaining scam and social-engineering messages in South Asian languages. I am looking for fluent speakers to label short text messages as scam, ok or unsure. The varieties are English, Hindi, Nepali, Romanised Nepali (Nepali in English letters) and Hindi-English mixed text.

You need: fluent or native-level reading of the language you choose, familiarity with everyday messages (bank, wallet, courier, family chat), and willingness to work alone and keep the material confidential. Before starting there is a short qualification sheet, a consent form and written instructions. Compensation, data handling and your right to withdraw will be explained before you begin: [fill in].

If interested, please reply with your language(s), any experience with annotation or linguistics, and your availability.

Thank you,
[Name]

## 6. Language and experience form (candidate fills in)
1. Name or code: ______  Contact: ______
2. Variety you can label (tick all): English / Hindi / Nepali (Devanagari) / Romanised Nepali / Hinglish
3. For each: first language? years reading it daily? where you grew up or live?
4. Do you read Romanised Nepali or Hinglish in everyday chats (WhatsApp, Messenger)? How often?
5. Any experience with annotation, translation, linguistics or fraud awareness?
6. Hours you can give per week and until when?
7. Do you agree to label alone, keep the data confidential and not search for original messages?

## 7. Screening test instructions (candidate-facing)
Label every row in **your language(s) only** as `scam`, `ok` or `unsure`, using only the text. Do not search for the messages, ask anyone, or use a translator that uploads them. The sheet is a qualification exercise, not research data; messages may be public alerts, translations or invented examples. Return the file privately to [contact].

## 8. Scoring and adjudication (internal)
`python validation/tools/score_screening.py RETURNED.csv --key screening_KEY_do_not_send.csv --languages "Romanised Nepali"` (several languages allowed). Record per candidate: screening rate, misses reviewed, decision, date. Adjudicators follow `docs/ANNOTATION_PROTOCOL.md`: see only disagreements, record the reason separately, never overwrite A and B, and disclose who adjudicated.

## 9. Tracking log
Use `recruitment_log.csv`: candidate code, variety, role, form received, screening rate, consent signed, pilot batch, kappa with partner, notes. Keep names out of any public file.
