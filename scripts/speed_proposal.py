"""Render the client proposal from original speed findings, not the latest test remainder."""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def update_speed_section(document):
    proposal = json.loads((ROOT / 'report-assets/speed-proposal.json').read_text())
    rows = []
    for row in proposal['rows']:
        rows.append(
            '<tr><td data-label="Problem"><strong>' + escape(row['label']) + '</strong><p>' + escape(row['problem']) + '</p></td>'
            '<td data-label="Proposed action">' + escape(row['action']) + '</td>'
            '<td data-label="Benefit">' + escape(row['benefit']) + '</td></tr>'
        )
    links = ' · '.join('<a href="' + escape(link['href'], quote=True) + '">' + escape(link['label']) + '</a>' for link in proposal['evidence'])
    section = (
        '<section id="action-speed" class="action-item" data-action-number="1" data-presentation="text-only">'
        '<h2 id="action-title-speed">1. ' + escape(proposal['title']) + '</h2>'
        '<p class="draft-note" data-draft-status="added"><strong>Prepared in draft — not published</strong> · Original loading and response problems, with the proposed fixes for the live store.</p>'
        '<div class="speed-proposal-table"><table><thead><tr><th scope="col">Problem</th><th scope="col">Proposed action</th><th scope="col">Benefit</th></tr></thead><tbody>'
        + ''.join(rows) + '</tbody></table></div>'
        '<p class="speed-scope-note">Keep the current design and required apps and tracking. Overall speed gains remain unproven; these findings do not establish a Google ranking penalty.</p>'
        '<p class="related-links"><a href="draft-review.html">Draft review</a> · <a href="https://shop.empirebarbersupply.com/?preview_theme_id=161355432158">Preview the unpublished theme</a></p>'
        '<details class="speed-evidence"><summary>Supporting tests and evidence</summary><p>' + links + '</p></details></section>'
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
@media(max-width:600px){
  #action-speed .speed-proposal-table table,#action-speed .speed-proposal-table tbody,#action-speed .speed-proposal-table tr,#action-speed .speed-proposal-table td{display:block;width:auto}
  #action-speed .speed-proposal-table thead{display:none}
  #action-speed .speed-proposal-table tr{border-bottom:1px solid var(--border);padding:10px 0}
  #action-speed .speed-proposal-table td{border:0;padding:8px 0}
  #action-speed .speed-proposal-table td::before{content:attr(data-label);display:block;font-weight:600;margin-bottom:6px}
}
</style>'''
    return document.replace('</head>', styles + '</head>', 1)


if __name__ == '__main__':
    path = ROOT / 'optimization-report.html'
    path.write_text(update_speed_section(path.read_text()))
