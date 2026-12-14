"""Build the two action-list charts from the recorded measurement summary."""
import json
from datetime import date
from html import escape
from pathlib import Path
from statistics import median
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]


def current_comparison_rows():
    path = ROOT / 'report-assets/speed-comparison.json'
    rows = json.loads(path.read_text())
    sources = json.loads((ROOT / 'report-assets/speed-comparison-sources.json').read_text())
    for row in rows:
        key = row['Device'] + '|' + row['Page']
        if row['Version'] != 'Latest recorded draft' or key not in sources:
            continue
        source = sources[key]
        data = json.loads((ROOT / source['file']).read_text())
        samples = [sample for sample in data['samples'] if all(sample.get(k) == v for k, v in source['filter'].items())]
        if len(samples) != row['Runs']:
            raise ValueError('Expected a complete retained-draft batch for ' + key)
        if any((parse_qs(urlparse(sample['target']).query).get('preview_theme_id', [None])[0] if 'target' in sample else sample.get('theme_id')) != source['theme_id'] for sample in samples):
            raise ValueError('An unretained trial cannot supply the latest draft bar: ' + key)
        values = [sample['lcp_seconds'] for sample in samples]
        row.update(Seconds=median(values), Minimum=min(values), Maximum=max(values), Date=date.fromisoformat(data['date']).strftime('%d %b %Y'), Source=source['report'])
        row['Round'] = source.get('round', row['Round'])
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n')
    return rows


def speed_comparison_charts():
    rows = current_comparison_rows()
    charts = []
    for device in ['desktop', 'mobile']:
        selected = [{k: v for k, v in row.items() if k != 'Device'} for row in rows if row['Device'] == device]
        config = {
            'id': 'empire-speed-' + device,
            'title': device.capitalize() + ' LCP',
            'description': 'Middle of 3 readings per bar. Saved baseline and latest recorded draft readings come from different rounds. Dates and observed ranges are in each bar’s details and linked notes.',
            'height': 260,
            'rows': selected,
            'spec': {
                'type': 'bar', 'x': 'Page', 'y': 'Seconds', 'series': 'Version',
                'yLabel': 'Seconds · lower is better', 'showValues': True, 'showLegend': True,
                'startAtZero': True, 'yDomain': [0, 6],
                'referenceLines': [{'axis': 'y', 'value': 2.5, 'label': 'Google’s Good target: 2.5 s'}],
                'valueFormat': {'style': 'decimal', 'maximumFractionDigits': 1},
                'tooltipFields': [
                    {'field': 'Minimum', 'label': 'Lowest observed (s)'},
                    {'field': 'Maximum', 'label': 'Highest observed (s)'},
                    {'field': 'Date', 'label': 'Measured'},
                    {'field': 'Round', 'label': 'Test round'},
                    {'field': 'Method', 'label': 'Preview method'}
                ]
            }
        }
        payload = json.dumps(config, ensure_ascii=False).replace('<', '\\u003c')
        charts.append('<section data-speed-comparison><h3 class="speed-chart-title">' + escape(config['title']) + '</h3><svg class="speed-comparison-svg" role="img" aria-label="' + escape(config['title'], quote=True) + '"></svg><div class="speed-chart-legend"></div><script type="application/json" data-speed-chart>' + payload + '</script></section>')
    return (
        '<div id="empire-speed-comparison" class="speed-comparison">' + ''.join(charts) + '</div>'
        '<style>#empire-speed-comparison{display:grid;gap:24px}#empire-speed-comparison .speed-chart-title{font:inherit;font-weight:500;margin:0 0 8px}'
        '#empire-speed-comparison .speed-comparison-svg{display:block;width:100%;height:260px;overflow:visible;font:12px var(--font-sans,Arial,sans-serif)}'
        '#empire-speed-comparison .speed-chart-legend{display:flex;flex-wrap:wrap;justify-content:center;gap:8px 18px;font-size:12px}'
        '#empire-speed-comparison .speed-chart-legend span{display:inline-flex;align-items:center;gap:6px}'
        '#empire-speed-comparison .speed-chart-legend i{display:inline-block;width:12px;height:8px}'
        '#empire-speed-comparison .speed-chart-legend .speed-target-swatch{width:24px;height:0;border-top:1.5px dashed currentColor}</style>'
        '<script>' + (ROOT / 'report-assets/speed-comparison.js').read_text() + '</script>'
    )


def speed_comparison_note():
    return (
        '<p id="speed-comparison-notes" class="speed-scope-note"><strong>Measurement dates and ranges:</strong> “Before” is the saved 11 December 2026 baseline, not a verified measurement from before every project change. Latest bars use the newest saved page batches from 14 December: homepage mobile 1.7 seconds (1.7–2.9), homepage desktop 0.5 (0.5–0.5), product mobile 2.7 (2.1–4.1), product desktop 0.4 (0.4–0.8), Hair Clippers mobile 2.3 (2.2–2.9), and Hair Clippers desktop 0.6 (0.5–0.7). '
        'Each value is the middle of three readings. Page batches come from different stages, not a new simultaneous test of the complete final theme. The product page has not been retested since the independent audit. Older 2.3-second homepage and 1.7-second product figures belong to earlier rounds and are superseded in the latest bars. '
        'Do not treat differences across these dates as a controlled effect from one change. The original matched Hair Clippers mobile comparison was 5.8 to 2.6 seconds; 5.8 to 2.3 is not a new matched improvement. '
        '<a href="speed-summary.html#measurements">Consolidated measurements and notes</a> · <a href="report-assets/retained-speed-readings.json">Latest saved readings</a> · <a href="report-assets/speed-comparison-previous.json">Historical comparison data</a>.</p>'
    )
