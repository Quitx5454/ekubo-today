"""film.py stills 5.8 12.9   draws those seconds as pictures into tools/out
film.py run 0 855 v.mp4     films those frames, 30 a second"""
import sys,subprocess,time,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent))
import mock
from playwright.sync_api import sync_playwright
OUT=mock.ROOT/'tools/out';OUT.mkdir(exist_ok=True)
if __name__=='__main__':
    with sync_playwright() as p:
        b,g=mock.page(p,1920,1080);g.goto('http://promo.test/stage.html');g.evaluate('ready()')
        if sys.argv[1]=='stills':
            for t in map(float,sys.argv[2:]):
                g.evaluate(f'seek({t})');g.screenshot(path=OUT/f'st_{t:05.2f}.jpg',type='jpeg',quality=85)
        else:
            a,z,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
            f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-r','30',str(OUT/('tmp_'+o))],stdin=subprocess.PIPE)
            t0=time.time()
            for i in range(a,z):
                g.evaluate(f'seek({i/30})');f.stdin.write(g.screenshot(type='jpeg',quality=92))
            f.stdin.close();rc=f.wait();print(o,rc,round(time.time()-t0))
            if rc==0:(OUT/('tmp_'+o)).rename(OUT/o)
        b.close()
