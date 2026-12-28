"""Opens the finished page with stand-in data on a wide and a narrow screen, checks it and saves pictures to tools/out.
Needs Chrome and: pip install playwright"""
import mock
from playwright.sync_api import sync_playwright
mock.READERS={"today":128,"month":3204,"since":"2026-12-28"}
OUT=mock.ROOT/'tools/out';OUT.mkdir(exist_ok=True)
def eq(a,b):assert a==b,f'{a!r} is not {b!r}'
with sync_playwright() as p:
    for w,h in((1280,900),(390,844)):
        b,g=mock.page(p,w,h);g.goto('http://promo.test/');g.wait_for_selector('body[data-ready]');T=lambda i:g.inner_text('#'+i)
        eq(g.evaluate('document.documentElement.scrollWidth>innerWidth'),False)
        eq([T('no'),T('head'),T('deck'),T('f1'),T('f2'),T('f3'),T('tok')],['No. 2','Trading cools 20% to $32.7M','Starknet explains 71% of the drop.','$32.7M','$21.1M','$630','STRK'])
        g.wait_for_selector('#readers:not([hidden])');eq(T('rm'),'3,204 readers since Dec 28')
        g.screenshot(path=OUT/f'page-{w}.jpg',full_page=True,type='jpeg',quality=80)
        g.click('#bars button[data-k="6"]');g.wait_for_timeout(1600);eq([T('no'),T('head'),T('f3')],['Back issue','Busiest day in a month: $94.0M','1st'])
        g.click('#home');g.wait_for_timeout(1600);eq(T('no'),'No. 2')
        print(w,'ok');b.close()
