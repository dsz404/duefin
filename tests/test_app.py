"""Browser tests for Duefin. Run:  python3 tests/test_app.py
Needs Playwright (pip install playwright) and a Chrome/Chromium. Set CHROME_PATH to use a specific browser."""
import asyncio, json, os, sys, pathlib, tempfile
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
FAILS = []
def chk(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond: FAILS.append(name)

async def fill_invoice(pg, client="Alice Ltd", desc="Design work", rate="125"):
    await pg.fill("#bizName", "Sam Studio")
    await pg.fill("#clientName", client)
    await pg.locator("#items [data-k=desc]").first.fill(desc)
    await pg.locator("#items [data-k=rate]").first.fill(rate)

async def download_pdf(pg):
    async with pg.expect_download() as d:
        await pg.click("#saveBtn")
    dl = await d.value
    path = await dl.path()
    return dl.suggested_filename, pathlib.Path(path).read_bytes()

async def run():
    async with async_playwright() as p:
        kw = {"args": ["--no-sandbox"]}
        if os.environ.get("CHROME_PATH"): kw["executable_path"] = os.environ["CHROME_PATH"]
        elif os.path.exists("/usr/bin/google-chrome"): kw["executable_path"] = "/usr/bin/google-chrome"
        b = await p.chromium.launch(**kw)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True)
        pg = await ctx.new_page()
        errs, reqs = [], []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("request", lambda r: reqs.append(r.url) if not r.url.startswith(("file:", "data:", "blob:")) else None)
        await pg.goto(URL)

        # ---- privacy / hardening ----
        csp = await pg.evaluate("document.querySelector('meta[http-equiv=Content-Security-Policy]').content")
        chk("CSP blocks all connections", "connect-src 'none'" in csp and "default-src 'none'" in csp and "base-uri 'none'" in csp)
        chk("referrer meta is no-referrer", await pg.evaluate("document.querySelector('meta[name=referrer]').content") == "no-referrer")
        blocked = await pg.evaluate("fetch('https://example.com').then(()=>false,()=>true)")
        chk("page cannot fetch other sites", blocked is True)
        errs.clear()   # that blocked fetch logs an expected CSP error; ignore it
        body = await pg.evaluate("document.documentElement.innerText + document.title")
        for word in ["Gumroad", "Inkvoice", "license key", "Unlock Pro", "[OWNER", "[SUPPORT"]:
            chk("no leftover text: " + word, word.lower() not in body.lower())
        chk("brand is Duefin", (await pg.inner_text(".brand")) == "Duefin")
        for h in ["privacy", "storage", "terms", "licenses"]:
            chk("legal section exists: " + h, await pg.locator("details#" + h).count() == 1)
        chk("old Pro elements are gone", await pg.locator("#proBtn, #proModal, #verifyBtn, #histFree, .protag").count() == 0)

        # ---- credit line ----
        await fill_invoice(pg)
        chk("credit line shown in preview by default", await pg.is_visible("#madeWith"))
        await pg.uncheck("#autoClear")
        name, pdf = await download_pdf(pg)
        chk("PDF made", pdf.startswith(b"%PDF"))
        chk("PDF has the credit line by default", b"Made with Duefin" in pdf)
        await pg.uncheck("#creditOn")
        chk("credit hidden in preview when switched off", not await pg.is_visible("#madeWith"))
        name, pdf = await download_pdf(pg)
        chk("PDF has no credit line when switched off", b"Made with" not in pdf)
        await pg.reload()
        chk("credit choice survives reload", not await pg.is_checked("#creditOn"))
        await pg.check("#creditOn")
        await pg.reload()
        chk("credit back on after re-checking", await pg.is_checked("#creditOn"))

        # ---- saved invoices (free) ----
        chk("saved-invoice switches are visible without any unlock", await pg.is_visible("#keepOn") and await pg.is_visible("#rememberOn"))
        await pg.check("#keepOn"); await pg.check("#rememberOn")
        await pg.check("#autoClear")
        await fill_invoice(pg, client="Keep Me Inc")
        name, pdf = await download_pdf(pg)
        hist = await pg.evaluate("JSON.parse(localStorage.getItem('qb_history')||'[]')")
        chk("invoice saved to history", len(hist) == 1 and hist[0]["data"]["clientName"] == "Keep Me Inc")
        chk("form cleared after download", await pg.input_value("#clientName") == "")
        await pg.reload()
        chk("history survives reload", await pg.locator("#histList li").count() == 1)
        chk("details remembered after reload", await pg.input_value("#bizName") == "Sam Studio")
        chk("next invoice number continues", (await pg.input_value("#invNum")).endswith("002"))

        # ---- backup export / import ----
        async with pg.expect_download() as d:
            await pg.click("#exportBtn")
        dl = await d.value
        chk("backup file is named duefin-backup-...", dl.suggested_filename.startswith("duefin-backup-") and dl.suggested_filename.endswith(".json"))
        data = json.loads(pathlib.Path(await dl.path()).read_text())
        chk("backup says app=duefin and holds 1 invoice", data["app"] == "duefin" and len(data["invoices"]) == 1)
        tmp = pathlib.Path(tempfile.mkdtemp())
        async def try_import(app_tag, ids):
            f = tmp / (app_tag + ".json")
            inv = []
            for i in ids:
                inv.append({"id": "imp" + str(i), "saved": "2026-01-0%dT00:00:00.000Z" % i, "data": dict(hist[0]["data"], clientName="Imported " + str(i), invNum="INV-9%02d" % i)})
            f.write_text(json.dumps({"app": app_tag, "version": 1, "invoices": inv}))
            before = await pg.locator("#histList li").count()
            await pg.set_input_files("#importFile", str(f))
            await pg.wait_for_timeout(300)
            return await pg.locator("#histList li").count() - before
        chk("import of an older Inkvoice backup works", await try_import("inkvoice", [1]) == 1)
        chk("import of an older Billpad backup works", await try_import("billpad", [2]) == 1)
        chk("import of a Duefin backup works", await try_import("duefin", [3]) == 1)
        chk("import of an older Dorsal backup works", await try_import("dorsal", [5]) == 1)
        chk("import of someone else's file is refused", await try_import("other-app", [4]) == 0)

        # ---- own reminder wording (free) ----
        await pg.fill("#clientName", "Wording Client")
        await pg.locator("#items [data-k=rate]").first.fill("50")
        await pg.evaluate("document.getElementById('remindSec') && (document.getElementById('remindSec').open = true)")
        await pg.fill("#remMsg", "Hi there, a friendly nudge about the bill. Many thanks!")
        await pg.click("#remSave")
        custom = await pg.evaluate("JSON.parse(localStorage.getItem('qb_custom')||'null')")
        chk("own wording saved without any unlock", bool(custom) and len(custom.get("items", [])) == 1)
        chk("no upgrade popup appeared", await pg.locator(".modal.show").count() == 0)

        # ---- cookies and storage keys ----
        chk("no cookies", await ctx.cookies() == [] and await pg.evaluate("document.cookie") == "")
        keys = await pg.evaluate("Object.keys(localStorage).concat(Object.keys(sessionStorage))")
        chk("only qb_* storage keys are used: %s" % sorted(set(keys)), all(k.startswith("qb_") for k in keys))

        # ---- nothing sent anywhere ----
        chk("no network requests were made", not reqs)
        if reqs: print(reqs[:5])
        chk("no console or page errors", not errs)
        if errs: print(errs[:5])
        await b.close()

asyncio.run(run())
print("\n%d failure(s)" % len(FAILS))
sys.exit(1 if FAILS else 0)
