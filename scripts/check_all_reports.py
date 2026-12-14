"""Verify all client documents and current graphs against one source of truth."""
import json
import hashlib
import re
from html import unescape
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from speed_comparison import current_comparison_rows, comparison_version


def chart_fingerprints(document):
    fingerprints = []
    for attrs, payload in re.findall(r'<script\b([^>]*)>(.*?)</script>', document, re.S):
        if 'data-viz-chart' in attrs:
            chart = json.loads(payload)
            evidence = {key: value for key, value in chart.items() if key not in ('title', 'description')}
            fingerprints.append(hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest())
    return fingerprints

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / 'report-assets/document-status.json').read_text())
rows = current_comparison_rows()
version = comparison_version(rows)
assert manifest['result_set'] == version
assert set(manifest['documents']) == {path.name for path in ROOT.glob('*.html')}, 'A document is not covered'
archive_index = json.loads((ROOT / 'report-assets/speed-summary-index.json').read_text())
indexed = {link['href'] for link in archive_index['compiled_reports']}
assert {name for name, entry in manifest['documents'].items() if entry['status'] == 'historical-test'} <= indexed, 'Historical reports missing from consolidated archive'
current_graphs = 0
historical_graphs = 0
snapshots = 0
for filename, entry in manifest['documents'].items():
    document = (ROOT / filename).read_text()
    meta = re.search(r'<script type="application/json" id="report-document-status">(.*?)</script>', document, re.S)
    assert meta, ('Missing document status', filename)
    assert json.loads(meta[1])['resultSet'] == version, ('Stale document', filename)
    assert entry['result_set'] == version
    charts = [json.loads(payload) for payload in re.findall(r'<script[^>]*data-speed-chart[^>]*>(.*?)</script>', document, re.S)]
    expected_count = 0 if filename in ('index.html', 'top-3-strategies.html', 'draft-review.html') else 2
    assert len(charts) == expected_count, ('Missing current graphs', filename)
    for device, chart in zip(('desktop', 'mobile'), charts):
        assert chart['title'] == device.capitalize() + ' LCP', filename
        assert chart['resultSet'] == version, ('Stale graph version', filename)
        expected = [{key: value for key, value in row.items() if key != 'Device'} for row in rows if row['Device'] == device]
        assert chart['rows'] == expected, ('Stale graph data', filename)
        assert chart['spec']['referenceLines'][0]['value'] == 2.5, filename
        current_graphs += 1
    snapshot = re.search(r'<!-- synchronized-results:start -->(.*?)<!-- synchronized-results:end -->', document, re.S)
    if filename not in ('optimization-report.html', 'speed-summary.html', 'index.html', 'top-3-strategies.html'):
        assert snapshot, ('Missing current snapshot', filename)
        labels = re.findall(r'data-current-reading="([^"]+)"', snapshot[1])
        assert set(labels) == {row['Device'] + '|' + row['Page'] for row in rows if row['Version'] == 'Latest recorded draft'}, filename
        for label, content in re.findall(r'<tr data-current-reading="([^"]+)">(.*?)</tr>', snapshot[1], re.S):
            device, page = label.split('|')
            row = next(row for row in rows if row['Device'] == device and row['Page'] == page and row['Version'] == 'Latest recorded draft')
            cells = [unescape(value) for value in re.findall(r'<td>(.*?)</td>', content, re.S)]
            assert cells == [device.title(), page, f"{row['Seconds']:g} s", f"{row['Minimum']:g}–{row['Maximum']:g} s"], ('Stale table', filename)
        snapshots += 1
    if entry['status'] == 'historical-test':
        assert '<details id="historical-record"' in document
        assert 'Original test report and graphs — historical' in document
        assert chart_fingerprints(document) == entry['historical_chart_fingerprints'], ('Historical values changed', filename)
        for attrs, payload in re.findall(r'<script\b([^>]*)>(.*?)</script>', document, re.S):
            if 'data-viz-chart' in attrs:
                assert json.loads(payload)['title'].startswith('Historical — '), filename
                historical_graphs += 1
        assert 'id="historical-report-loader"' in document
    for href in re.findall(r'href="([^"]+)"', document):
        parsed = urlparse(unescape(href))
        if not parsed.scheme and parsed.path:
            assert (ROOT / parsed.path).exists(), ('Broken local link', filename, href)
            if parsed.path.endswith('.html'):
                assert parse_qs(parsed.query).get('results') == [version], ('Unversioned report link', filename, href)
for page in ('Homepage', 'Product', 'Hair Clippers'):
    desktop = next(row for row in rows if row['Page'] == page and row['Device'] == 'desktop' and row['Version'] == 'Latest recorded draft')
    mobile = next(row for row in rows if row['Page'] == page and row['Device'] == 'mobile' and row['Version'] == 'Latest recorded draft')
    expected = f"| {page} | {desktop['Seconds']:g} s | {desktop['Minimum']:g}–{desktop['Maximum']:g} s | {mobile['Seconds']:g} s | {mobile['Minimum']:g}–{mobile['Maximum']:g} s |"
    assert expected in (ROOT / 'README.md').read_text(), 'Stale README table'
print(f'All {len(manifest["documents"])} documents verified: {current_graphs} synchronized current graphs, {snapshots} current tables, {historical_graphs} clearly labelled historical graphs; local links valid.')
