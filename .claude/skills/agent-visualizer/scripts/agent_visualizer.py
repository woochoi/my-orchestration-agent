"""Local run recorder. One Office per graph invocation. Python 3.10+."""
import json, os, secrets, threading, time, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from contextlib import contextmanager

class Office:
    def __init__(self, directory=".agent-runs", *, live=True, open_browser=True):
        root = Path(directory)
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = root / (time.strftime("%Y%m%d-%H%M%S-")+secrets.token_hex(4)+".jsonl")
        self.path.touch(mode=0o600, exist_ok=False)
        self.lock = threading.Lock()
        self.start = time.monotonic()
        self.server = None
        self.emit("plan", label="실행 시작")
        if live:
            self.serve(open_browser)

    def emit(self, kind, agent="", label="", searches=None, chars=None):
        with self.lock:
            row = dict(t=round(time.monotonic()-self.start, 4), kind=kind,
                       agent=str(agent)[:40], label=str(label)[:90])
            for k,v in (("searches",searches),("chars",chars)):
                if v is not None:
                    row[k]=int(v)
            with self.path.open("a",encoding="utf8") as fp:
                fp.write(json.dumps(row,ensure_ascii=False)+"\n")

    @contextmanager
    def task(self, agent, title):
        self.emit("start",agent,title)
        stats = {}
        def progress(label="", *, searches=None, chars=None):
            if searches is not None: stats["searches"]=searches
            if chars is not None: stats["chars"]=chars
            if label: self.emit("work",agent,label,**stats)
        try:
            yield progress
        except BaseException as exc:
            self.emit("error",agent,type(exc).__name__,**stats)
            raise
        else:
            self.emit("deliver",agent,"결과 전달",**stats)

    def serve(self, open_browser):
        office=self
        route="/"+secrets.token_urlsafe(20)+"/"
        page=Path(__file__).with_name("office.html").read_bytes()
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args): pass
            def do_GET(self):
                if self.path==route: data,mime=page,"text/html"
                elif self.path==route+"events":
                    with office.lock: data=office.path.read_bytes()
                    mime="text/plain"
                else: return self.send_error(404)
                self.send_response(200)
                self.send_header("Content-Type",mime+"; charset=utf-8")
                self.send_header("Cache-Control","no-store")
                self.send_header("Referrer-Policy","no-referrer")
                self.send_header("Content-Length",str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        self.server=ThreadingHTTPServer(("127.0.0.1",0), Handler)
        self.url=f"http://127.0.0.1:{self.server.server_port}{route}"
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
        print(self.url,flush=True)
        if open_browser: webbrowser.open(self.url)

    def close(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server=None
