"""Check main-page accuracy against the saved evidence before publication."""
import json
import re
from html import unescape
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
document = (ROOT / 'optimization-report.html').read_text()
items = list(re.finditer(r'<section\b[^>]*data-action-number="(\d+)"[^>]*>', document))
assert [int(item[1]) for item in items] == list(range(1, 21)), 'Expected 20 ordered actions'
assert document.count('Last updated: 14 December 2026') == 1
assert 'Draft loading result:' in document
assert 'These are simulated test results.' in document
assert 'google-field-rating' not in document
assert 'Some mobile pages loaded slower than Google’s 2.5-second “Good” target' in document
assert 'Some mobile pages took longer than 2.5 seconds before these fixes.' in document
assert 'Some simulated mobile loads remain above' not in document
assert 'lab loading times still vary' not in document
speed_section = document[document.index('<section id="action-speed"'):document.index('<section id="action-mobile"')]
assert re.search(r'<p class="related-links"><a href="speed-summary\.html(?:\?[^\"]*)?">Speed improvements and test results — consolidated report</a></p>', speed_section)
for index, item in enumerate(items):
    end = items[index + 1].start() if index + 1 < len(items) else len(document)
    section = document[item.start():end]
    status = re.search(r'data-draft-status="([^"]+)"', section)[1]
    number = int(item[1])
    expected = 'partial' if number in (12, 13) else 'added' if number < 14 else 'separate'
    assert status == expected, ('Draft status mismatch', number, status)
    if number == 12:
        assert 'Filled-cart example' not in section and 'You’re $19' not in section
        assert 'DRAFT — SIGNED IN' in section and '<u>Shipping</u> · <u>Returns</u>' in section
    if number == 16:
        assert '<b>Product category: Foil Electric Razors</b>' in section

rows = json.loads((ROOT / 'report-assets/speed-comparison.json').read_text())
sources = json.loads((ROOT / 'report-assets/speed-comparison-sources.json').read_text())
assert len(sources) == 6, 'Every latest page/device bar needs a saved source'
for key, source in sources.items():
    device, page = key.split('|')
    row = next(r for r in rows if r['Device'] == device and r['Page'] == page and r['Version'] == 'Latest recorded draft')
    data = json.loads((ROOT / source['file']).read_text())
    values = [s['lcp_seconds'] for s in data['samples'] if all(s.get(k) == v for k, v in source['filter'].items())]
    assert len(values) == row['Runs'] == 3
    assert (row['Seconds'], row['Minimum'], row['Maximum']) == (median(values), min(values), max(values)), 'Stale chart data'
charts = [json.loads(payload) for payload in re.findall(r'<script[^>]*data-speed-chart[^>]*>(.*?)</script>', document, re.S)]
assert [chart['title'] for chart in charts] == ['Desktop LCP', 'Mobile LCP']
for device, chart in zip(['desktop', 'mobile'], charts):
    assert chart['rows'] == [{k: v for k, v in row.items() if k != 'Device'} for row in rows if row['Device'] == device], 'Stale embedded graph'
    assert chart['spec']['referenceLines'][0]['value'] == 2.5

benefits = re.findall(r'<h3 class="column-title">Benefit</h3><p>(.*?)</p>', document, re.S)
benefits += re.findall(r'<td data-label="Benefit">(.*?)</td>', document, re.S)
assert len(benefits) == 20
assert not any(re.search(r'\b(in tests|middle reading|recorded|follow-up|not measured|passed checks)\b', text, re.I) for text in benefits), 'Test commentary in Benefit'
for filename in ['optimization-report.html', 'speed-action-details.html', 'draft-review.html', 'speed-summary.html']:
    for href in re.findall(r'href="([^"]+)"', (ROOT / filename).read_text()):
        target = unescape(href).split('#')[0].split('?')[0]
        if target and not re.match(r'^https?:|^mailto:', target):
            assert (ROOT / target).exists(), ('Broken local link', filename, target)
assert 'further speed experiments and tracking changes are paused' not in (ROOT / 'draft-review.html').read_text()
compiled = json.loads((ROOT / 'report-assets/speed-summary-index.json').read_text())
proposal = json.loads((ROOT / 'report-assets/speed-proposal.json').read_text())
assert compiled['covered_fixes'] == [row['label'] for row in proposal['rows']]
assert len(compiled['retained_groups']) == 7 and len(compiled['removed_trial_groups']) == 5
retained = json.loads((ROOT / 'report-assets/retained-speed-readings.json').read_text())['samples']
assert len(retained) == 18
for sample in retained:
    raw = json.loads((ROOT / sample['source_file']).read_text())
    if isinstance(raw, list):
        raw_samples = [run for group in raw for run in group['runs']]
    else:
        raw_samples = raw.get('samples', raw.get('readings', []))
    source_sample = next(row for row in raw_samples if row.get('report', row.get('url')) == sample['report'])
    assert source_sample.get('lcp_seconds', source_sample.get('lcp')) == sample['lcp_seconds'], 'Normalized reading differs from its original evidence'
print('Main page verified: 20 statuses, retained-draft chart sources, mockup wording, clean Benefits and local links.')
