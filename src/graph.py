"""Optional actual LangGraph orchestration of the bounded, deterministic incident workflow."""
import importlib.util
import os,time
from typing import TypedDict
from src.pipeline import DOCS,search
def enabled():return os.getenv("ALLOW_LANGGRAPH")=="1" and importlib.util.find_spec("langgraph") is not None
class State(TypedDict,total=False):
    case:dict
    selected:dict
    signals:list
    trace:list
    result:dict
def graph():
    if not enabled():raise RuntimeError("LangGraph disabled; install requirements-agent.txt and set ALLOW_LANGGRAPH=1")
    from langgraph.graph import StateGraph,START,END
    def retrieve(s:State):
        ranked=search(s["case"]["query"])
        return {"selected":ranked[0],"trace":[{"tool":"retrieve_runbooks","document_ids":[x["id"] for x in ranked]}]}
    def inspect(s:State):
        logs=" ".join(s["case"]["logs"]).lower()
        hits=[(len(v),d,v) for d in DOCS if (v:=[x for x in d["signals"] if x in logs])]
        d=s["selected"];signals=[]
        if hits:_,d,signals=max(hits,key=lambda x:(x[0],x[1]["id"]))
        return {"selected":d,"signals":signals,"trace":s["trace"]+[{"tool":"inspect_logs","lines":len(s["case"]["logs"])}]}
    def verify(s:State):
        d=s["selected"];signals=s["signals"];trace=s["trace"]+[{"tool":"verify_evidence","matched_signals":signals,"document_id":d["id"]}]
        return {"result":{"case_id":s["case"]["id"],"method":"langgraph","cause":d["cause"],"diagnosis":d["title"],"recommendation":d["action"],"evidence":signals,"citation":d["id"],"verified":len(signals)>=2,"trace":trace}}
    g=StateGraph(State);g.add_node("retrieve",retrieve);g.add_node("inspect",inspect);g.add_node("verify",verify);g.add_edge(START,"retrieve");g.add_edge("retrieve","inspect");g.add_edge("inspect","verify");g.add_edge("verify",END)
    return g.compile()
def run(case):
    t=time.perf_counter();r=graph().invoke({"case":case})["result"];r["latency_ms"]=round((time.perf_counter()-t)*1000,3);return r
