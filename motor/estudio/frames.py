import sys,asyncio,subprocess
from playwright.async_api import async_playwright
async def main(ts,outdir=None,video=None,fps=30,dur=None):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file:///home/claude/motion/estudio_build.html'); await pg.wait_for_timeout(800)
        if video:
            n=int(round(dur*fps))
            enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate',str(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',video],stdin=subprocess.PIPE)
            for i in range(n):
                await pg.evaluate(f'render({i/fps})')
                enc.stdin.write(await pg.screenshot(type='jpeg',quality=92))
                if i%150==0: print(i,n,flush=True)
            enc.stdin.close(); enc.wait()
        else:
            for t in ts:
                await pg.evaluate(f'render({t})')
                await pg.screenshot(path=f'{outdir}/t_{t:05.1f}.jpg',type='jpeg',quality=85)
        await b.close()
if sys.argv[1]=='video': asyncio.run(main([],video=sys.argv[2],dur=float(sys.argv[3])))
else: asyncio.run(main([float(x) for x in sys.argv[2:]],outdir=sys.argv[1]))
