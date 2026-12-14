"""Refresh the static report's five draft mobile fixes without rebuilding other items."""
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'optimization-report.html'

FIXES = [
    dict(key='mobile', title='Balance the mobile carousel arrows',
         problem='The left and right arrows were not equally spaced from the screen edges, making the product slider look unbalanced.',
         action='Center the slider and give both arrows equal side spacing. Keep the existing arrow style and make the tap areas 44 pixels wide.',
         benefit='The slider looks balanced, and both arrows are easier to tap.',
         status='Both arrow positions and their tap areas are updated in the unpublished draft.',
         path='/', page='Homepage', kind='arrows'),
    dict(key='mobile-header', title='Keep the header inside narrow screens',
         problem='On a narrow phone, the logo and header icons could take up more room than the screen allowed. The page reached 329 pixels wide on a 320-pixel screen.',
         action='Let the logo shrink to the available space while keeping the account, cart, search and menu controls usable. Apply the fit to the normal and scrolling header.',
         benefit='The header stays inside the screen and shoppers can reach its controls without sideways scrolling.',
         status='Responsive header sizing is added to the unpublished draft.',
         path='/', page='Homepage header', kind='header'),
    dict(key='mobile-controls', title='Make collection controls easier to tap',
         problem='Collection layout buttons measured only 34 by 38 pixels. Quick-add controls were small, and Filter lacked an accessible label. Sort choices were 26 pixels high and used anchors without destinations.',
         action='Use 44-pixel mobile tap areas for layout, quick-add and sort controls. Use real buttons for sorting, show the selected state, and keep the Filter label and existing visual style.',
         benefit='Shoppers can tap the intended control more easily, and assistive tools can identify the Filter button.',
         status='Larger tap areas and the Filter label are added. Sort choices now use keyboard-accessible buttons with 44-pixel mobile tap areas.',
         path='/collections/hair-clippers', page='Hair Clippers collection', kind='controls'),
    dict(key='mobile-cards', title='Keep product cards readable at intermediate widths',
         problem='At some widths between a phone and a tablet, two layers of width rules squeezed the product cards inside their slides. Photos became too small and names wrapped heavily.',
         action='Use two properly sized cards at intermediate widths and let each card fill its slide. Keep one card on smaller phones and retain the desktop layout.',
         benefit='Product photos, names and prices remain readable as the screen size changes.',
         status='The card-width rules are corrected in the unpublished draft.',
         path='/', page='Homepage product sliders', kind='cards'),
    dict(key='mobile-brands', title='Make the mobile brand menu quicker to use',
         problem='The mobile brand menu showed a long list of letters. Shoppers had to choose a letter and open another level to reach a brand.',
         action='Replace the letter levels with a searchable, two-column list of the same 69 brand links. Keep submenu pages clean by hiding the duplicated footer while browsing them.',
         benefit='Shoppers can find a brand with less scrolling and fewer taps.',
         status='The searchable brand list is added to the unpublished draft; shared Shopify menus are unchanged.',
         path='/', page='Homepage → menu → Shop by Brand', kind='brands'),
]

CSS = '''
<style id="mobile-fix-styles">
#empire-final .mf-pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;align-items:start}
#empire-final .mf-label{font-size:13px;font-weight:600;letter-spacing:.04em;margin:0 0 10px}
#empire-final .mf-screen{position:relative;background:#fff;color:#34343b;overflow:hidden;font-family:Arial,sans-serif;border:1px solid #dedee2;min-width:0}
#empire-final .mf-bar{background:#090909;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:12px 14px;gap:12px;min-height:65px}
#empire-final .mf-bar img{display:block;width:130px;max-width:49%;height:43px;object-fit:contain;object-position:left center;flex-shrink:1;min-width:0}
#empire-final .mf-icons{display:flex;gap:12px;align-items:center;flex-shrink:0;height:28px}
#empire-final .mf-symbol{display:inline-block;width:19px;height:20px;position:relative;flex-shrink:0;color:#fff}
#empire-final .mf-search:before{content:'';position:absolute;border:1.6px solid currentColor;width:12px;height:12px;border-radius:50%;left:0;top:0}
#empire-final .mf-search:after{content:'';position:absolute;background:currentColor;width:8px;height:1.6px;transform:rotate(45deg);left:11px;top:13px}
#empire-final .mf-account:before{content:'';position:absolute;border:1.6px solid currentColor;width:7px;height:8px;border-radius:50%;left:6px;top:0}
#empire-final .mf-account:after{content:'';position:absolute;border:1.6px solid currentColor;border-radius:9px 9px 0 0;width:17px;height:8px;left:1px;bottom:0}
#empire-final .mf-cart:before{content:'';position:absolute;border:1.6px solid currentColor;width:15px;height:11px;left:1px;top:2px;transform:skew(-10deg)}
#empire-final .mf-cart:after{content:'••';position:absolute;letter-spacing:5px;font-size:13px;left:2px;top:8px}
#empire-final .mf-menu{border-top:1.6px solid currentColor;border-bottom:1.6px solid currentColor;height:16px;margin-top:1px}
#empire-final .mf-menu:after{content:'';position:absolute;height:1.6px;background:currentColor;left:0;right:0;top:6px}
#empire-final .mf-body{padding:18px 16px}
#empire-final .mf-title{font-size:19px;font-weight:600;margin:0 0 14px}
#empire-final .mf-picture{position:relative;padding:16px 0 12px}
#empire-final .mf-picture img{width:100%;height:188px;object-fit:contain;display:block}
#empire-final .mf-arrow{position:absolute;top:44%;width:11.28%;aspect-ratio:1;border-radius:50%;background:#4b4b4b;color:#fff;display:grid;place-items:center;font-size:23px;line-height:1}
#empire-final .mf-arrow.left{left:10%}#empire-final .mf-arrow.right{right:0}
#empire-final .mf-after .mf-arrow.left{left:5%}#empire-final .mf-after .mf-arrow.right{right:5%}
#empire-final .mf-product-name{font-size:13px;margin:12px 14px 6px;line-height:1.5}
#empire-final .mf-price{font-size:15px;font-weight:600;margin:0 14px 18px}
#empire-final .mf-caption{font-size:13px;line-height:1.5;margin:10px 0 0;color:var(--muted-foreground)}
#empire-final .mf-overflow{padding-right:7px;background:repeating-linear-gradient(135deg,#fff1f1,#fff1f1 4px,#df9b9b 4px,#df9b9b 5px)}
#empire-final .mf-before-header .mf-bar{gap:4px;padding-left:12px;padding-right:0}
#empire-final .mf-before-header .mf-bar img{width:46%;max-width:none;flex-shrink:0}
#empire-final .mf-before-header .mf-icons{width:57%;justify-content:space-around;gap:9px}
#empire-final .mf-blank{height:92px;background:#fff;padding:22px 15px;font-size:14px}
#empire-final .mf-toolbar{display:flex;justify-content:space-between;align-items:center;padding:18px 12px;border-bottom:1px solid #eee;gap:8px}
#empire-final .mf-filter{font-size:13px}
#empire-final .mf-views{display:flex;align-items:center}
#empire-final .mf-view{width:34px;height:38px;display:grid;place-items:center;font-size:17px;color:#555}
#empire-final .mf-after .mf-view{width:44px;height:44px}
#empire-final .mf-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;padding:18px 14px}
#empire-final .mf-card{min-width:0;font-size:12px;line-height:1.5}
#empire-final .mf-card img{width:100%;height:115px;display:block;object-fit:contain}
#empire-final .mf-card p{margin:8px 0 0}
#empire-final .mf-tiny .mf-card{width:25%;margin:auto;overflow-wrap:anywhere}
#empire-final .mf-tiny .mf-card img{height:62px}
#empire-final .mf-cards-demo{min-height:260px}
#empire-final .mf-brand-heading{font-size:15px;font-weight:600;margin:0 0 16px}
#empire-final .mf-letter-list{background:#f7f7f7;padding:15px}
#empire-final .mf-letter-row{display:flex;justify-content:space-between;padding:11px 0;font-size:14px}
#empire-final .mf-find{border:1px solid #d5d5d8;padding:12px;font-size:14px;color:#62626b;margin-bottom:12px}
#empire-final .mf-brand-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 14px;font-size:13px}
#empire-final .mf-brand-grid span{padding:12px 0;overflow-wrap:anywhere}
#empire-final .mf-note{color:var(--muted-foreground);font-size:13px;margin:0 0 18px;line-height:1.5}
@media(max-width:600px){#empire-final .mf-pair{grid-template-columns:1fr;gap:24px}}
</style>
'''

def header():
    return '<div class="mf-bar"><img src="report-assets/logo.png" alt="Empire Barber Supply"><div class="mf-icons" aria-label="Search, account, cart and menu">' + ''.join('<span class="mf-symbol mf-'+x+'" aria-hidden="true"></span>' for x in ['search','account','cart','menu']) + '</div></div>'

def cards(tiny=False):
    return '<div class="mf-grid mf-cards-demo'+(' mf-tiny' if tiny else '')+'">'+''.join('<div class="mf-card"><img src="report-assets/'+image+'" alt="'+name+'"><p>'+name+'</p></div>' for image,name in [('helix-shaver.jpg','Andis Helix Shaver'),('helix-front.jpg','Andis Helix Clipper')])+'</div>'

def mockup(kind, after):
    if kind=='arrows':
        return header()+'<div class="mf-body"><div class="mf-title">LATEST</div></div><div class="mf-picture"><img src="report-assets/helix-shaver.jpg" alt="Andis Helix Shaver"><span class="mf-arrow left" aria-hidden="true">‹</span><span class="mf-arrow right" aria-hidden="true">›</span></div><p class="mf-product-name">Andis Helix Shaver #565350</p><p class="mf-price">$129.99</p>'
    if kind=='header':
        return header()+'<div class="mf-blank">Shop Menu &nbsp; · &nbsp; Shop by Brand</div>'
    if kind=='controls':
        return header()+'<div class="mf-toolbar"><span class="mf-filter">☷ &nbsp; Filter</span><div class="mf-views" aria-label="Collection layout controls"><span class="mf-view">■</span><span class="mf-view">▦</span><span class="mf-view">≡</span></div></div>'+cards()
    if kind=='cards':
        return header()+'<div class="mf-body"><div class="mf-title">LATEST</div></div>'+cards(not after)
    return header()+('<div class="mf-body"><div class="mf-brand-heading">‹ &nbsp; Shop by Brand</div><div class="mf-find">Find a brand</div><div class="mf-brand-grid">'+''.join('<span>'+b+'</span>' for b in ['Andis','BabylissPro','Gamma+','JRL','Oster','Wahl'])+'</div></div>' if after else '<div class="mf-body"><div class="mf-letter-list"><div class="mf-brand-heading">‹ &nbsp; Shop by Brand</div>'+''.join('<div class="mf-letter-row"><span>'+b+'</span><span>›</span></div>' for b in ['#','A','B','C','D','E','F'])+'</div></div>')

def section(item):
    key=item['key']
    captions={
        'arrows':('Unequal margins: 39 px left, 0 px right at a 390 px viewport.','Equal margins: 19.5 px on each side at a 390 px viewport.'),
        'header':('Header content runs past the right edge on a narrow phone.','Logo and controls fit inside the available screen width.'),
        'controls':('Layout buttons: 34 × 38 px tap areas.','Layout buttons: 44 × 44 px tap areas; small icons retained.'),
        'cards':('Nested width rules squeeze the cards at intermediate widths.','Two readable cards fill their slides at intermediate widths.'),
        'brands':('Letters lead to another menu level before the brand links.','Search or choose a brand directly. Example brands shown.'),
    }[item['kind']]
    columns=''.join('<div class="action-column"><h3 class="column-title">'+label+'</h3><p>'+escape(item[field])+'</p></div>' for label,field in [('Problem','problem'),('Proposed action','action'),('Benefit','benefit')])
    links=''.join('<p><strong>'+label+': </strong><a href="https://shop.empirebarbersupply.com'+item['path']+'?preview_theme_id='+theme+'" target="_blank" rel="noopener noreferrer">'+escape(item['page'])+'</a></p>' for label,theme in [('Current page','160063848670'),('Draft preview','161355432158')])
    pair=''
    for after in [False,True]:
        extra=' mf-after' if after else ''
        if item['kind']=='header' and not after:extra+=' mf-before-header'
        screen='<div class="mf-screen'+extra+'">'+mockup(item['kind'],after)+'</div>'
        if item['kind']=='header' and not after:screen='<div class="mf-overflow">'+screen+'</div>'
        pair+='<div><p class="mf-label">'+('DRAFT — ADDED' if after else 'BEFORE FIX')+'</p>'+screen+'<p class="mf-caption">'+escape(captions[int(after)])+'</p></div>'
    extra_pair = ''
    if item['kind'] == 'controls':
        extra_pair = '<p>Sort choices: screenshots from the draft before and after this review.</p><div class="pair"><div><div class="caption">BEFORE — SORT CONTROLS</div><img class="capture" loading="lazy" src="report-assets/sort-controls-before.png" alt="Earlier mobile sort options with smaller tap areas"></div><div><div class="caption">DRAFT — SORT CONTROLS</div><img class="capture" loading="lazy" src="report-assets/sort-controls-draft.png" alt="Draft mobile sort options using larger native buttons"></div></div>'
    return '<section id="action-'+key+'" class="action-item" data-action-number="0"><h2 id="action-title-'+key+'">0. '+escape(item['title'])+'</h2><p class="draft-note" data-draft-status="added"><strong>✓ Added to draft</strong> · '+escape(item['status'])+'</p><div class="action-description"><div class="action-columns">'+columns+'</div></div><div class="related-links">'+links+'</div><p class="mf-note">Layout illustration of the audited issue and the draft fix; not a screenshot.</p><div class="mf-pair">'+pair+'</div>'+extra_pair+'</section>'

def main():
    html=REPORT.read_text()
    start=html.index('<section id="action-mobile"')
    end=html.index('<section id="action-category"',start)
    html=html[:start]+''.join(section(f) for f in FIXES)+html[end:]
    html=re.sub(r'\s*<style id="mobile-fix-styles">.*?</style>\s*','',html,flags=re.S)
    html=html.replace('</head>',CSS+'</head>',1)
    html=html.replace('data-action-count="16"','data-action-count="20"').replace('16 improvements and open concerns','20 improvements and open concerns')
    index=0
    def number(match):
        nonlocal index
        index+=1
        return match[1]+str(index)+match[2]+str(index)+'. '+match[3]
    html=re.sub(r'(<section\b[^>]*\bdata-action-number=")\d+("[^>]*>\s*<h2\b[^>]*>)\d+\. ([^<]+)',number,html)
    assert index==20,index
    start=html.index('<section id="action-speed"');end=html.index('<section id="action-mobile"',start)
    speed=html[start:end]
    speed=re.sub(r'<p class="draft-note".*?</p>','<p class="draft-note" data-draft-status="partial"><strong>◐ Added to draft — further speed changes paused</strong> · Loading changes remain in the unpublished draft. Further speed and tracking changes are paused: real-visitor origin data passes, while lab results vary. A physical slower-phone check remains outstanding.</p>',speed,count=1,flags=re.S)
    old='The main homepage picture loads late in the live theme. Product sliders also start immediately below the visible screen, adding avoidable layout work during loading.'
    new='The live homepage still fails Google’s loading assessment: its main content appears in 3.1 seconds on mobile and 3.0 seconds on desktop in the latest real-visitor data. Google’s good target is 2.5 seconds or less.'
    speed=speed.replace(old,new)
    speed=speed.replace('Make the first homepage picture appear sooner. Set up product sliders farther down the page only when shoppers scroll close to them, so the phone does less work at the start. Keep the same design.','Load the first homepage picture promptly and start lower product sliders as shoppers approach them. Reduce oversized image downloads and safely defer scripts that delay loading. Keep the same design.')
    html=html[:start]+speed+html[end:]
    REPORT.write_text(html)
    print('Updated 20-item report with five mobile mockup pairs.')

if __name__=='__main__':
    main()
