"""Tolerant CSV reading for files people edit in Excel, Google Sheets or phones: UTF-8 with or without BOM, UTF-16 (Excel's
"Unicode text"), comma, semicolon or tab separators, CRLF, and line breaks inside quoted cells. Devanagari survives all of these.
Anything that is not UTF-8 or UTF-16 is refused with an instruction, because guessing a legacy code page would silently garble
Hindi and Nepali text."""
import codecs, csv, io

def read_rows(path):
    raw = open(path, 'rb').read()
    if raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)): text = raw.decode('utf-16')
    else:
        try: text = raw.decode('utf-8-sig')
        except UnicodeDecodeError:
            raise ValueError(f'{path}: not UTF-8 or UTF-16 text. In Excel use "Save as > CSV UTF-8"; in Google Sheets use "Download > CSV".')
    first = text.split('\n', 1)[0]
    delim = max(',;\t', key=first.count)
    reader = csv.DictReader(io.StringIO(text, newline=''), delimiter=delim)
    reader.fieldnames = [(h or '').strip().lstrip('﻿') for h in (reader.fieldnames or [])]
    return [{k: (v if v is not None else '') for k, v in r.items() if k is not None} for r in reader]
