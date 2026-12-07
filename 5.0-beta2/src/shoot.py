import sys, pathlib
from playwright.sync_api import sync_playwright
src = pathlib.Path(sys.argv[1]).resolve(); out = pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--force-color-profile=srgb','--font-render-hinting=none'])
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
    errs = []; pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('requestfailed', lambda r: errs.append('failed ' + r.url))
    pg.goto(src.as_uri()); pg.wait_for_load_state('networkidle'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
    for el in pg.query_selector_all('section.card'):
        i = el.get_attribute('id'); el.screenshot(path=str(out / f'{i}.png'))
        # anything overflowing its card?
        bad = el.evaluate("c=>{const r=c.getBoundingClientRect();return [...c.querySelectorAll('h1,h2,p,div,pre,img')].filter(e=>{const q=e.getBoundingClientRect();return q.width&&(q.right>r.right+1||q.bottom>r.bottom+1)&&!e.closest('.shot')&&!e.classList.contains('shot')}).map(e=>e.tagName+'.'+e.className).slice(0,4)}")
        clip = el.evaluate("c=>[...c.querySelectorAll('.code pre')].filter(p=>p.scrollWidth+40>p.parentElement.clientWidth).length")
        print(i, 'overflow:', bad or 'none', '| clipped code:', clip)
    print('errors:', errs or 'none'); b.close()
