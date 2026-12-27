"""Authored operations-style incidents, separate from the benchmark."""
from src.pipeline import DOCS
SCENES=[
 ("S1","Checkout API · traffic surge","checkout-api","A promotion has started and checkout requests are failing intermittently. Investigate client errors.",["request_id=ck-381 status=200 duration_ms=24","gateway status=429 retry-after: 30 tenant=demo quota_remaining=0","gateway status=429 retry-after: 30 tenant=demo quota_remaining=0","request_id=ck-384 status=200 duration_ms=28"]),
 ("S2","Orders service · connection saturation","orders-api","Order placement is taking longer than usual. The application is still receiving traffic.",["postgres connection acquired connections=18/20","db pool_exhausted connections=20/20 wait_ms=2500","db pool_exhausted connections=20/20 wait_ms=3100","request_id=ord-283 status=503"]),
 ("S3","Catalog gateway · slow dependency","catalog-gateway","The catalog page stopped loading after a dependency became slow.",["catalog cache hit status=200 duration_ms=12","gateway status=504 upstream_timeout service=inventory duration_ms=5000","gateway status=504 upstream_timeout service=inventory duration_ms=5000"]),
 ("S4","Shipping API · resolver failure","shipping-api","Shipping estimates fail after a service discovery change.",["resolver lookup shipping.internal","dns_lookup_failed nxdomain name=carrier.internal","dns_lookup_failed nxdomain name=carrier.internal","request_id=ship-914 status=503"]),
 ("S5","Event storage · capacity exhaustion","events-writer","Event ingestion has stopped, but consumers remain healthy.",["filesystem disk_used=96% mount=/data","write failed enospc disk_used=100% mount=/data","write failed enospc disk_used=100% mount=/data","consumer heartbeat status=ok"]),
 ("S6","Worker deployment · missing setting","billing-worker","A newly deployed worker never reports readiness.",["deploy version=demo-1.6 startup","missing_config name=QUEUE_REGION startup_aborted","restart count=1","missing_config name=QUEUE_REGION startup_aborted"]),
]
def demo_cases():
    out=[]
    for i,(ident,title,service,query,records) in enumerate(SCENES):
        logs=[f"2026-01-15T10:{i:02d}:{j*3:02d}Z service={service} {'ERROR' if any(s in line for s in DOCS[i]['signals']) else 'INFO'} {line}" for j,line in enumerate(records)]
        out.append({"id":ident,"title":title,"query":query,"logs":logs,"expected":DOCS[i]["cause"]})
    return out

def lab_cases():
    from pathlib import Path
    import json
    p=Path(__file__).resolve().parents[1]/"fixtures"/"lab_incidents.json"
    return json.loads(p.read_text()) if p.is_file() else []
