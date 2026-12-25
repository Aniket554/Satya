# Satya (सत्य) — explainable scam-message checker for South Asian languages

> **Research prototype.** Satya has **not** been independently evaluated. A low result does **not** mean a message is safe. If you have already paid or shared a code, contact your bank and the cyber-crime authority in your country (India: 1930 / cybercrime.gov.in; Nepal: Nepal Police Cyber Bureau).

Satya reads a message, names the manipulation tactics it finds, **highlights the exact words** behind each one, and explains them in plain language. It runs entirely in the browser, offline: nothing you paste leaves your device.

| Light | Dark (Nepali) | Phone |
|---|---|---|
| ![Desktop, light theme](docs/images/desktop-light.png) | ![Desktop, dark theme with a Nepali message](docs/images/desktop-dark-nepali.png) | ![Phone view, high-risk message](docs/images/phone-high-risk.png) |

## What it does

- **Five language varieties:** English, Hindi, Nepali (Devanagari), Romanised Nepali and Hinglish.
- **Fourteen social-engineering tactics:** urgency, threat, authority, secrecy, isolation, payment request, lure, link/app push, "new number", "sent by mistake", unusual returns, account/KYC problem, parcel problem and remote-access request.
- **Evidence you can see:** every finding points at the words in your message that triggered it.
- **Disguise-resistant:** a length-preserving clean-up undoes leetspeak, look-alike letters, zero-width characters, accents and split letters, so highlights still map onto the original text.
- **Rules decide.** A character n-gram Naive Bayes model gives an optional, clearly labelled second opinion; it never lowers a rules verdict.

## Try it

Requirements: Node.js 18+ (and Python 3.10+ for the research tools).

```bash
node build.js          # builds dist/index.html
```

Open `dist/index.html` in any browser. No server, no internet needed.

Run everything the project can do without new data:

```bash
python -m pip install numpy scipy scikit-learn openpyxl
python run_all.py      # release check, pilot scoring, deletion test, UCI benchmark, sample-size plan
```

(The UCI benchmark step needs the public dataset; see `DATA_NOT_INCLUDED.md`.)

## How it works

```
input → text clean-up → rules (14 tactics, evidence spans) → rules-led verdict → explanation
                                  └→ Naive Bayes second opinion (optional, never lowers)
```

Score ≥ 3 is **caution**, ≥ 6 is **high**. Negation and everyday-context handling avoid flagging, for example, "never share your OTP". Architecture figure: `paper/figures/architecture.png`. Tactic definitions: `docs/TAXONOMY.md`.

## What has been measured (and what has not)

| Evidence | Result | How to read it |
|---|---|---|
| Development set (180 messages written alongside the rules) | Rules F1 0.94, false-positive rate 0.01 | Coverage of messages used to write the rules; **not** generalisation |
| Two small pilots (55 scams, 45 benign; one labeller, partly unverified origin) | 28 of 55 scams flagged, 0 of 45 benign flagged | Shows weak spots: account-lock notices without urgency or payment cues, polite lures, Romanised Nepali |
| Deletion test (development data) | Removing a tactic's highlight removes the tactic in 164/164 cases; removing equal-length unrelated words: 0/164 | Highlights are causal for the rule engine; not proof people find them correct |
| UCI SMS Spam Collection (public, English, generic spam) | 49 of 747 spam and 17 of 4,827 ham flagged (recall 6.6%, false-positive rate 0.35%) | Spam is mostly promotions, which Satya does not target; **not** scam recall |
| Independent, campaign-separated evaluation | **Not run** | Needs consented real messages, two annotators, native-speaker review |

Everything above is reproducible with `python run_all.py`. Nothing here is a claim about performance on unseen real-world scams.

## Research protocol

The repository includes a pre-specified, tamper-evident protocol for the independent evaluation:

- campaign-level splits with a sealed test and SHA-256 freeze (`validation/tools/split.py`, `freeze.py`)
- two blind annotators, adjudication, Cohen's kappa; tactic and evidence-span labels on scam **and** honest messages
- per-tactic precision/recall, span overlap against human evidence, campaign-bootstrap tests for pre-declared hypotheses (H1–H8)
- one-shot final evaluation with baselines (TF-IDF + LR, frozen mBERT / XLM-R / MuRIL embeddings)

Start with `validation/RUNBOOK.md` and `docs/V1_5_RESEARCH_DESIGN.md`. The tools validate formats and hashes; they cannot create consent, labels, ethics approval or independent data.

## Repository map

| Path | Contents |
|---|---|
| `src/` | detector (`engine.js`, `classifier.js`, `hybrid.js`) and the web page |
| `dist/` | built single-file app |
| `eval/`, `experiments/` | development data, experiment harness, deletion test, public benchmark |
| `validation/` | data checks, splits, annotation tools, scorers, tests, runbook |
| `paper/` | manuscript, pre-registration draft, references, figures |
| `docs/` | taxonomy, dataset schema, annotation protocol, research design, public-data audit |
| `results/` | aggregate outputs only |

## Limitations

- Development data are small and written with the rules; pilots have a single labeller.
- Typos and dropped vowels are not handled.
- Nepali rules have no native-speaker validation yet.
- No Nepali or Romanised Nepali public scam dataset was found (limited search; not proof of absence).
- Public datasets inspected so far are generic spam, synthetic, or of unverified provenance.

## Ethics and data

Institutional ethics status: **pending; no approval or exemption is claimed.** Raw message data, answer keys and unverified pilot messages are not included in this repository (`DATA_NOT_INCLUDED.md`). Datasets are used only under their own licences, with attribution.

## Paper

`paper/PAPER_v2.0_FINAL.md` — *Satya: Explainable Detection of Social-Engineering Tactics in Multilingual South Asian Messages* (prototype-and-protocol manuscript).

## Citation

```bibtex
@misc{jha2026satya,
  author = {Jha, Aniket},
  title  = {Satya: Explainable Detection of Social-Engineering Tactics in Multilingual South Asian Messages},
  year   = {2026},
  note   = {Research prototype, v5.5.3; no independent evaluation yet}
}
```

## Licence

Not yet chosen. Add a `LICENSE` file before making the repository public.

## AI-assistance disclosure

The system, experiment harness and drafts were produced with the assistance of an AI assistant (Claude, Anthropic). The author is responsible for all claims.
