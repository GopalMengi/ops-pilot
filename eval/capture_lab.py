"""Generate genuine loopback HTTP request logs under three controlled local faults.
This is an instrumented lab, not production telemetry or an external benchmark.
"""
import argparse,json,threading,urllib.request,urllib.error,time
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from datetime import datetime,timezone

def capture():
    rows=[]
    for mode,cause,title in [
        ("limit","rate_limit","Local lab · request quota"),
        ("pool","db_pool","Local lab · exhausted resource pool"),
        ("config","config_error","Local lab · missing configuration")]:
        logs=[];budget=2;pool=threading.BoundedSemaphore(1);pool.acquire();cfg={}
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_GET(self):
                nonlocal budget
                code=200;message="request accepted"
                if mode=="limit":
                    if budget:
                        budget-=1
                    else:
                        code=429;message="status=429 retry-after: 1 quota exhausted"
                elif mode=="pool":
                    if not pool.acquire(blocking=False):
                        code=503;message="pool_exhausted connections=1/1"
                    else:pool.release()
                elif mode=="config" and "QUEUE_REGION" not in cfg:
                    code=503;message="missing_config startup_aborted name=QUEUE_REGION"
                logs.append(datetime.now(timezone.utc).isoformat(timespec="milliseconds")+" "+("ERROR" if code>=400 else "INFO")+" "+message)
                self.send_response(code)
                if code==429:self.send_header("Retry-After","1")
                self.end_headers();self.wfile.write(message.encode())
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        observed=[]
        try:
            for _ in range(4):
                url=f"http://127.0.0.1:{server.server_port}/local"
                req=urllib.request.Request(url)
                try:
                    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=2) as res:observed.append(res.status)
                except urllib.error.HTTPError as e:observed.append(e.code);e.close()
            logs.append("INFO observed_client_statuses="+str(observed))
        finally:
            server.shutdown();server.server_close();thread.join(timeout=2);pool.release()
        rows.append({"id":"LAB-"+mode,"title":title,"query":"Local HTTP requests show failures; investigate logs.","logs":logs,"expected":cause,
                     "source":"Executed loopback HTTP fault injection by eval.capture_lab; intentionally instrumented, not production service data","observed_http_statuses":observed})
    return rows
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,default=Path("fixtures/lab_incidents.json"));a=p.parse_args();rows=capture();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(rows,indent=2));print(json.dumps([{"id":r["id"],"http":r["observed_http_statuses"]} for r in rows],indent=2))
