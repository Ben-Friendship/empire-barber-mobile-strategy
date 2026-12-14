"""Build the two action-list charts from the recorded measurement summary."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def speed_comparison_charts():
    rows = json.loads((ROOT / 'report-assets/speed-comparison.json').read_text())
    charts = []
    for device in ['desktop', 'mobile']:
        selected = [{k: v for k, v in row.items() if k != 'Device'} for row in rows if row['Device'] == device]
        config = {
            'id': 'empire-speed-' + device,
            'title': device.capitalize() + ' main content timing (LCP)',
            'description': 'Median of 3 readings. Seconds — lower is better. Google’s Good target: 2.5 seconds or less.',
            'height': 260,
            'rows': selected,
            'spec': {
                'type': 'bar', 'x': 'Page', 'y': 'Seconds', 'series': 'Version',
                'yLabel': 'Seconds · lower is better', 'showValues': True, 'showLegend': True,
                'startAtZero': True, 'yDomain': [0, 6],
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
        charts.append('<section data-viz-composition><div data-viz-container></div><script type="application/json" data-viz-chart>' + payload + '</script></section>')
    return (
        '<div id="empire-speed-comparison" class="speed-comparison">' + ''.join(charts) + '</div>'
        '<script type="module">'
        'import {mountChart} from "https://persistent.oaistatic.com/plugins/visualize/charts/1.10.3/element.js";'
        'const root=document.getElementById("empire-speed-comparison");'
        'for(const section of root.querySelectorAll("[data-viz-composition]")){'
        'mountChart(section.querySelector("[data-viz-container]"),JSON.parse(section.querySelector("[data-viz-chart]").textContent));}'
        '</script>'
    )


def speed_comparison_note():
    return (
        '<p class="speed-scope-note"><strong>How to read these:</strong> “Before” is the saved baseline before the measured round of fixes, not a verified measurement from before every project change. “After” uses the latest saved draft result for each page: 11 December for desktop, mobile homepage and mobile product; 14 December for mobile Hair Clippers. Later mobile results come from different rounds, so these graphs are not one controlled before-and-after study of all changes. The mobile homepage reached 3.2 seconds in one run and Hair Clippers reached 2.9 seconds; a good median does not mean every visit meets the target. <a href="draft-speed-results.html">Matched comparison</a> · <a href="theme-work-results.html">Later product readings</a> · <a href="render-work-results.html">Earlier collection readings</a> · <a href="collection-image-trials.html">Further image trials and unchanged-draft repeats</a>. The latest collection bar is a repeat of the restored draft, not an additional improvement delivered by either trial.</p>'
    )
