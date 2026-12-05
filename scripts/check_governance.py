"""Validate documents semantically; missing or malformed files fail CI."""
import csv
from pathlib import Path

def validate(root=Path('.')):
    fields = ['ID', 'description', 'likelihood', 'impact', 'level', 'mitigation', 'owner']
    with (root / 'governance/risk-register.csv').open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != fields:
            raise ValueError('Invalid risk register columns')
        rows = list(reader)
    if len(rows) < 5 or len({r['ID'] for r in rows}) != len(rows):
        raise ValueError('At least five uniquely identified risks required')
    for row in rows:
        if any(not row.get(field, '').strip() for field in fields):
            raise ValueError('Empty risk register cell')
        if any(row[f] not in ('Low', 'Medium', 'High') for f in ('likelihood', 'impact', 'level')):
            raise ValueError('Invalid risk level')
    policy = (root / 'governance/ai-governance-policy.md').read_text(encoding='utf-8')
    sections = ['Purpose and Scope', 'Data Protection', 'Human Oversight', 'Transparency', 'Audit Logging', 'Incident Reporting']
    for index, heading in enumerate(sections, 1):
        marker = f'## {index}. {heading}'
        if marker not in policy or len(policy.split(marker, 1)[1].split('\n## ', 1)[0].strip()) < 30:
            raise ValueError(f'Missing or empty section: {heading}')

if __name__ == '__main__':
    validate()
    print('Governance documents: OK (7 columns, >=5 risks, 6 policy sections)')
