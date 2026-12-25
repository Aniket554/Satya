#!/usr/bin/env python3
"""Convert a public-data candidate file (publisher labels, aggregator provenance) into Satya's schema as an AUXILIARY set. Never headline data.
    python3 validation/tools/import_candidates.py validation/auxiliary/source/scamshield_preview_candidate_records.csv --out validation/auxiliary
Writes (a) aux_collect.csv in our schema: source_type `unknown`, one campaign id per message, label columns BLANK (publisher labels are not gold);
(b) publisher_labels_PRIVATE.csv with the publisher's label and category, kept away from annotators. `synth_` ids are skipped. Because source_type is
`unknown`, check_data.py --for-test, split.py and final_eval.py all refuse this file: it cannot reach the sealed test by accident."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
LANG = {'English': 'en', 'Hindi': 'hi', 'Hinglish': 'hinglish', 'Nepali_Devanagari': 'ne', 'Romanised_Nepali': 'ne-roman', 'Nepali': 'ne'}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('candidates'); ap.add_argument('--out', required=True); a = ap.parse_args()
    rows = C.read_csv(a.candidates); need = {'message_id', 'message_text_redacted', 'language_variety', 'publisher_is_scam_label', 'public_source_reference'}
    if need - set(rows[0]): sys.exit(f'candidate file needs columns {sorted(need)}')
    out, priv, skipped = [], [], 0
    for r in rows:
        mid = r['message_id'].strip()
        if mid.startswith('synth_') or r['language_variety'] not in LANG: skipped += 1; continue
        out.append(dict(id='aux-' + mid, text=r['message_text_redacted'], campaign='aux-' + mid, source_type='unknown', language=LANG[r['language_variety']], label_1='', label_2='', label_final='',
                        notes=f"auxiliary ref:{r['public_source_reference'].split(' (')[0]} upstream:{r.get('upstream_source_dataset', '')} pii-reviewed"))
        priv.append(dict(id='aux-' + mid, publisher_is_scam_label=r['publisher_is_scam_label'], publisher_category=r.get('publisher_taxonomy_label', '')))
    os.makedirs(a.out, exist_ok=True)
    C.write_csv(os.path.join(a.out, 'aux_collect.csv'), out, C.COLUMNS); C.write_csv(os.path.join(a.out, 'publisher_labels_PRIVATE.csv'), priv, ['id', 'publisher_is_scam_label', 'publisher_category'])
    print(f'wrote {len(out)} auxiliary rows (skipped {skipped}) to {a.out}; labels are blank: have two humans label them under docs/AUXILIARY_BENCHMARK_PROTOCOL.md before anything is scored.')
if __name__ == '__main__': main()
