import os,http.server,threading,functools,json
from playwright.sync_api import sync_playwright
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;os.makedirs(ROOT/'tests/out',exist_ok=True);os.chdir(ROOT/'tests/out')
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=str(ROOT/'site'),**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME') or None);pg=b.new_page(viewport={'width':720,'height':900});err=[]
    pg.on('pageerror',lambda e:err.append(str(e)));pg.goto('http://127.0.0.1:8123/',wait_until='load')
    U='http://127.0.0.1:8123/'
    # check lengths of hooks vs strokes; auto-draw every char with real reference
    def trace(sel='#dp svg'):
        # draw remaining strokes from data by real pointer events
        k=pg.evaluate("document.querySelector('#q h2')?.textContent||''")
    pg.screenshot(path='s1.png')
    # full session loop, answering correctly where possible
    data=json.load(open('../../src/data.json'))
    pg.evaluate("window.pts=(d)=>{const e=document.createElementNS('http://www.w3.org/2000/svg','path');e.setAttribute('d',d);const T=e.getTotalLength(),r=document.querySelector('#dp svg').getBoundingClientRect();return Array.from({length:16},(_,i)=>{const q=e.getPointAtLength(T*i/15);return[r.left+q.x/109*r.width,r.top+q.y/109*r.height]})};0")
    def drawk(k,rev=False):
        pg.evaluate("document.querySelector('#dp svg').scrollIntoView({block:'center'})")
        for d in data['strokes'][k]:
            P=pg.evaluate("d=>pts(d)",d)
            if rev:P=P[::-1]
            pg.mouse.move(*P[0]);pg.mouse.down()
            for x in P[1:]:pg.mouse.move(*x)
            pg.mouse.up()
            if rev:return
        
    def session(tag):
        pg.click('[data-a=start]');log=[]
        for n in range(60):
            if pg.query_selector('.ses.q'):break
            h=pg.evaluate("document.querySelector('#q h2,#q h1').textContent");log.append(h)
            if h.startswith('Trace'):
                k=h.split()[1][0]
                if n<3:drawk(k,True);log.append(pg.inner_text('.msg'));pg.screenshot(path='s2.png')
                drawk(k)
            elif h.startswith('Draw'):
                pg.click('[data-p=hint]')
                pg.evaluate("0");R=h.split()[1];ks=[k for k in data['strokes'] if pg.evaluate("0")==1] ;log.append('draw step');pg.click('[data-a=stop]');break
            elif pg.query_selector('#ty'):pg.fill('#ty','zz');pg.click('#tf .go')
            elif pg.query_selector('#q [data-o]'):pg.click('#q [data-o="0"]')
            elif pg.query_selector('#q [data-c]'):pg.click('#q [data-c="0"]')
            if pg.query_selector('#fb .fb') and n==4:pg.screenshot(path=f's3{tag}.png')
            pg.click('.go[data-a=next]')
        print(log);print(pg.inner_text('.ses'));pg.click('[data-a=home]')
    session('a')
    pg.click('[data-a=mark]')
    for r in pg.query_selector_all('.lab')[:0]:pass
    for i in range(6):pg.locator('.lab').nth(i).click()
    pg.click('[data-a=mdone]');pg.screenshot(path='s4.png');session('b')
    # every kana page + freehand from memory
    bad=[]
    ks=list(data['strokes'])
    for i,k in enumerate(ks):
        pg.goto(U+f'#kana-{i}');pg.wait_for_selector('#G')
        np=len(pg.query_selector_all('.parts li'));
        if np!=len(data['strokes'][k]):bad.append((k,'parts',np))
        pg.click('[data-a=try]');drawk(k);m=pg.inner_text('.msg')
        if m!='Done.':bad.append((k,m))
        if i in(0,2,50):
            pg.screenshot(path=f's5_{i}.png')
    print('bad',bad)
    for v in['twins','switches','words']:
        pg.goto(U+'#'+v);pg.wait_for_timeout(300);pg.screenshot(path=f's6{v}.png')
    pg.set_viewport_size({'width':375,'height':800})
    for v in['map','twins','switches','words','settings','kana-7']:
        pg.goto(U+'#'+v);pg.wait_for_timeout(200);w=pg.evaluate('document.documentElement.scrollWidth');print(v,w)
        if v in('map','kana-7'):pg.screenshot(path=f's7{v}.png')
    pg.emulate_media(color_scheme='dark');pg.goto(U+'#map');pg.wait_for_timeout(200);pg.screenshot(path='s8.png')
    # audio play
    print(pg.evaluate("(async()=>{const b=await(await fetch('sounds.mp3')).arrayBuffer();const a=new OfflineAudioContext(1,1,44100);return (await a.decodeAudioData(b)).duration})()"))
    print('errors',err)
    assert not bad and not err
