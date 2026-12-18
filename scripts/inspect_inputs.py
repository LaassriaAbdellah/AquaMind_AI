"""Inspect supplied inputs offline without extracting or changing them."""

import csv
import hashlib
import io
import json
from pathlib import Path
import platform
import sys
from xml.etree import ElementTree
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]


def inspect() -> dict:
    records = []
    for path in sorted((ROOT / 'inputs').rglob('*')):
        if not path.is_file():
            continue
        content = path.read_bytes()
        record = dict(path=path.relative_to(ROOT).as_posix(), bytes=len(content),
                      sha256=hashlib.sha256(content).hexdigest())
        if path.suffix == '.csv':
            rows = list(csv.DictReader(io.StringIO(content.decode('utf-8-sig'))))
            record.update(rows=len(rows), columns=list(rows[0]))
            if 'date' in rows[0]:
                dates = [row['date'] for row in rows]
                record.update(first_date=min(dates), last_date=max(dates),
                              unique_dates=len(set(dates)))
            if 'barrage' in rows[0]:
                record['dams'] = sorted({row['barrage'] for row in rows})
                record['duplicate_keys'] = len(rows) - len({(r['date'], r['barrage']) for r in rows})
                record['november_8_present'] = '2026-11-08' in dates
        if path.suffix == '.xlsx':
            with ZipFile(path) as archive:
                bad = archive.testzip()
                if bad:
                    raise ValueError(f'Invalid XLSX member: {bad}')
                for name in archive.namelist():
                    if name.endswith('.xml'):
                        ElementTree.fromstring(archive.read(name))
                record['zip_crc_and_xml'] = 'PASS'
                record['worksheet_count'] = sum(name.startswith('xl/worksheets/sheet')
                                                and name.endswith('.xml') for name in archive.namelist())
        records.append(record)
    expected = {'nasa_marrakech_1981_2024.csv': 16071,
                'nasa_marrakech_2000_2024.csv': 9132,
                'barrages_tensift_2026.csv': 605,
                'sentinel_catalogue_echantillon.csv': 3}
    for name, count in expected.items():
        record = next(r for r in records if r['path'] == f'inputs/{name}')
        if record['rows'] != count:
            raise ValueError(f'{name}: expected {count}, got {record["rows"]}')
    if sum(r['path'].endswith('.xlsx') for r in records) != 4:
        raise ValueError('Expected four XLSX source files')
    if len(records) != 9 or any(r['bytes'] == 0 for r in records):
        raise ValueError('Expected nine nonempty supplied files')
    return dict(audit_date='2026-12-18', python=platform.python_version(),
                executable=sys.executable, original_zip_present=(ROOT / 'inputs/AquaMind_AI_Datasets_Verifies.zip').exists(),
                scope='Extracted inputs only; no original archive checksum available. Not ETL/scientific validation.',
                files=records, status='PASS')


if __name__ == '__main__':
    report = inspect()
    destination = ROOT / 'docs/input_inventory.json'
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'PASS: {len(report["files"])} files inspected; report: {destination}')
