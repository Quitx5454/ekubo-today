"""Stand-in for Ekubo's API, so the page can be tested and filmed without the network.
The numbers are those of issue No. 2 (28 December 2026). For a new video, put in the new day's numbers."""
import json,pathlib
import datetime as DT
ROOT=pathlib.Path(__file__).resolve().parent.parent
NOW=DT.datetime(2026,12,28,6,40,tzinfo=DT.timezone.utc) # the page's clock is held here
READERS=None # e.g. {"today":128,"month":3204,"since":"2026-12-28"}; None hides the line
V=[13.9,11.3,17.6,22.3,79.6,47.7,94.0,79.2,73.4,66.8,50.7,50.3,34.7,26.2,33.2,47.6,62.1,26.7,42.6,39.1,32.6,36.5,47.7,47.2,43.5,48.8,31.4,31.7,32.7]
dates=[(DT.date(2026,11,29)+DT.timedelta(i)).isoformat() for i in range(30)]
small={"0xa4b1":(17e3,1.2e6),"0x1237":(13e3,7.8e3),"0x38":(4.4e3,14e3),"0x2105":(4.2e3,28e3)}
def tk(s,v,c,d5=None):
    u=[v/(1+c)]*28+[v,0]
    if d5:u[6]=d5
    return {"symbol":s,"usd":u}
sn=[v*.553e6 for v in V]+[12.1e6];et=[v*.447e6 for v in V]+[12.4e6]
sn[6],et[6]=66.8e6,26.0e6;sn[27],et[27]=12.09e6,19.53e6;sn[28],et[28]=16.03e6,16.62e6
oth=[0]*30;oth[6]=6e6
def sm(a,b):
    u=[0]*30;u[28]=a;u[6]=b;return u
nets=[{"chain_id":"0x1","usd":et,"tokens":[tk("ETH",2.2e6,-.24),tk("wstETH",457e3,-.58)],"other":oth},
{"chain_id":"0x534e5f4d41494e","usd":sn,"tokens":[tk("STRK",6.3e6,-.33,33.1e6),tk("strkBTC",579e3,-.35)],"other":oth}]+[{"chain_id":c,"usd":sm(*v),"tokens":[],"other":None} for c,v in small.items()]
props=[(1796135921,"Deprecate STONX: withdraw the DAO's STONX/USDG liquidity and convert holders to EKUBO","0x1"),(1794942613,"Establish a dedicated incentives fund","0x1"),(1793660762,"DAO-Owned EKUBO Liquidity and LP Incentive Campaigns",None),(1791815655,"Huff router incident settlement","0x1")]
def h(r):
    u=r.request.url
    ok=lambda o:r.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*'},body=json.dumps(o))
    if u.startswith('http://promo.test/'):
        n=u[len('http://promo.test/'):].split('?')[0].split('#')[0]
        f=ROOT/{'':'site/index.html','stage.html':'tools/video/stage.html','cut.png':'tools/video/cut.png'}.get(n,n)
        if n=='api/visits':return ok(READERS) if READERS else r.fulfill(status=503,body='{}')
        return r.fulfill(path=str(f)) if f.is_file() else r.abort()
    if 'volume/chart' in u:return ok({"dates":dates,"networks":nets})
    if 'tvl/chart' in u:return ok({"dates":dates,"networks":[{"chain_id":"0x1","usd":[19.0e6]*30}],"totals":{"tvlUsd":21.1e6,"tvlDeltaUsdYesterday":-278e3}})
    if 'revenue' in u:return ok({"revenueByToken_24h":[{"token":"0x1","revenue":"630000000","chain_id":"0x1"}]})
    if 'tokens/batch' in u:return ok([{"chain_id":"0x1","address":"0x1","symbol":"USDC","decimals":6,"usd_price":1}])
    if 'proposals' in u:return ok({"proposals":[{"id":"0x1","createdTime":a,"description":b,"executed_tx_hash":c} for a,b,c in props]})
    r.abort()

def page(p,w,hh):
    b=p.chromium.launch(channel='chrome');g=b.new_page(viewport=dict(width=w,height=hh))
    g.on('pageerror',lambda e:print('ERR',e));g.clock.set_fixed_time(NOW);g.route('**/*',lambda r:h(r));return b,g
