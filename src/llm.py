"""Optional, server-configured OpenAI-compatible inference; never accepts URLs or keys from public users."""
import os,json,urllib.request
def enabled():
    return bool(os.getenv("LLM_BASE_URL") and os.getenv("LLM_MODEL") and os.getenv("ALLOW_LLM","0")=="1")
def ask(system,user):
    if not enabled(): raise RuntimeError("LLM integration disabled by administrator")
    url=os.environ["LLM_BASE_URL"].rstrip("/")+"/chat/completions"
    payload={"model":os.environ["LLM_MODEL"],"messages":[{"role":"system","content":system},{"role":"user","content":user}],"temperature":0,"max_tokens":450}
    headers={"Content-Type":"application/json"}
    if os.getenv("LLM_API_KEY"): headers["Authorization"]="Bearer "+os.environ["LLM_API_KEY"]
    req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers=headers,method="POST")
    try:
        with urllib.request.urlopen(req,timeout=25) as r:
            data=json.loads(r.read(1_000_000))
        raw=data["choices"][0]["message"]["content"].strip()
        if raw.startswith("```"):
            raw=raw.split("\n",1)[1].rsplit("```",1)[0].strip()
        return json.loads(raw)
    except Exception as e:
        raise RuntimeError("Model request failed or returned invalid JSON") from e
