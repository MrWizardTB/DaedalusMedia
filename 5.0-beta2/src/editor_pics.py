import pathlib
from playwright.sync_api import sync_playwright
src = pathlib.Path('products.html').resolve()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--force-color-profile=srgb'])
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=2)
    pg.goto(src.as_uri()); pg.wait_for_selector('body[data-fitted="1"]')
    for slug in ('rust', 'python'):
        el = pg.query_selector(f'#ide-{slug} .ed')
        el.evaluate("e=>{e.style.transform='none';e.style.top='60px';e.style.boxShadow='none'}")
        el.screenshot(path=f'../pictures/editor-{slug}.png', omit_background=True)
    b.close()
