import json
from pathlib import Path
from src.pipeline import benchmark,stress_benchmark

def main():
    out=Path('results');out.mkdir(exist_ok=True)
    for name,fn in [("benchmark",benchmark),('stress',stress_benchmark)]: 
        result=fn();(out/(name+'.json')).write_text(json.dumps(result,indent=2));print(name, json.dumps(result.get('results',{'trials':len(result.get('trials',[]))}),indent=2))

if __name__=='__main__':main()
