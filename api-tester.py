#!/usr/bin/env python3
"""
API Tester - private local helper
==================================
Run this once and it opens the API Tester in your browser. It also acts as a
private forwarder so you can call ANY api (internal, secure, or public) with no
"CORS" / browser-blocking errors. Your requests and secret keys go straight from
your computer to the API - nothing passes through any third-party service.

HOW TO RUN (macOS / Linux):
    1. Open the Terminal app.
    2. Type:  python3 api-tester.py    (drag the file in after "python3 " if unsure of the path)
    3. Press Enter. Your browser opens automatically. Leave the Terminal window open while you work.
    4. When you're done, click Quit or close the browser tab. The helper stops by itself.

Requires Python 3. If a Mac offers to install "Command Line Tools", accept it.
On Windows, run:  python api-tester.py

For servers with self-signed / internal certificates, add --insecure at the end.
"""
import base64, json, secrets, select, ssl, sys, webbrowser, socket, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import urllib.request, urllib.error, urllib.parse

HTML = r'''<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>API Tester</title>
<style>
  :root{
    --accent:#6366f1; --accent-hover:#5457e5; --accent-press:#4649d0;
    --accent-soft:rgba(99,102,241,.12); --accent-ring:rgba(99,102,241,.35);
    --green:#22c55e; --amber:#f59e0b; --blue:#3b82f6; --purple:#a855f7; --red:#ef4444;
    --radius:10px; --radius-sm:8px; --radius-lg:14px;
    --mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
    --sans:"Inter",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
    --ease:cubic-bezier(.4,0,.2,1);
  }
  html[data-theme="dark"]{
    --bg:#08090a; --bg-grad:radial-gradient(1200px 600px at 50% -10%,rgba(99,102,241,.06),transparent 70%);
    --panel:#0f1011; --panel-2:#161719; --elevated:#1b1c1f; --input:#141517;
    --line:#232427; --line-2:#2c2d31; --line-strong:#37383d;
    --text:#f2f3f5; --text-2:#c8cace; --muted:#8b8f98; --faint:#5c5f66;
    --shadow:0 1px 2px rgba(0,0,0,.4),0 8px 24px rgba(0,0,0,.24);
    --shadow-sm:0 1px 2px rgba(0,0,0,.3);
    --jk:#7dd3fc; --js:#a5d6a7; --jn:#fcd34d; --jb:#c4b5fd; --jnull:#f0abfc;
  }
  html[data-theme="light"]{
    --bg:#fafafb; --bg-grad:radial-gradient(1200px 600px at 50% -10%,rgba(99,102,241,.07),transparent 70%);
    --panel:#ffffff; --panel-2:#f6f7f9; --elevated:#ffffff; --input:#ffffff;
    --line:#e8eaed; --line-2:#e0e2e6; --line-strong:#d2d5da;
    --text:#15171a; --text-2:#3d4046; --muted:#6b7078; --faint:#9aa0a8;
    --shadow:0 1px 2px rgba(15,17,20,.06),0 8px 24px rgba(15,17,20,.06);
    --shadow-sm:0 1px 2px rgba(15,17,20,.05);
    --jk:#0550ae; --js:#0a7d3e; --jn:#b45309; --jb:#6d28d9; --jnull:#a21caf;
  }
  *{box-sizing:border-box}
  html,body{margin:0;height:100%}
  body{background:var(--bg);background-image:var(--bg-grad);background-repeat:no-repeat;color:var(--text);
    font-family:var(--sans);font-size:14px;line-height:1.5;-webkit-font-smoothing:antialiased;letter-spacing:-.006em;
    transition:background-color .3s var(--ease),color .3s var(--ease)}
  button{font-family:inherit;cursor:pointer}
  input,select,textarea{font-family:inherit;font-size:14px;color:var(--text)}
  ::selection{background:var(--accent-soft)}
  ::-webkit-scrollbar{width:11px;height:11px}
  ::-webkit-scrollbar-thumb{background:var(--line-strong);border-radius:8px;border:3px solid transparent;background-clip:content-box}
  ::-webkit-scrollbar-thumb:hover{background:var(--muted);background-clip:content-box}

  /* topbar */
  .topbar{position:sticky;top:0;z-index:20;backdrop-filter:blur(12px);
    background:color-mix(in srgb,var(--bg) 78%,transparent);border-bottom:1px solid var(--line);
    transition:background-color .3s var(--ease),border-color .3s var(--ease)}
  .topbar .inner{max-width:1080px;margin:0 auto;padding:13px 24px;display:flex;align-items:center;gap:12px}
  .brand{display:flex;align-items:center;gap:11px}
  .mark{width:32px;height:32px;border-radius:9px;background:linear-gradient(140deg,var(--accent),var(--purple));
    display:flex;align-items:center;justify-content:center;box-shadow:0 2px 10px var(--accent-soft),inset 0 1px 0 rgba(255,255,255,.2)}
  .mark svg{width:18px;height:18px}
  .brand h1{font-size:15px;margin:0;font-weight:600;letter-spacing:-.01em}
  .brand .tag{font-size:11px;color:var(--muted);font-weight:450;margin-top:-1px}
  .spacer{flex:1}
  .icon-btn{width:36px;height:36px;border-radius:9px;border:1px solid var(--line);background:var(--panel);
    color:var(--text-2);display:inline-flex;align-items:center;justify-content:center;transition:.15s var(--ease)}
  .icon-btn:hover{background:var(--panel-2);color:var(--text);border-color:var(--line-strong)}
  .icon-btn svg{width:17px;height:17px}

  .wrap{max-width:1080px;margin:0 auto;padding:26px 24px 80px}
  .lead{margin:2px 0 22px}
  .lead h2{font-size:22px;margin:0 0 5px;font-weight:650;letter-spacing:-.02em}
  .lead p{margin:0;color:var(--muted);font-size:13.5px;max-width:620px}
  .lead .ok-dot{display:none;color:var(--green);font-weight:550}

  .card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius-lg);
    margin-bottom:16px;box-shadow:var(--shadow-sm);overflow:hidden;transition:border-color .2s var(--ease)}
  .card:hover{border-color:var(--line-2)}
  .card .hd{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:15px 18px;border-bottom:1px solid var(--line)}
  .card .hd h3{font-size:13px;margin:0;font-weight:600;letter-spacing:.01em}
  .card .hd .muted{color:var(--muted);font-size:12px;font-weight:450}
  .card .bd{padding:18px}

  .label{display:block;font-size:11px;color:var(--muted);margin-bottom:7px;font-weight:550;letter-spacing:.02em}

  /* buttons */
  .btn{border:1px solid var(--line-2);background:var(--panel-2);color:var(--text);border-radius:var(--radius-sm);
    padding:0 15px;height:40px;font-weight:550;font-size:13px;display:inline-flex;align-items:center;gap:7px;
    justify-content:center;transition:.14s var(--ease);white-space:nowrap;letter-spacing:-.01em}
  .btn:hover{border-color:var(--line-strong);background:var(--elevated)}
  .btn:active{transform:translateY(.5px)}
  .btn svg{width:15px;height:15px;flex-shrink:0}
  .btn.sm{height:32px;padding:0 11px;font-size:12px;border-radius:7px}
  .btn.ghost{background:transparent;border-color:transparent;color:var(--muted)}
  .btn.ghost:hover{background:var(--panel-2);color:var(--text);border-color:transparent}
  .btn.primary{background:var(--accent);border-color:transparent;color:#fff;box-shadow:0 1px 2px rgba(0,0,0,.15),0 2px 8px var(--accent-soft)}
  .btn.primary:hover{background:var(--accent-hover)}
  .btn.primary:active{background:var(--accent-press)}
  .btn:disabled{opacity:.55;cursor:default;transform:none}
  .kbd{font-family:var(--mono);font-size:10.5px;padding:2px 5px;border-radius:5px;background:rgba(255,255,255,.16);
    border:1px solid rgba(255,255,255,.14);line-height:1;margin-left:2px}

  /* inputs */
  .in{width:100%;height:42px;background:var(--input);border:1px solid var(--line-2);border-radius:var(--radius-sm);
    color:var(--text);padding:0 13px;transition:.14s var(--ease);font-size:13px}
  .in:hover{border-color:var(--line-strong)}
  .in:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-ring)}
  .in::placeholder{color:var(--faint)}
  textarea.in{padding:12px 13px;min-height:52px;resize:vertical;line-height:1.6}
  .mono{font-family:var(--mono);font-size:12.5px;letter-spacing:-.01em}
  select.in{appearance:none;-webkit-appearance:none;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%238b8f98' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E");
    background-repeat:no-repeat;background-position:right 12px center;padding-right:34px}

  /* curl box */
  .curl-row{display:flex;gap:11px;align-items:stretch}
  .curl-row textarea{flex:1;max-height:180px;font-family:var(--mono);font-size:12.5px}
  .curl-actions{display:flex;flex-direction:column;gap:8px;min-width:118px}

  /* request line */
  .req-line{display:flex;gap:10px;align-items:stretch;flex-wrap:wrap}
  .method-wrap{position:relative;flex-shrink:0}
  select.method{appearance:none;-webkit-appearance:none;background:var(--input);border:1px solid var(--line-2);
    border-radius:var(--radius-sm);font-weight:650;padding:0 36px 0 30px;height:42px;font-size:13px;
    font-family:var(--mono);letter-spacing:.02em;transition:.14s var(--ease);cursor:pointer}
  select.method:hover{border-color:var(--line-strong)}
  select.method:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-ring)}
  .method-dot{position:absolute;left:13px;top:50%;transform:translateY(-50%);width:8px;height:8px;border-radius:50%;pointer-events:none;transition:.2s}
  .method-wrap::after{content:"";position:absolute;right:14px;top:50%;transform:translateY(-50%);width:9px;height:9px;
    border-right:2px solid var(--muted);border-bottom:2px solid var(--muted);rotate:45deg;margin-top:-3px;pointer-events:none}
  input.url{flex:1;min-width:220px;font-family:var(--mono);font-size:13px}

  /* tabs */
  .tabs{display:flex;gap:2px;border-bottom:1px solid var(--line);padding:0 10px;flex-wrap:wrap;position:relative}
  .tab{background:transparent;border:none;color:var(--muted);padding:13px 13px;font-size:13px;font-weight:550;
    position:relative;transition:color .15s var(--ease);letter-spacing:-.01em}
  .tab:hover{color:var(--text-2)}
  .tab.active{color:var(--text)}
  .tab::after{content:"";position:absolute;left:10px;right:10px;bottom:-1px;height:2px;background:var(--accent);
    border-radius:2px;transform:scaleX(0);transition:transform .2s var(--ease)}
  .tab.active::after{transform:scaleX(1)}
  .count{display:inline-flex;min-width:17px;height:17px;padding:0 5px;border-radius:9px;background:var(--panel-2);
    color:var(--muted);font-size:10.5px;align-items:center;justify-content:center;margin-left:6px;font-weight:600;
    font-family:var(--mono);border:1px solid var(--line-2);transition:.15s}
  .tab.active .count{background:var(--accent-soft);color:var(--accent);border-color:transparent}
  html[data-theme="light"] .tab.active .count{color:var(--accent-press)}
  .tabpane{display:none;padding:18px;animation:fade .22s var(--ease)}
  .tabpane.active{display:block}
  @keyframes fade{from{opacity:0;transform:translateY(3px)}to{opacity:1;transform:none}}

  .hint{color:var(--muted);font-size:12.5px;margin:0 0 15px;line-height:1.55}
  .hint b,.hint code{color:var(--text-2);font-weight:550}
  .hint code{font-family:var(--mono);font-size:11.5px;background:var(--panel-2);padding:1px 5px;border-radius:5px}

  /* key-value editor */
  .kv-head,.kv-row{display:grid;grid-template-columns:24px 1fr 1fr 32px;gap:9px;align-items:center}
  .kv-head{color:var(--faint);font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;margin-bottom:9px;font-weight:600}
  .kv-row{margin-bottom:8px;animation:fade .18s var(--ease)}
  .kv-row .in{height:38px;font-family:var(--mono);font-size:12.5px}
  .kv-chk{display:flex;align-items:center;justify-content:center}
  .kv-chk input{width:15px;height:15px;accent-color:var(--accent);cursor:pointer}
  .kv-del{background:transparent;border:none;color:var(--faint);border-radius:7px;height:34px;width:32px;
    display:inline-flex;align-items:center;justify-content:center;transition:.14s}
  .kv-del svg{width:15px;height:15px}
  .kv-del:hover{color:var(--red);background:var(--panel-2)}
  .add-row{margin-top:3px}
  .row-btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:3px}

  .field{margin-bottom:15px}
  .grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}

  /* segmented control */
  .seg{display:inline-flex;background:var(--panel-2);border:1px solid var(--line-2);border-radius:9px;padding:3px;gap:2px;flex-wrap:wrap}
  .seg button{background:transparent;border:none;color:var(--muted);padding:6px 13px;border-radius:6px;font-size:12.5px;
    font-weight:550;transition:.14s var(--ease);letter-spacing:-.01em}
  .seg button:hover{color:var(--text)}
  .seg button.active{background:var(--elevated);color:var(--text);box-shadow:var(--shadow-sm)}
  html[data-theme="dark"] .seg button.active{background:var(--line-2)}
  .body-toolbar{display:flex;gap:10px;margin-bottom:12px;align-items:center;flex-wrap:wrap}
  textarea.body{min-height:210px;font-family:var(--mono);font-size:12.5px;line-height:1.6}

  /* switch */
  .switch{display:inline-flex;align-items:center;gap:11px;cursor:pointer;user-select:none}
  .switch input{display:none}
  .track{width:38px;height:22px;border-radius:22px;background:var(--line-strong);position:relative;transition:.2s var(--ease);flex-shrink:0}
  .knob{position:absolute;top:2px;left:2px;width:18px;height:18px;border-radius:50%;background:#fff;transition:.2s var(--ease);box-shadow:0 1px 3px rgba(0,0,0,.3)}
  .switch input:checked + .track{background:var(--accent)}
  .switch input:checked + .track .knob{left:18px}

  /* response */
  .resp-empty{color:var(--muted);text-align:center;padding:52px 18px}
  .resp-empty .ic{width:44px;height:44px;margin:0 auto 14px;color:var(--faint);opacity:.7}
  .resp-empty .ic svg{width:44px;height:44px}
  .resp-empty p{margin:0;font-size:13px}
  .statusbar{display:flex;align-items:center;gap:14px;flex-wrap:wrap;padding:14px 18px;border-bottom:1px solid var(--line)}
  .pill{display:inline-flex;align-items:center;gap:7px;font-weight:600;font-size:12.5px;padding:5px 11px;border-radius:8px;font-family:var(--mono)}
  .pill .d{width:7px;height:7px;border-radius:50%}
  .pill.ok{background:color-mix(in srgb,var(--green) 14%,transparent);color:var(--green)}
  .pill.ok .d{background:var(--green)}
  .pill.warn{background:color-mix(in srgb,var(--amber) 16%,transparent);color:var(--amber)}
  .pill.warn .d{background:var(--amber)}
  .pill.err{background:color-mix(in srgb,var(--red) 14%,transparent);color:var(--red)}
  .pill.err .d{background:var(--red)}
  .meta{color:var(--muted);font-size:12.5px;display:inline-flex;align-items:center;gap:6px}
  .meta svg{width:13px;height:13px;opacity:.8}
  .meta b{color:var(--text-2);font-weight:600;font-family:var(--mono)}
  pre.out{margin:0;padding:18px;font-family:var(--mono);font-size:12.5px;line-height:1.6;white-space:pre-wrap;
    word-break:break-word;max-height:540px;overflow:auto}
  .banner{padding:15px 18px;margin:18px;border-radius:var(--radius);font-size:12.5px;line-height:1.7}
  .banner.err{background:color-mix(in srgb,var(--red) 8%,var(--panel));border:1px solid color-mix(in srgb,var(--red) 30%,transparent)}
  .banner.err b{color:var(--red)}
  .banner .tech{color:var(--faint);margin-top:10px;display:block}

  .spin{display:inline-block;width:15px;height:15px;border:2px solid rgba(255,255,255,.3);border-top-color:#fff;border-radius:50%;animation:sp .7s linear infinite}
  .spin.dark{border-color:var(--line-strong);border-top-color:var(--accent)}
  @keyframes sp{to{transform:rotate(360deg)}}

  .j-key{color:var(--jk)}.j-str{color:var(--js)}.j-num{color:var(--jn)}.j-bool{color:var(--jb)}.j-null{color:var(--jnull)}

  /* history */
  .hist-item{display:flex;align-items:center;gap:11px;padding:10px 12px;border:1px solid var(--line);border-radius:9px;
    margin-bottom:8px;cursor:pointer;background:var(--panel-2);transition:.14s var(--ease)}
  .hist-item:hover{border-color:var(--accent);background:var(--elevated);transform:translateX(2px)}
  .hist-m{font-weight:700;font-size:10.5px;padding:3px 7px;border-radius:6px;min-width:52px;text-align:center;
    font-family:var(--mono);letter-spacing:.02em}
  .hist-u{font-family:var(--mono);font-size:12px;color:var(--text-2);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1}
  .hist-arrow{color:var(--faint);flex-shrink:0}.hist-arrow svg{width:14px;height:14px}
  .m-GET{color:var(--green);background:color-mix(in srgb,var(--green) 14%,transparent)}
  .m-POST{color:var(--amber);background:color-mix(in srgb,var(--amber) 16%,transparent)}
  .m-PUT{color:var(--blue);background:color-mix(in srgb,var(--blue) 15%,transparent)}
  .m-PATCH{color:var(--purple);background:color-mix(in srgb,var(--purple) 15%,transparent)}
  .m-DELETE{color:var(--red);background:color-mix(in srgb,var(--red) 14%,transparent)}
  .m-HEAD,.m-OPTIONS{color:var(--muted);background:var(--panel)}

  .toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%) translateY(16px);background:var(--elevated);
    border:1px solid var(--line-2);color:var(--text);padding:11px 17px;border-radius:10px;font-size:13px;font-weight:500;
    opacity:0;transition:.22s var(--ease);pointer-events:none;z-index:50;box-shadow:var(--shadow);display:flex;align-items:center;gap:9px}
  .toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
  .toast svg{width:16px;height:16px;color:var(--accent)}

  .foot{color:var(--faint);font-size:11.5px;text-align:center;margin-top:30px;line-height:1.8}
  .foot svg{width:12px;height:12px;vertical-align:-2px;margin-right:3px}
  @media(max-width:640px){.grid2{grid-template-columns:1fr}.wrap{padding:20px 16px 60px}.curl-row{flex-direction:column}.curl-actions{flex-direction:row;min-width:0}.curl-actions .btn{flex:1}}
</style>
</head>
<body>
<div class="topbar">
  <div class="inner">
    <div class="brand">
      <div class="mark">
        <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2L4.5 12.5H11l-1 9.5L19.5 11H13z" fill="#fff" stroke="none"/></svg>
      </div>
      <div>
        <h1>API Tester</h1>
        <div class="tag">Run &amp; test any API — no code needed</div>
      </div>
    </div>
    <div class="spacer"></div>
    <button class="btn sm" id="secretsBtn">Show secrets</button>
    <button class="btn sm" id="quitBtn">Quit</button>
    <button class="icon-btn" id="themeToggle" title="Switch theme" aria-label="Switch theme"></button>
  </div>
</div>

<div class="wrap">
  <div class="lead">
    <h2>Build a request</h2>
    <p id="subtitle">Fill in the fields below, or paste a cURL command and let it fill everything in for you. Then hit Send.</p>
  </div>

  <!-- cURL paste -->
  <div class="card">
    <div class="hd">
      <h3>Paste a cURL command <span class="muted">— optional shortcut</span></h3>
      <button class="btn ghost sm" id="curlExample">Try an example</button>
    </div>
    <div class="bd">
      <div class="curl-row">
        <textarea class="in" id="curlInput" placeholder="curl https://api.example.com/users -H 'Authorization: Bearer TOKEN' -d '{&quot;name&quot;:&quot;Sam&quot;}'"></textarea>
        <div class="curl-actions">
          <button class="btn primary" id="curlFill">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 4.6L18.5 9.5 13.9 11.4 12 16l-1.9-4.6L5.5 9.5l4.6-1.9z"/><path d="M19 15l.7 1.7L21.4 17.5l-1.7.8L19 20l-.8-1.7-1.6-.8 1.6-.8z"/></svg>
            Autofill</button>
          <button class="btn ghost sm" id="curlClear">Clear</button>
        </div>
      </div>
      <p class="hint" style="margin:12px 0 0">Grab it from your browser's network tab, Postman, or a developer, then hit Autofill — every field below fills in automatically.</p>
    </div>
  </div>

  <!-- request builder -->
  <div class="card">
    <div class="hd"><h3>Your request</h3></div>
    <div class="bd">
      <div class="req-line">
        <div class="method-wrap">
          <span class="method-dot" id="methodDot"></span>
          <select class="method" id="method">
            <option>GET</option><option>POST</option><option>PUT</option>
            <option>PATCH</option><option>DELETE</option><option>HEAD</option><option>OPTIONS</option>
          </select>
        </div>
        <input class="in url" id="url" placeholder="https://api.example.com/endpoint" spellcheck="false">
        <button class="btn primary" id="send" style="min-width:120px">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
          Send <span class="kbd" id="sendKbd">⌘↵</span></button>
      </div>
      <div class="row-btns" style="margin-top:10px">
        <button class="btn sm" id="copyCurl">Copy as cURL</button>
        <button class="btn ghost sm" id="copyCurlFull">Copy with secrets</button>
      </div>
    </div>

    <div class="tabs" id="reqTabs">
      <button class="tab active" data-pane="pParams">Parameters <span class="count" id="cParams">0</span></button>
      <button class="tab" data-pane="pHeaders">Headers <span class="count" id="cHeaders">0</span></button>
      <button class="tab" data-pane="pAuth">Auth</button>
      <button class="tab" data-pane="pBody">Body <span class="count" id="cBody" style="display:none">1</span></button>
      <button class="tab" data-pane="pOpts">Options</button>
    </div>

    <div class="tabpane active" id="pParams">
      <p class="hint">Extra bits added to the end of the web address, like <code>?city=London&amp;units=metric</code>. Add them here instead of typing them by hand.</p>
      <div class="kv-head"><span></span><span>Name</span><span>Value</span><span></span></div>
      <div id="paramsRows"></div>
      <button class="btn ghost sm add-row" data-add="params">+ Add parameter</button>
    </div>

    <div class="tabpane" id="pHeaders">
      <p class="hint">Extra info sent with the request. Common ones: <code>Content-Type</code>, <code>Accept</code>. Auth headers are easier to set in the Auth tab.</p>
      <div class="kv-head"><span></span><span>Name</span><span>Value</span><span></span></div>
      <div id="headersRows"></div>
      <div class="row-btns">
        <button class="btn ghost sm" data-add="headers">+ Add header</button>
        <button class="btn ghost sm" id="hJson">+ Content-Type: JSON</button>
      </div>
    </div>

    <div class="tabpane" id="pAuth">
      <div class="field" style="max-width:360px">
        <label class="label">How does this API check who you are?</label>
        <select class="in" id="authType">
          <option value="none">No auth needed</option>
          <option value="bearer">Bearer Token (most common)</option>
          <option value="basic">Username &amp; Password (Basic)</option>
          <option value="apikey">API Key</option>
        </select>
      </div>
      <div id="authBearer" style="display:none">
        <div class="field"><label class="label">Token</label><input class="in mono" type="password" autocomplete="new-password" id="authToken" placeholder="Paste your token — the 'Bearer ' prefix is added for you" spellcheck="false"></div>
      </div>
      <div id="authBasic" style="display:none">
        <div class="grid2">
          <div class="field"><label class="label">Username</label><input class="in" type="text" id="basicUser" spellcheck="false"></div>
          <div class="field"><label class="label">Password</label><input class="in" type="password" id="basicPass"></div>
        </div>
      </div>
      <div id="authApiKey" style="display:none">
        <div class="grid2">
          <div class="field"><label class="label">Key name</label><input class="in mono" type="text" id="apiKeyName" placeholder="e.g. X-API-Key or api_key" spellcheck="false"></div>
          <div class="field"><label class="label">Key value</label><input class="in mono" type="password" autocomplete="new-password" id="apiKeyVal" placeholder="your key" spellcheck="false"></div>
        </div>
        <div class="field" style="max-width:260px"><label class="label">Send it as a…</label>
          <select class="in" id="apiKeyIn"><option value="header">Header</option><option value="query">Query parameter</option></select>
        </div>
      </div>
    </div>

    <div class="tabpane" id="pBody">
      <p class="hint">The data you're sending. Usually only needed for POST, PUT, or PATCH.</p>
      <div class="body-toolbar">
        <div class="seg" id="bodyType">
          <button class="active" data-bt="none">None</button>
          <button data-bt="json">JSON</button>
          <button data-bt="form">Form fields</button>
          <button data-bt="raw">Raw text</button>
        </div>
        <button class="btn ghost sm" id="fmtJson" style="display:none">Tidy up JSON</button>
      </div>
      <p id="bodyNone" class="hint" style="margin:0">No data will be sent with this request.</p>
      <textarea class="in body" id="bodyText" style="display:none" placeholder='{\n  "name": "Sam",\n  "email": "sam@example.com"\n}' spellcheck="false"></textarea>
      <div id="bodyForm" style="display:none">
        <div class="kv-head"><span></span><span>Field</span><span>Value</span><span></span></div>
        <div id="formRows"></div>
        <button class="btn ghost sm add-row" data-add="form">+ Add field</button>
      </div>
    </div>

    <div class="tabpane" id="pOpts">
      <div class="field" style="margin-bottom:20px">
        <label class="switch">
          <input type="checkbox" id="useProxy"><span class="track"><span class="knob"></span></span>
          <span style="font-weight:550">Use a helper to reach blocked public APIs</span>
        </label>
        <p class="hint" id="proxyHint" style="margin:10px 0 0">Some public websites block browser-based tools for security. Turn this on if a request fails with a "blocked" or "CORS" error. <b>Leave it off for your own internal APIs, localhost, or anything with private tokens</b> — the request would pass through a third-party service.</p>
      </div>
      <div class="field" style="max-width:240px;margin-bottom:0">
        <label class="label">Give up after (timeout)</label>
        <select class="in" id="timeout"><option value="10000">10 seconds</option><option value="30000" selected>30 seconds</option><option value="60000">60 seconds</option><option value="120000">2 minutes</option></select>
      </div>
    </div>
  </div>

  <!-- response -->
  <div class="card">
    <div class="hd"><h3>Response</h3><div style="display:flex;gap:8px" id="respActions"></div></div>
    <div id="respArea">
      <div class="resp-empty">
        <div class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 11a9 9 0 019 9M4 4a16 16 0 0116 16"/><circle cx="5" cy="19" r="1.5" fill="currentColor" stroke="none"/></svg></div>
        <p>Send a request and the reply will appear here.</p>
      </div>
    </div>
  </div>

  <!-- history -->
  <div class="card" id="histCard" style="display:none">
    <div class="hd"><h3>Recent requests <span class="muted">— click to reload</span></h3>
      <button class="btn ghost sm" id="histClear">Clear</button>
    </div>
    <div class="bd" id="histList"></div>
  </div>

  <div class="foot">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 018 0v4"/></svg>
    Everything runs privately in your browser — your tokens and data are never sent to us.<br>
    History is remembered while this tab is open.
  </div>
</div>
<div class="toast" id="toast"></div>

<script>
"use strict";
const $=id=>document.getElementById(id);
const el=(t,c)=>{const e=document.createElement(t);if(c)e.className=c;return e;};
const store={get(k){try{return localStorage.getItem(k)}catch(e){return null}},set(k,v){try{localStorage.setItem(k,v)}catch(e){}}};

function toast(msg,ok){const t=$("toast");t.innerHTML=(ok?'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5"/></svg>':"")+"<span>"+msg+"</span>";
  t.classList.add("show");clearTimeout(t._t);t._t=setTimeout(()=>t.classList.remove("show"),2200);}

/* ---------- theme ---------- */
const SUN='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
const MOON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1111.2 3a7 7 0 009.8 9.8z"/></svg>';
function applyTheme(t){document.documentElement.setAttribute("data-theme",t);$("themeToggle").innerHTML=t==="dark"?SUN:MOON;store.set("apitester-theme",t);}
applyTheme(store.get("apitester-theme")||"dark");
$("themeToggle").onclick=()=>applyTheme(document.documentElement.getAttribute("data-theme")==="dark"?"light":"dark");

/* ---------- method color dot ---------- */
const METHOD_COLORS={GET:"var(--green)",POST:"var(--amber)",PUT:"var(--blue)",PATCH:"var(--purple)",DELETE:"var(--red)",HEAD:"var(--muted)",OPTIONS:"var(--muted)"};
function updateMethodDot(){$("methodDot").style.background=METHOD_COLORS[$("method").value]||"var(--muted)";}
$("method").addEventListener("change",updateMethodDot);updateMethodDot();

/* ---------- key-value rows ---------- */
const TRASH='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14"/></svg>';
const SENSITIVE=/(auth(?!or(?!iz))|cookie|token|secret|passw|passphrase|passcode|^pass$|pwd|jwt|bearer|(api|access|private|client|subscription|encryption)[-_]?key|^key$|^sig$|signature|session|credential)/i;
// Any header not listed here is treated as a secret, because APIs invent their own key names.
const SAFE_HEADER=/^(accept(-.*)?|content-(type|length|language|encoding|disposition)|user-agent|referer|origin|host|connection|cache-control|pragma|dnt|priority|range|te|expect|if-.*|sec-(ch|fetch|gpc).*|upgrade-insecure-requests|x-requested-with)$/i;
const secretHeader=k=>!!k.trim()&&(SENSITIVE.test(k)||!SAFE_HEADER.test(k.trim()));
let showSecrets=false;
function maskSecrets(){
  document.querySelectorAll(".kv-row").forEach(r=>{const i=r.querySelectorAll("input");const hide=r.closest("#headersRows")?secretHeader(i[1].value):SENSITIVE.test(i[1].value);i[2].type=(!showSecrets&&hide)?"password":"text";});
  ["authToken","apiKeyVal","basicPass"].forEach(id=>$(id).type=showSecrets?"text":"password");
}
function makeKVRow(container,onChange,vals){
  vals=vals||{};
  const row=el("div","kv-row");
  const chkWrap=el("div","kv-chk");
  const chk=el("input");chk.type="checkbox";chk.checked=vals.on!==false;
  chkWrap.appendChild(chk);
  const k=el("input","in");k.type="text";k.placeholder="name";k.value=vals.k||"";
  const v=el("input","in");v.type="text";v.placeholder="value";v.value=vals.v||"";
  const del=el("button","kv-del");del.innerHTML=TRASH;del.title="Remove";
  del.onclick=()=>{row.remove();onChange();};
  [chk,k,v].forEach(i=>i.addEventListener("input",onChange));
  chk.addEventListener("change",onChange);
  row.append(chkWrap,k,v,del);
  container.appendChild(row);
  return row;
}
function readKV(container){
  const out=[];
  container.querySelectorAll(".kv-row").forEach(r=>{
    const ins=r.querySelectorAll("input");
    const on=ins[0].checked, k=ins[1].value.trim(), v=ins[2].value;
    if(k) out.push({on,k,v});
  });
  return out;
}
function countKV(container){return readKV(container).length;}

document.querySelectorAll("#reqTabs .tab").forEach(tab=>{
  tab.onclick=()=>{
    document.querySelectorAll("#reqTabs .tab").forEach(t=>t.classList.remove("active"));
    document.querySelectorAll("#pParams,#pHeaders,#pAuth,#pBody,#pOpts").forEach(p=>p.classList.remove("active"));
    tab.classList.add("active");$(tab.dataset.pane).classList.add("active");
  };
});

const paramsRows=$("paramsRows"),headersRows=$("headersRows"),formRows=$("formRows");
function refreshCounts(){maskSecrets();$("cParams").textContent=countKV(paramsRows);$("cHeaders").textContent=countKV(headersRows);}
document.querySelectorAll("[data-add]").forEach(b=>{
  b.onclick=()=>{const map={params:paramsRows,headers:headersRows,form:formRows};makeKVRow(map[b.dataset.add],refreshCounts);refreshCounts();};
});
makeKVRow(paramsRows,refreshCounts);makeKVRow(headersRows,refreshCounts);makeKVRow(formRows,refreshCounts);refreshCounts();

$("hJson").onclick=()=>{
  let has=false;
  headersRows.querySelectorAll(".kv-row").forEach(r=>{if(r.querySelectorAll("input")[1].value.toLowerCase()==="content-type")has=true;});
  if(!has) makeKVRow(headersRows,refreshCounts,{k:"Content-Type",v:"application/json"});
  refreshCounts();toast("Added Content-Type: application/json",true);
};

$("authType").onchange=()=>{
  const t=$("authType").value;
  $("authBearer").style.display=t==="bearer"?"":"none";
  $("authBasic").style.display=t==="basic"?"":"none";
  $("authApiKey").style.display=t==="apikey"?"":"none";
};

let bodyType="none";
document.querySelectorAll("#bodyType button").forEach(b=>{
  b.onclick=()=>{
    document.querySelectorAll("#bodyType button").forEach(x=>x.classList.remove("active"));
    b.classList.add("active");bodyType=b.dataset.bt;
    $("bodyNone").style.display=bodyType==="none"?"":"none";
    $("bodyText").style.display=(bodyType==="json"||bodyType==="raw")?"":"none";
    $("bodyForm").style.display=bodyType==="form"?"":"none";
    $("fmtJson").style.display=bodyType==="json"?"":"none";
    $("bodyText").placeholder=bodyType==="json"?'{\n  "name": "Sam"\n}':"Type any text to send…";
    $("cBody").style.display=bodyType==="none"?"none":"";
  };
});
$("fmtJson").onclick=()=>{
  try{$("bodyText").value=JSON.stringify(JSON.parse($("bodyText").value),null,2);toast("JSON tidied up",true);}
  catch(e){toast("That isn't valid JSON yet");}
};

/* ---------- cURL parser ---------- */
// Reads the inside of a bash $'...' string starting at i. Returns [text, position after the closing quote].
function readAnsiC(str,i){
  const ESC={n:"\n",t:"\t",r:"\r",a:"\x07",b:"\b",e:"\x1b",E:"\x1b",f:"\f",v:"\v"};
  let out="",bytes=[];
  const flush=()=>{if(bytes.length){out+=new TextDecoder().decode(new Uint8Array(bytes));bytes=[];}};
  while(i<str.length&&str[i]!=="'"){
    if(str[i]!=="\\"||i+1>=str.length){flush();out+=str[i++];continue;}
    const rest=str.slice(i+1,i+10);let m;
    if((m=/^x([0-9a-f]{1,2})/i.exec(rest))){bytes.push(parseInt(m[1],16));}
    else if((m=/^([0-7]{1,3})/.exec(rest))){bytes.push(parseInt(m[1],8)&255);}
    else{
      flush();
      if((m=/^u([0-9a-f]{1,4})/i.exec(rest))&&rest[0]==="u")out+=String.fromCharCode(parseInt(m[1],16));
      else if((m=/^U([0-9a-fA-F]{1,8})/.exec(rest))&&parseInt(m[1],16)<=0x10ffff)out+=String.fromCodePoint(parseInt(m[1],16));
      else{m=[rest[0]];out+=ESC[rest[0]]||(/['"\\?]/.test(rest[0])?rest[0]:"\\"+rest[0]);}
    }
    i+=1+m[0].length;
  }
  flush();
  return [out,i+1];
}
function tokenizeCurl(str){
  const toks=[];let i=0,cur="",q=null,has=false;
  str=str.replace(/\r\n/g,"\n");
  while(i<str.length){
    const c=str[i];
    if(q){
      if(c==="\\"&&q==='"'&&i+1<str.length){
        // Inside double quotes the shell only unescapes these; any other backslash is real data.
        const n=str[i+1];cur+=n==="\n"?"":/["\\$`]/.test(n)?n:c+n;i+=2;continue;}
      if(c===q){q=null;i++;continue;}
      cur+=c;i++;
    }else{
      if(c==="$"&&str[i+1]==="'"){const a=readAnsiC(str,i+2);cur+=a[0];i=a[1];has=true;continue;}
      if(c==="\\"&&str[i+1]==="\n"){if(has){toks.push(cur);cur="";has=false;}i+=2;continue;}
      if(c==="\\"&&i+1<str.length){cur+=str[i+1];has=true;i+=2;continue;}
      if(c==='"'||c==="'"){q=c;has=true;i++;continue;}
      if(/\s/.test(c)){if(has){toks.push(cur);cur="";has=false;}i++;continue;}
      cur+=c;has=true;i++;
    }
  }
  if(has)toks.push(cur);
  return toks;
}
function parseCurl(raw){
  raw=raw.trim();
  if(!raw) throw new Error("Nothing to read.");
  const toks=tokenizeCurl(raw);
  if(toks[0]&&toks[0].toLowerCase()==="curl")toks.shift();
  for(let j=0;j<toks.length;j++){const m=/^(-[XHdubAeF])(.+)$/.exec(toks[j]);if(m)toks.splice(j,1,m[1],m[2]);}
  const res={method:null,url:null,headers:[],data:null,form:[],user:null,json:null};
  for(let i=0;i<toks.length;i++){
    let t=toks[i];const next=()=>toks[++i];
    if(t==="-X"||t==="--request"){res.method=(next()||"").toUpperCase();}
    else if(t==="-H"||t==="--header"){res.headers.push(next()||"");}
    else if(t==="-A"||t==="--user-agent"){res.headers.push("User-Agent: "+(next()||""));}
    else if(t==="-e"||t==="--referer"){res.headers.push("Referer: "+(next()||""));}
    else if(t==="-u"||t==="--user"){res.user=next()||"";}
    else if(t==="-b"||t==="--cookie"){res.headers.push("Cookie: "+(next()||""));}
    else if(t==="--url"){res.url=next();}
    else if(t==="-d"||t==="--data"||t==="--data-raw"||t==="--data-ascii"||t==="--data-binary"){const v=next()||"";res.data=(res.data?res.data+"&":"")+v;}
    else if(t==="--data-urlencode"){let v=next()||"";const e=v.indexOf("=");v=e<0?encodeURIComponent(v):(e?v.slice(0,e+1):"")+encodeURIComponent(v.slice(e+1));res.data=(res.data?res.data+"&":"")+v;}
    else if(t==="--json"){res.json=next()||"";}
    else if(t==="-F"||t==="--form"){res.form.push(next()||"");}
    else if(t==="-G"||t==="--get"){res._get=true;}
    else if(t==="-I"||t==="--head"){res._head=true;}
    else if(/^-[sSLkvifgIG]{2,}$/.test(t)){if(t.includes("I"))res._head=true;if(t.includes("G"))res._get=true;}
    else if(t==="--compressed"||t==="-L"||t==="--location"||t==="-k"||t==="--insecure"||t==="-s"||t==="--silent"||t==="-i"||t==="--include"||t==="-v"||t==="--verbose"||t==="-f"||t==="--fail"){}
    else if(t==="-o"||t==="--output"||t==="-w"||t==="--write-out"||t==="--connect-timeout"||t==="--max-time"||t==="-m"){next();}
    else if(t.startsWith("--data")){const v=next()||"";res.data=(res.data?res.data+"&":"")+v;}
    else if(t.startsWith("-")){}
    else{ if(!res.url) res.url=t; }
  }
  if(res.form.length) throw new Error("File and multipart uploads (-F) aren't supported yet.");
  if(res.data&&res.data[0]==="@") throw new Error("Reading the body from a file (@) isn't supported. Paste the contents instead.");
  if(res.json!==null) res.headers.push("Accept: application/json");
  if(!res.url) throw new Error("Couldn't find a web address (URL) in that command.");
  return res;
}
function safeDecode(s){try{return decodeURIComponent(s)}catch(e){return s}}
function applyCurl(c){
  let method=c.method;
  if(!method){method=c._head?"HEAD":(c.json!==null||(c.data!==null&&!c._get)||c.form.length)?"POST":"GET";}
  $("method").value=["GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS"].includes(method)?method:"GET";
  updateMethodDot();

  let url=c.url, params=[];
  const qIdx=url.indexOf("?");
  if(qIdx>=0){
    const qs=url.slice(qIdx+1);url=url.slice(0,qIdx);
    qs.split("&").forEach(p=>{if(!p)return;const eq=p.indexOf("=");
      const k=eq<0?p:p.slice(0,eq),v=eq<0?"":p.slice(eq+1);
      params.push({k:safeDecode(k),v:safeDecode(v.replace(/\+/g,"%20"))});});
  }
  if(c._get&&c.data){c.data.split("&").forEach(p=>{const eq=p.indexOf("=");params.push({k:safeDecode(eq<0?p:p.slice(0,eq)),v:eq<0?"":safeDecode(p.slice(eq+1))});});c.data=null;}
  $("url").value=url;
  paramsRows.innerHTML="";
  if(params.length)params.forEach(p=>makeKVRow(paramsRows,refreshCounts,{k:p.k,v:p.v}));else makeKVRow(paramsRows,refreshCounts);

  headersRows.innerHTML="";
  let authSet=false;
  $("authType").value="none";$("authType").onchange();
  const heads=[];
  c.headers.forEach(h=>{
    const idx=h.indexOf(":");if(idx<0)return;
    const k=h.slice(0,idx).trim(),v=h.slice(idx+1).trim();
    if(k.toLowerCase()==="authorization"&&/^bearer\s+/i.test(v)){$("authType").value="bearer";$("authType").onchange();$("authToken").value=v.replace(/^bearer\s+/i,"");authSet=true;return;}
    if(k.toLowerCase()==="authorization"&&/^basic\s+/i.test(v)){try{const dec=atob(v.replace(/^basic\s+/i,""));const s=dec.indexOf(":");$("authType").value="basic";$("authType").onchange();$("basicUser").value=dec.slice(0,s);$("basicPass").value=dec.slice(s+1);authSet=true;return;}catch(e){}}
    heads.push({k,v});
  });
  if(c.user&&!authSet){const s=c.user.indexOf(":");$("authType").value="basic";$("authType").onchange();$("basicUser").value=s<0?c.user:c.user.slice(0,s);$("basicPass").value=s<0?"":c.user.slice(s+1);}
  if(heads.length)heads.forEach(h=>makeKVRow(headersRows,refreshCounts,{k:h.k,v:h.v}));else makeKVRow(headersRows,refreshCounts);

  const setBT=bt=>{document.querySelector('#bodyType [data-bt="'+bt+'"]').click();};
  if(c.json!==null){setBT("json");$("bodyText").value=c.json;}
  else if(c.form.length){setBT("form");formRows.innerHTML="";c.form.forEach(f=>{const eq=f.indexOf("=");makeKVRow(formRows,refreshCounts,{k:eq<0?f:f.slice(0,eq),v:eq<0?"":f.slice(eq+1)});});}
  else if(c.data!==null&&c.data!==undefined){
    if(/^\s*[\{\[]/.test(c.data)){setBT("json");$("bodyText").value=c.data;}
    else{setBT("raw");$("bodyText").value=c.data;
      if(!heads.some(h=>h.k.toLowerCase()==="content-type"))makeKVRow(headersRows,refreshCounts,{k:"Content-Type",v:"application/x-www-form-urlencoded"});}
  } else setBT("none");
  liftLogin();refreshCounts();
}
$("curlFill").onclick=()=>{
  try{applyCurl(parseCurl($("curlInput").value));$("curlInput").value="";maskSecrets();toast("Filled in. Pasted command cleared to hide secrets",true);document.querySelector("#reqTabs .tab").click();}
  catch(e){toast("⚠ "+e.message);}
};
$("curlClear").onclick=()=>{$("curlInput").value="";};
$("curlExample").onclick=()=>{
  $("curlInput").value=`curl -X POST https://httpbin.org/post \\\n  -H 'Content-Type: application/json' \\\n  -H 'Authorization: Bearer demo-token-123' \\\n  -d '{"name":"Sam","role":"tester"}'`;
  toast("Example pasted — now hit Autofill",true);
};

/* ---------- build & send ---------- */
// Moves a login typed in the address (https://user:pass@host) into the Auth tab, where it is hidden.
function liftLogin(){
  const m=/^((?:https?:\/\/)?)([^\/?#]*)@(.*)$/i.exec($("url").value.trim());
  if(!m)return;
  $("url").value=m[1]+m[3];
  if($("authType").value!=="none"||readKV(headersRows).some(h=>h.on&&h.k.toLowerCase()==="authorization"))return;
  const s=m[2].indexOf(":");
  $("authType").value="basic";$("authType").onchange();
  $("basicUser").value=safeDecode(s<0?m[2]:m[2].slice(0,s));$("basicPass").value=s<0?"":safeDecode(m[2].slice(s+1));
}
$("url").addEventListener("change",liftLogin);
function buildRequest(){
  liftLogin();
  let url=$("url").value.trim();
  if(!url) throw new Error("Please enter a web address (URL).");
  if(!/^https?:\/\//i.test(url)) url=(/^(localhost|127\.0\.0\.1)([:\/]|$)/i.test(url)?"http://":"https://")+url;
  const method=$("method").value;
  const headers={};
  readKV(headersRows).filter(h=>h.on).forEach(h=>headers[h.k]=h.v);
  const params=readKV(paramsRows).filter(p=>p.on);
  const at=$("authType").value;
  if(at==="bearer"&&$("authToken").value.trim())headers["Authorization"]="Bearer "+$("authToken").value.trim();
  else if(at==="basic")headers["Authorization"]="Basic "+btoa($("basicUser").value+":"+$("basicPass").value);
  else if(at==="apikey"&&$("apiKeyName").value.trim()){
    if($("apiKeyIn").value==="header")headers[$("apiKeyName").value.trim()]=$("apiKeyVal").value;
    else params.push({k:$("apiKeyName").value.trim(),v:$("apiKeyVal").value});
  }
  const u=new URL(url);
  params.forEach(p=>u.searchParams.append(p.k,p.v));
  url=u.toString();
  let body=null;
  if(!["GET","HEAD"].includes(method)){
    if(bodyType==="json"){body=$("bodyText").value;if(body.trim()&&!headers["Content-Type"]&&!headers["content-type"])headers["Content-Type"]="application/json";}
    else if(bodyType==="raw"){body=$("bodyText").value;}
    else if(bodyType==="form"){const fd=readKV(formRows).filter(f=>f.on);body=fd.map(f=>encodeURIComponent(f.k)+"="+encodeURIComponent(f.v)).join("&");if(!headers["Content-Type"]&&!headers["content-type"])headers["Content-Type"]="application/x-www-form-urlencoded";}
    if(body==="")body=null;
  }
  return {url,method,headers,body};
}
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");}
function highlightJSON(obj){
  const json=JSON.stringify(obj,null,2);
  return esc(json).replace(/("(\\u[a-zA-Z0-9]{4}|\\[^u]|[^\\"])*"(\s*:)?|\b(true|false|null)\b|-?\d+(?:\.\d+)?(?:[eE][+\-]?\d+)?)/g,m=>{
    let cls="j-num";
    if(/^"/.test(m)){cls=/:$/.test(m)?"j-key":"j-str";}
    else if(/true|false/.test(m))cls="j-bool";else if(/null/.test(m))cls="j-null";
    return '<span class="'+cls+'">'+m+'</span>';
  });
}
let lastResponse=null;
async function sendRequest(){
  let req;
  try{req=buildRequest();}catch(e){toast("⚠ "+e.message);return;}
  const btn=$("send");btn.disabled=true;btn.innerHTML='<span class="spin"></span> Sending';
  $("respArea").innerHTML='<div class="resp-empty"><div class="spin dark" style="width:26px;height:26px;border-width:3px;margin:0 auto 14px"></div><p>Waiting for a reply…</p></div>';
  $("respActions").innerHTML="";
  const useProxy=$("useProxy").checked;
  let fetchUrl=req.url;
  if(window.__LOCAL_PROXY__){fetchUrl=window.__LOCAL_PROXY__+"?url="+encodeURIComponent(req.url);}
  else if(useProxy){fetchUrl="https://corsproxy.io/?url="+encodeURIComponent(req.url);}
  const ctrl=new AbortController();
  const timeout=parseInt($("timeout").value,10);
  const timer=setTimeout(()=>ctrl.abort(),timeout);
  const started=performance.now();
  try{
    const opts={method:req.method,headers:req.headers,signal:ctrl.signal};
    if(req.body!=null)opts.body=req.body;
    if(window.__LOCAL_PROXY__){opts.headers={"X-Tester-Token":window.__TOKEN__,"X-Tester-Headers":btoa(unescape(encodeURIComponent(JSON.stringify(req.headers))))};}
    const r=await fetch(fetchUrl,opts);
    clearTimeout(timer);
    const ms=Math.round(performance.now()-started);
    const helperError=window.__LOCAL_PROXY__&&r.headers.get("X-Tester-Error");
    if(helperError){const e=new Error(safeDecode(helperError));e.fromHelper=true;throw e;}
    const text=await r.text();
    const size=new Blob([text]).size;
    renderResponse({status:r.status,statusText:r.statusText,ms,size,text,headers:[...r.headers.entries()],ok:r.ok});
    addHistory(req);
  }catch(err){
    clearTimeout(timer);
    let msg,detail;
    if(err.name==="AbortError"){msg="Request timed out";detail="No reply came back within "+(timeout/1000)+" seconds. The server may be slow or unreachable.";}
    else if(window.__LOCAL_PROXY__&&!err.fromHelper){msg="Lost contact with the private helper";detail="It may have been stopped. Start API Tester again, then use the new page that opens.<span class='tech'>Technical detail: "+esc(err.message||String(err))+"</span>";}
    else if(window.__LOCAL_PROXY__){msg="Couldn't reach the API";detail="The private helper is running, but the request didn't complete:<br>• The web address may be wrong, or the server didn't respond.<br>• The server may be down or unreachable from your network.<span class='tech'>Technical detail: "+esc(err.message||String(err))+"</span>";}
    else{msg="Couldn't reach the API";detail="This usually means one of:<br>• The web address is wrong or the server is down.<br>• The API is <b>blocking browser tools</b> (a CORS block). If it's a public API, open the <b>Options</b> tab and turn on the helper. For internal or secure APIs, use the private local helper instead.<br>• You're offline.<span class='tech'>Technical detail: "+esc(err.message||String(err))+"</span>";}
    $("respArea").innerHTML='<div class="banner err"><b>'+msg+'</b><br>'+detail+'</div>';
  }finally{
    btn.disabled=false;
    btn.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg> Send <span class="kbd">'+kbdLabel()+'</span>';
  }
}
function renderResponse(r){
  lastResponse=r;
  const cls=r.status<300?"ok":r.status<400?"warn":"err";
  const sizeStr=r.size<1024?r.size+" B":(r.size/1024).toFixed(1)+" KB";
  let pretty=null,isJson=false;
  const ct=(r.headers.find(h=>h[0].toLowerCase()==="content-type")||["",""])[1];
  try{if(r.text.trim()&&(ct.includes("json")||/^[\s]*[\{\[]/.test(r.text))){pretty=JSON.parse(r.text);isJson=true;}}catch(e){}
  const area=$("respArea");area.innerHTML="";
  const bar=el("div","statusbar");
  bar.innerHTML='<span class="pill '+cls+'"><span class="d"></span>'+r.status+" "+esc(r.statusText||"")+'</span>'+
    '<span class="meta"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg><b>'+r.ms+' ms</b></span>'+
    '<span class="meta"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M8 11l4 4 4-4M5 21h14"/></svg><b>'+sizeStr+'</b></span>';
  area.appendChild(bar);
  const tabs=el("div","tabs");
  tabs.innerHTML='<button class="tab active" data-rp="rBody">Body</button><button class="tab" data-rp="rHead">Headers <span class="count">'+r.headers.length+'</span></button>';
  area.appendChild(tabs);
  const bodyPane=el("div","tabpane active");bodyPane.id="rBody";
  if(!r.text.trim()){bodyPane.innerHTML='<p class="hint" style="margin:0">(empty response body)</p>';}
  else{const pre=el("pre","out");if(isJson)pre.innerHTML=highlightJSON(pretty);else pre.textContent=r.text;bodyPane.appendChild(pre);}
  const headPane=el("div","tabpane");headPane.id="rHead";
  const hpre=el("pre","out");
  hpre.innerHTML=r.headers.map(h=>'<span class="j-key">'+esc(h[0])+'</span>: '+esc(h[1])).join("\n")||"(none)";
  headPane.appendChild(hpre);
  area.append(bodyPane,headPane);
  tabs.querySelectorAll(".tab").forEach(t=>t.onclick=()=>{
    tabs.querySelectorAll(".tab").forEach(x=>x.classList.remove("active"));
    area.querySelectorAll(".tabpane").forEach(p=>p.classList.remove("active"));
    t.classList.add("active");$(t.dataset.rp).classList.add("active");
  });
  const acts=$("respActions");acts.innerHTML="";
  const copyBtn=el("button","btn ghost sm");
  copyBtn.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 012-2h10"/></svg> Copy';
  copyBtn.onclick=()=>{navigator.clipboard.writeText(isJson?JSON.stringify(pretty,null,2):r.text).then(()=>toast("Copied to clipboard",true));};
  acts.appendChild(copyBtn);
  if(isJson){const fmt=el("button","btn ghost sm");fmt.textContent="Raw / Pretty";let raw=false;
    fmt.onclick=()=>{raw=!raw;const pre=bodyPane.querySelector("pre");if(raw)pre.textContent=r.text;else pre.innerHTML=highlightJSON(pretty);};acts.appendChild(fmt);}
}

/* ---------- history ---------- */
const history=[];
function snapshotState(){return{method:$("method").value,url:$("url").value,params:readKV(paramsRows),headers:readKV(headersRows),authType:$("authType").value,authToken:$("authToken").value,basicUser:$("basicUser").value,basicPass:$("basicPass").value,apiKeyName:$("apiKeyName").value,apiKeyVal:$("apiKeyVal").value,apiKeyIn:$("apiKeyIn").value,bodyType,bodyText:$("bodyText").value,form:readKV(formRows)};}
function addHistory(req){history.unshift({m:req.method,u:req.url,state:snapshotState()});if(history.length>15)history.pop();renderHistory();}
function renderHistory(){
  if(!history.length){$("histCard").style.display="none";return;}
  $("histCard").style.display="";const list=$("histList");list.innerHTML="";
  history.forEach(h=>{const item=el("div","hist-item");
    item.innerHTML='<span class="hist-m m-'+h.m+'">'+h.m+'</span><span class="hist-u">'+esc(redactUrl(h.u,h.state.authType==="apikey"&&h.state.apiKeyIn==="query"?h.state.apiKeyName.trim():""))+'</span><span class="hist-arrow"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18l6-6-6-6"/></svg></span>';
    item.onclick=()=>{restoreState(h.state);toast("Loaded — hit Send to run it again",true);window.scrollTo({top:0,behavior:"smooth"});};
    list.appendChild(item);});
}
function restoreState(s){
  $("method").value=s.method;updateMethodDot();$("url").value=s.url;
  paramsRows.innerHTML="";(s.params.length?s.params:[{}]).forEach(p=>makeKVRow(paramsRows,refreshCounts,p));
  headersRows.innerHTML="";(s.headers.length?s.headers:[{}]).forEach(p=>makeKVRow(headersRows,refreshCounts,p));
  $("authType").value=s.authType;$("authType").onchange();
  $("authToken").value=s.authToken;$("basicUser").value=s.basicUser;$("basicPass").value=s.basicPass;
  $("apiKeyName").value=s.apiKeyName;$("apiKeyVal").value=s.apiKeyVal;$("apiKeyIn").value=s.apiKeyIn;
  document.querySelector('#bodyType [data-bt="'+s.bodyType+'"]').click();$("bodyText").value=s.bodyText;
  formRows.innerHTML="";(s.form.length?s.form:[{}]).forEach(p=>makeKVRow(formRows,refreshCounts,p));
  refreshCounts();
}
$("histClear").onclick=()=>{history.length=0;renderHistory();};

/* ---------- secrets, copy as cURL, quit ---------- */
function redactUrl(u,apiName){
  return u.replace(/^([a-z]+:\/\/)[^\/?#]*@/i,"$1YOUR_SECRET@").replace(/([?&#])([^=&#]+)=([^&#]*)/g,(m,a,k,v)=>{
    const name=safeDecode(k.replace(/\+/g,"%20"));return (SENSITIVE.test(name)||(apiName&&name===apiName))?a+k+"=YOUR_SECRET":m;});
}
function redactValue(k,v){
  if(/^authorization$/i.test(k)){const m=/^(bearer|basic|token)\s+/i.exec(v);return m?m[1]+" <SECRET>":"<SECRET>";}
  if(/^(referer|origin)$/i.test(k))return redactUrl(v);
  return secretHeader(k)?"<SECRET>":v;
}
const BODY_HIDDEN="<BODY HIDDEN: may contain secrets>";
function redactBody(b){
  try{return JSON.stringify(JSON.parse(b),(k,v)=>k&&SENSITIVE.test(k)?"<SECRET>":v);}
  catch(e){
    // Not form fields and not valid JSON: secrets can't be picked out reliably, so hide it all.
    if(!/^[^\s=&{}\[\]<>"]+=[^\s{}<>"]*$/.test(b))return (SENSITIVE.test(b)||/\b(key|sig|pass)\b/i.test(b))?BODY_HIDDEN:b;
    return b.replace(/(^|&)([^=&]+)=([^&]*)/g,(m,a,k,v)=>SENSITIVE.test(safeDecode(k))?a+k+"=YOUR_SECRET":m);}
}
function toCurl(req,withSecrets){
  const q=s=>"'"+String(s).replace(/'/g,"'\\''")+"'";
  const apiName=$("authType").value==="apikey"?$("apiKeyName").value.trim():"";
  let url=req.url;
  if(!withSecrets)url=redactUrl(url,$("apiKeyIn").value==="query"?apiName:"");
  const parts=["curl "+(req.method==="HEAD"?"--head ":req.method==="GET"?"":"-X "+req.method+" ")+q(url)];
  const headers=Object.assign({},req.headers);
  if(req.body!=null&&!Object.keys(headers).some(k=>k.toLowerCase()==="content-type"))headers["Content-Type"]="text/plain;charset=UTF-8";
  Object.entries(headers).forEach(([k,v])=>{
    if(!withSecrets)v=(apiName&&k===apiName)?"<SECRET>":redactValue(k,v);
    parts.push("-H "+q(k+": "+v));
  });
  if(req.body!=null)parts.push("--data-raw "+q(withSecrets?req.body:redactBody(req.body)));
  return parts.join(" \\\n  ");
}
function copyCurl(withSecrets){
  let text;try{text=toCurl(buildRequest(),withSecrets);}catch(e){toast("⚠ "+e.message);return;}
  navigator.clipboard.writeText(text).then(
    ()=>toast(withSecrets?"Copied with secrets. Share carefully":text.includes(BODY_HIDDEN)?"Copied, but the body was hidden because it may contain secrets":"Copied, secrets replaced with placeholders",true),
    ()=>toast("⚠ Couldn't copy to the clipboard"));
}
$("copyCurl").onclick=()=>copyCurl(false);
$("copyCurlFull").onclick=()=>copyCurl(true);
$("secretsBtn").onclick=()=>{showSecrets=!showSecrets;$("secretsBtn").textContent=showSecrets?"Hide secrets":"Show secrets";maskSecrets();};
document.addEventListener("input",e=>{if(e.target.closest(".kv-row"))maskSecrets();});
let quitting=false;
$("quitBtn").onclick=()=>{quitting=true;fetch("/__quit",{method:"POST",headers:{"X-Tester-Token":window.__TOKEN__}}).then(r=>{if(r.ok)document.body.innerHTML="<p style='padding:40px'>API Tester has stopped. You can close this tab and the Terminal window.</p>";});};
maskSecrets();

/* ---------- events / shortcut ---------- */
const isMac=/Mac|iPhone|iPad/.test(navigator.platform)||/Mac/.test(navigator.userAgent);
function kbdLabel(){return isMac?"⌘↵":"Ctrl↵";}
$("sendKbd").textContent=kbdLabel();
$("send").onclick=sendRequest;
document.addEventListener("keydown",e=>{if((e.metaKey||e.ctrlKey)&&e.key==="Enter"){e.preventDefault();sendRequest();}});
$("url").addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.metaKey&&!e.ctrlKey)sendRequest();});

/* ---------- stop the helper when this tab closes ---------- */
// Holds one connection open. When the tab closes the connection drops, and the helper stops itself.
async function stayConnected(){
  let fails=0;
  while(!quitting&&fails<3){
    try{
      const r=await fetch("/__alive",{headers:{"X-Tester-Token":window.__TOKEN__}});
      if(!r.ok||r.status===204)return;
      fails=0;const rd=r.body.getReader();while(!(await rd.read()).done){}
    }catch(e){fails++;}
    await new Promise(done=>setTimeout(done,500));
  }
}
if(window.__LOCAL_PROXY__)stayConnected();

/* ---------- local helper indicator ---------- */
if(window.__LOCAL_PROXY__){
  $("subtitle").innerHTML+=' <span style="color:var(--green);font-weight:600">• Private helper connected ✓</span>';
  const ph=$("proxyHint");if(ph)ph.innerHTML="You're running the private local helper, so requests already bypass browser blocking safely — you don't need this toggle. It's only for the plain HTML file opened without the helper.";
}
</script>
</body>
</html>
'''

# New random secret each run, so only the page served by this helper can use it.
TOKEN = secrets.token_urlsafe(32)

# Tell the page it is running behind the private helper.
HTML = HTML.replace("</head>", '<script>window.__LOCAL_PROXY__="/__proxy";window.__TOKEN__="%s";</script>\n</head>' % TOKEN, 1)
HTML_BYTES = HTML.encode("utf-8")

# Headers the helper / urllib set themselves.
HOP = {"host", "content-length", "connection", "accept-encoding"}
SKIP_BACK = {"content-encoding", "transfer-encoding", "content-length", "connection", "x-tester-error"}

# Certificates are checked, so keys can't be intercepted on an untrusted network.
CTX = ssl.create_default_context()
if "--insecure" in sys.argv:
    CTX.check_hostname = False
    CTX.verify_mode = ssl.CERT_NONE


def origin(url):
    p = urlparse(url)
    return p.scheme, p.hostname, p.port or (443 if p.scheme == "https" else 80)


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new and origin(req.full_url) != origin(newurl):
            # Different server: don't hand it your keys or cookies.
            for k in list(new.headers):
                if k.lower() not in ("accept", "user-agent", "content-type"):
                    del new.headers[k]
        return new


OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX), SafeRedirect)


class OpenTabs:
    """Stops the helper a few seconds after the last API Tester tab closes."""
    GRACE = 4       # seconds, so refreshing the page doesn't stop it
    MAX_TABS = 4    # browsers allow about 6 connections per site; leave room for Send

    def __init__(self):
        self.lock = threading.Lock()
        self.count = 0
        self.visits = 0
        self.disabled = False

    def opened(self):
        with self.lock:
            if self.count >= self.MAX_TABS:
                self.disabled = True  # can't track every tab, so leave stopping to Quit
                return False
            self.count += 1
            self.visits += 1
            return True

    def closed(self, server):
        with self.lock:
            self.count -= 1
            if self.count == 0:
                t = threading.Timer(self.GRACE, self._stop_if_unused, (server, self.visits))
                t.daemon = True
                t.start()

    def _stop_if_unused(self, server, visits):
        with self.lock:
            unused = self.count == 0 and self.visits == visits and not self.disabled
        if unused:
            server.shutdown()


TABS = OpenTabs()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _local_host(self):
        # Blocks "DNS rebinding", where a website pretends to be this computer.
        port = self.server.server_port
        return self.headers.get("Host") in ("localhost:%d" % port, "127.0.0.1:%d" % port)

    def _reply(self, status, headers, data):
        self.send_response(status)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _helper_error(self, status, message):
        # The marker header lets the page tell our own errors from the API's replies.
        self._reply(status, [("Content-Type", "text/plain; charset=utf-8"),
                             ("X-Tester-Error", urllib.parse.quote(message or "Unknown error"))],
                    message.encode("utf-8", "replace"))

    def _proxy(self):
        sent = self.headers.get("X-Tester-Token", "")
        if not secrets.compare_digest(sent.encode("latin-1", "replace"), TOKEN.encode()):
            self._helper_error(403, "Reload the API Tester page")
            return
        target = parse_qs(urlparse(self.path).query).get("url", [""])[0]
        if urlparse(target).scheme not in ("http", "https"):
            self._helper_error(400, "Only http and https addresses are supported")
            return
        try:
            length = int(self.headers.get("Content-Length", 0) or 0)
            body = self.rfile.read(length) if length else None
            # Forward only what you typed, plus a few harmless browser defaults.
            fwd = {}
            for k in ("User-Agent", "Accept", "Content-Type"):
                if self.headers.get(k):
                    fwd[k.lower()] = (k, self.headers[k])
            typed = json.loads(base64.b64decode(self.headers.get("X-Tester-Headers", "")) or b"{}")
            for k, v in typed.items():
                if k.lower() not in HOP:
                    fwd[k.lower()] = (k, v)
            req = urllib.request.Request(target, data=body, method=self.command,
                                         headers=dict(fwd.values()))
            try:
                resp = OPENER.open(req, timeout=120)
                status, rheaders, data = resp.getcode(), resp.getheaders(), resp.read()
            except urllib.error.HTTPError as e:
                status, rheaders, data = e.code, list(e.headers.items()), e.read()
        except Exception as e:
            self._helper_error(502, str(e) or type(e).__name__)
            return
        # Show cookies from the API, but don't let the browser store and reuse them.
        back = [("X-Received-Set-Cookie" if k.lower() == "set-cookie" else k, v)
                for k, v in rheaders if k.lower() not in SKIP_BACK]
        self._reply(status, back, data)

    def _alive(self):
        if self.command != "GET" or self.headers.get("X-Tester-Token", "") != TOKEN:
            self.send_error(403)
            return
        if not TABS.opened():
            self.send_response(204)
            self.end_headers()
            return
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            # The page never sends more, so this only wakes when the tab closes.
            select.select([self.connection], [], [])
        except OSError:
            pass
        finally:
            TABS.closed(self.server)

    def _quit(self):
        sent = self.headers.get("X-Tester-Token", "")
        if self.command != "POST" or sent != TOKEN:
            self.send_error(403)
            return
        self._reply(200, [("Content-Type", "text/plain")], b"bye")
        threading.Thread(target=self.server.shutdown).start()

    def _route(self):
        if not self._local_host():
            self.send_error(403)
        elif urlparse(self.path).path == "/__quit":
            self._quit()
        elif urlparse(self.path).path == "/__alive":
            self._alive()
        elif urlparse(self.path).path == "/__proxy":
            self._proxy()
        else:
            self._reply(200, [("Content-Type", "text/html; charset=utf-8"),
                              ("Cache-Control", "no-store")], HTML_BYTES)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_HEAD = _route


def find_port(start=8787):
    for p in range(start, start + 40):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    return start


def main():
    port = find_port()
    url = "http://localhost:%d/" % port
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("\n  API Tester helper is running.")
    print("  --------------------------------------------------")
    print("  Open this in your browser (it should open on its own):")
    print("      " + url)
    print("\n  Your requests go straight from this computer to the API.")
    print("  Nothing passes through any third-party service.")
    print("\n  Keep this window open while testing. To stop, click Quit or close the tab.\n")
    try:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    except Exception:
        pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    print("\n  Stopped. You can close this window.\n")


if __name__ == "__main__":
    main()
