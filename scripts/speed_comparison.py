"""Build the two action-list charts from the recorded measurement summary."""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def speed_comparison_charts():
    rows = json.loads((ROOT / 'report-assets/speed-comparison.json').read_text())
    charts = []
    for device in ['desktop', 'mobile']:
        selected = [{k: v for k, v in row.items() if k != 'Device'} for row in rows if row['Device'] == device]
        config = {
            'id': 'empire-speed-' + device,
            'title': device.capitalize() + ' — earlier 11 December readings (LCP)',
            'description': 'Median of 3 readings. Seconds — lower is better. Google’s Good target: 2.5 seconds or less.',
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
        '<p class="speed-scope-note"><strong>How to read these:</strong> “Before” is the saved baseline before the measured round of fixes, not a verified measurement from before every project change. Hair Clippers uses the matched 11 December comparison: 5.8 to 2.6 seconds on mobile and 1.5 to 0.7 seconds on desktop. The later 2.3-second collection middle reading is kept in the linked follow-up report and is not used as a matched improvement. The mobile product bar uses later 11 December readings with a 1.7-second middle result; the original matched round measured 2.9 seconds. Other bars use the matched 11 December round. This chart therefore combines recorded rounds rather than showing one controlled study of every project change. Mobile homepage and Hair Clippers each reached 3.2 seconds in a recorded run; a good median does not mean every visit meets the target. <a href="draft-speed-results.html">Matched comparison</a> · <a href="theme-work-results.html">Later product readings</a> · <a href="render-work-results.html">Collection follow-up</a> · <a href="collection-image-trials.html">Further image trials and unchanged-draft repeats</a>.</p>'
    )
