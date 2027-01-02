#!/usr/bin/env python3
"""Exercise an autonomous first arena battle through the actual browser UI.

Install playwright and its Chromium browser, then run:
  python tools/manager_smoke.py
  python tools/manager_smoke.py --hero hunter --tactic assault

CHROMIUM_BIN may point to an existing Chromium executable. The test uses
synthetic local saves only; it does not touch the player's real browser data.
"""
import argparse
import json
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HEROES = ["warrior", "hunter", "paladin", "mage", "dark", "spear"]

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hero", choices=HEROES, action="append")
    parser.add_argument("--tactic", choices=["balanced", "guard", "assault"], default="guard")
    parser.add_argument("--screenshots", type=Path)
    opt = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            kwargs = {"headless": True, "args": ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--disable-dev-shm-usage"]}
            if os.getenv("CHROMIUM_BIN"):
                kwargs["executable_path"] = os.environ["CHROMIUM_BIN"]
            browser = pw.chromium.launch(**kwargs)
            for cls in opt.hero or HEROES:
                page = browser.new_page(viewport={"width": 844, "height": 390}, has_touch=True, is_mobile=True, device_scale_factor=1)
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
                page.on("response", lambda r: errors.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)
                # The test controls time, but not combat, movement, enemy HP or decisions.
                seed = {"last": cls, "per": {cls: {"w": 0, "lv": 8, "S": {"ln": {"a0": 1}}}}}
                page.add_init_script('if(!localStorage.getItem("lihtarnytsia-rpg-4"))localStorage.setItem("lihtarnytsia-rpg-4",'+json.dumps(json.dumps(seed))+')')
                page.add_init_script("(()=>{const raf=requestAnimationFrame.bind(window);requestAnimationFrame=f=>f.name==='loop'?0:raf(f)})()")
                page.goto(f"http://127.0.0.1:{server.server_port}/?l", wait_until="domcontentloaded")
                page.wait_for_function('self.__g&&document.querySelector("#load.rdy")', timeout=220000)
                page.locator(f'[data-character="legacy-{cls}"]').first.tap(force=True)
                page.wait_for_function("self.__g?.on()", timeout=120000)
                if page.locator("#cine.on").count():
                    page.locator("#cs").dispatch_event("click")
                if page.locator("#where.on #whg").count():
                    page.locator("#whg").dispatch_event("click")
                page.wait_for_timeout(1200)
                page.locator("#bt").tap(force=True)
                page.wait_for_selector("#mgr.on")
                for index, count in [(0, 4), (1, 3)]:
                    for _ in range(count):
                        page.locator(f'#mgrStats [data-stat="{index}"]').tap()
                page.locator(f'#mgrTactic [data-tactic="{opt.tactic}"]').tap()
                page.locator("#mgrDungeon").tap()
                page.wait_for_selector("#wel.on")
                page.locator('#wl_ [data-t="a"]').tap()
                page.locator("#wlb_ button").filter(has_text="До бою").first.tap()
                page.evaluate("()=>{for(let i=0;i<120;i++)__g.step(1/30);__g.draw()}")
                assert page.evaluate("__g.WL.ar && document.querySelector('#ba').getAttribute('aria-pressed')==='true'")
                used = set()
                for _ in range(12):
                    result = page.evaluate("""()=>{const a=[];let min=__g.P.hp;for(let i=0;i<300;i++){__g.step(1/30);min=Math.min(min,__g.P.hp);for(const f of __g.SK.slice(1,5))if(f.t>0&&!a.includes(f.id))a.push(f.id);if(!['fight','wait','next'].includes(__g.WL.arena.ph))break}__g.draw();return {phase:__g.WL.arena.ph,hp:__g.P.hp,min,used:a,foes:__g.WL.arena.foes.map(e=>[e.hp,e.mx]),bag:__g.S.bag.length}}""")
                    used.update(result["used"])
                    if result["phase"] not in ["fight", "wait", "next"]:
                        break
                print(cls, opt.tactic, result, "used", sorted(used), "errors", errors, flush=True)
                assert result["phase"] in ("won", "end") and result["foes"] and all(f[0] <= 0 for f in result["foes"]), result
                assert used and result["bag"] == 0 and not errors, (used, result, errors)
                if opt.screenshots:
                    opt.screenshots.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=str(opt.screenshots / f"{cls}-{opt.tactic}.png"))
                page.close()
            browser.close()
    finally:
        server.shutdown()

if __name__ == "__main__":
    main()
