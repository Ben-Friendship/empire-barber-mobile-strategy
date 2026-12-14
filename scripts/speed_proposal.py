"""Render the client proposal from original speed findings, not the latest test remainder."""
import json
import re
from html import escape
from pathlib import Path
from speed_comparison import speed_comparison_charts, speed_comparison_note

ROOT = Path(__file__).resolve().parents[1]


def proposal_rows(proposal):
    rows = []
    for row in proposal['rows']:
        rows.append(
            '<tr><td data-label="Problem"><strong>' + escape(row['label']) + '</strong><p>' + escape(row['problem']) + '</p></td>'
            '<td data-label="Proposed action">' + escape(row['action']) + '</td>'
            '<td data-label="Benefit">' + escape(row['benefit']) + '</td></tr>'
        )
    return ''.join(rows)


def update_speed_section(document):
    proposal = json.loads((ROOT / 'report-assets/speed-proposal.json').read_text())
    google = proposal['google_assessment']
    assert google['mobile'] == google['desktop'] == 'Passed'
    section = (
        '<section id="action-speed" class="action-item" data-action-number="1" data-presentation="charts">'
        '<h2 id="action-title-speed">1. Improve page loading speed</h2>'
        '<p class="draft-note" data-draft-status="partial"><strong>' + escape(proposal['status']) + '</strong> · ' + escape(proposal['status_detail']) + '</p>'
        '<p class="google-field-rating"><strong>Google’s real-visitor rating: Good — Core Web Vitals passed on mobile and desktop.</strong> '
        'Latest saved storefront-wide, 28-day results: ' + escape(google['saved_date']) + '. '
        'This is the existing live-store rating. The draft changes are unpublished and did not cause this pass. '
        '<a href="' + escape(google['mobile_report'], quote=True) + '">Google mobile report</a> · '
        '<a href="' + escape(google['desktop_report'], quote=True) + '">Google desktop report</a>.</p>'
        '<div class="speed-proposal-table"><table><thead><tr><th scope="col">Problem</th><th scope="col">Proposed action</th><th scope="col">Benefit</th></tr></thead><tbody>'
        + proposal_rows({'rows': [proposal['summary']]}) + '</tbody></table></div>'
        + speed_comparison_charts() +
        '<p class="related-links"><a href="speed-action-details.html#speed-comparison-notes">Chart dates and ranges</a> · <a href="css-scope-results.html">Stylesheet scope check</a> · <a href="picture-delay-results.html">Latest picture-delay trace and targeted trials</a> · <a href="grid-stability-results.html">Latest layout fixes and final measurements</a> · <a href="menu-startup-reassessment.html">Menu change added to draft and reassessed</a> · <a href="five-theme-experiments.html">Five theme experiments</a> · <a href="script-isolation-followup.html">App and tracking tests</a> · <a href="collection-startup-results.html">Collection startup fixes</a> · <a href="remaining-speed-fixes.html">Homepage and filter fixes</a> · <a href="speed-action-details.html">Detailed speed fixes and earlier measurements</a></p>'
        '<p class="related-links"><a href="draft-review.html">Draft review</a> · <a href="https://shop.empirebarbersupply.com/?preview_theme_id=161355432158">Preview the unpublished theme</a></p>'
        '</section>'
    )
    start = document.index('<section id="action-speed"')
    end = document.index('<section id="action-mobile"', start)
    document = document[:start] + section + document[end:]
    document = re.sub(r'<style id="speed-proposal-styles">.*?</style>\s*', '', document, flags=re.S)
    styles = '''<style id="speed-proposal-styles">
#action-speed .speed-proposal-table table{width:100%;table-layout:fixed;border-collapse:collapse;font:inherit;line-height:1.55}
#action-speed .speed-proposal-table th,#action-speed .speed-proposal-table td{text-align:left;vertical-align:top;padding:14px 14px 14px 0;border-bottom:1px solid var(--border);overflow-wrap:anywhere}
#action-speed .speed-proposal-table th{font-weight:600}
#action-speed .speed-proposal-table th:nth-child(1){width:34%}
#action-speed .speed-proposal-table th:nth-child(2){width:38%}
#action-speed .speed-proposal-table th:nth-child(3){width:28%}
#action-speed .speed-proposal-table strong{font-weight:600}
#action-speed .speed-proposal-table p{margin:5px 0 0}
#action-speed .speed-scope-note,#action-speed .speed-evidence{font-size:14px;margin-top:18px;line-height:1.55}
#action-speed .speed-evidence summary{cursor:pointer}
#action-speed .speed-comparison{display:grid;gap:24px;margin-top:24px}
@media(max-width:600px){
  #action-speed .speed-proposal-table table,#action-speed .speed-proposal-table tbody,#action-speed .speed-proposal-table tr,#action-speed .speed-proposal-table td{display:block;width:auto}
  #action-speed .speed-proposal-table thead{display:none}
  #action-speed .speed-proposal-table tr{border-bottom:1px solid var(--border);padding:10px 0}
  #action-speed .speed-proposal-table td{border:0;padding:8px 0}
  #action-speed .speed-proposal-table td::before{content:attr(data-label);display:block;font-weight:600;margin-bottom:6px}
}
</style>'''
    return document.replace('</head>', styles + '</head>', 1)


def write_detail_page(document):
    proposal = json.loads((ROOT / 'report-assets/speed-proposal.json').read_text())
    head = document[:document.index('</head>') + len('</head>')]
    head = re.sub(r'<title>.*?</title>', '<title>Empire Barber Supply - Detailed Speed Fixes</title>', head)
    links = ' · '.join('<a href="' + escape(link['href'], quote=True) + '">' + escape(link['label']) + '</a>' for link in proposal['evidence'])
    content = (
        '<body><main><section id="action-speed" class="action-item">'
        '<p><a href="optimization-report.html#action-speed">← Complete action list</a></p>'
        '<h1>Detailed speed fixes</h1>'
        '<p class="draft-note"><strong>Prepared in draft — not published</strong></p>'
        '<div class="speed-proposal-table"><table><thead><tr><th scope="col">Problem</th><th scope="col">Proposed action</th><th scope="col">Benefit</th></tr></thead><tbody>'
        + proposal_rows(proposal) + '</tbody></table></div>'
        + speed_comparison_note() +
        '<p class="speed-scope-note">Timing comparisons are the middle of three readings per version from 11 December 2026; later collection readings are from 14 December. Combined gains cannot be credited to one change alone or guaranteed for every visit. LCP measures when main content appears, not when the whole page finishes loading. These draft tests do not establish a change in Google rankings or sales.</p>'
        '<h2>Supporting tests and evidence</h2><p>' + links + '</p></section></main></body></html>'
    )
    (ROOT / 'speed-action-details.html').write_text(head + content)


if __name__ == '__main__':
    path = ROOT / 'optimization-report.html'
    document = update_speed_section(path.read_text())
    path.write_text(document)
    write_detail_page(document)
