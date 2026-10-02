import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from burro.ai import explore
import argparse
parser=argparse.ArgumentParser()
parser.add_argument("--provider",choices=["OpenAI","Mistral","Fireworks"],default="OpenAI")
args=parser.parse_args()

try:
    result=explore(args.provider)
except Exception as error:
    print(json.dumps({"completed":False,"error_type":type(error).__name__,"http_status":getattr(error,"status_code",getattr(error,"code",None))}))
    raise SystemExit(1)
root=Path(__file__).resolve().parents[1]
(root/"evidence/ai-exploration.json").write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k!="exploration"},indent=2))
