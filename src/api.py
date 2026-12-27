from fastapi import HTTPException
from pydantic import BaseModel,Field
from typing import Literal
from src.common import create_app
from src.pipeline import cases,analyze,benchmark,DOCS,search,investigate_evidence,stress_benchmark
from src.llm import enabled
from src.scenarios import demo_cases,lab_cases
app=create_app("OpsPilot")
class Req(BaseModel):
    case_id:str=Field(default="custom",max_length=30)
    query:str|None=Field(default=None,max_length=500)
    logs:list[str]|None=Field(default=None,max_length=40)
    method:Literal["rag","rag_logs","agent","llm","langgraph","evidence"]="agent"
@app.get("/api/cases")
def list_cases():
    return {"cases":[{k:c[k] for k in ("id","query","logs")}|{"title":c.get("title",c["query"]),"source":c.get("source","Authored simulated incident")} for c in lab_cases()+demo_cases()+cases()],"llm_enabled":enabled(),"langgraph_enabled":__import__("src.graph",fromlist=["enabled"]).enabled()}
@app.post("/api/run")
def run(body:Req):
    case=next((c for c in lab_cases()+demo_cases()+cases() if c["id"]==body.case_id),None)
    if body.query is not None or body.logs is not None:
        if not body.query or not body.logs or any(len(x)>500 for x in body.logs):
            raise HTTPException(422,"Enter a query and 1–40 log lines (500 characters per line)")
        case={"id":"custom","query":body.query,"logs":body.logs}
    if not case:raise HTTPException(404,"Unknown synthetic incident")
    try:
        if body.method=="evidence":return investigate_evidence(case)
        if body.method=="langgraph":
            from src.graph import run as graph_run
            result=graph_run(case)
        else:result=analyze(case,body.method)
        result["retrieved"]=search(case["query"]+(" "+" ".join(case["logs"]) if body.method=="rag_logs" else ""))
        result["runbook"]=next(x for x in DOCS if x["id"]==result["citation"])
        return result
    except RuntimeError as err:raise HTTPException(503,str(err))
@app.get("/api/benchmark")
def bench():return benchmark()

@app.get("/api/runbooks")
def runbooks():return {"runbooks":DOCS}

@app.get("/api/stress")
def stress():return stress_benchmark()
