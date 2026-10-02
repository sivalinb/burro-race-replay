"""Build editable illustrated architecture and flow diagrams from the project assets."""
import base64
from html import escape
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets"
SPRITE=base64.b64encode((ASSETS/"siva-and-miles.png").read_bytes()).decode()


def text(x,y,value,size=22,weight=400,color="#183C3A"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(value)}</text>'


def box(x,y,w,h,title,lines,fill="#FFFDF8",number=None):
    s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{fill}" stroke="#D6DACE" stroke-width="2"/>'
    if number:
        s+=f'<circle cx="{x+29}" cy="{y+30}" r="15" fill="#087F75"/>'+text(x+24,y+36,str(number),18,700,"white")
    s+=text(x+20,y+60 if number else y+35,title,23,700)
    for i,line in enumerate(lines):s+=text(x+20,y+(92 if number else 66)+i*27,line,18)
    return s


def arrow(path,label=None,lx=0,ly=0):
    s=f'<path d="{path}" fill="none" stroke="#688C80" stroke-width="3" marker-end="url(#arrow)"/>'
    if label:s+=text(lx,ly,label,15,600,"#4B7468")
    return s


def svg(body,w,h):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
    <defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#688C80"/></marker></defs>
    <rect width="100%" height="100%" fill="#F8F6F0"/><g font-family="Arial,sans-serif">{body}</g></svg>'''


def architecture():
    s=text(36,55,"From my recorded race to a community rehearsal",36,700)
    s+=text(36,87,"Real evidence stays local. AI proposes fictional cases. People retain decisions.",21)
    s+=f'<image x="24" y="124" width="270" height="220" xlink:href="data:image/png;base64,{SPRITE}"/>'
    s+=text(45,366,"Siva & Miles",28,700)+text(45,395,"Illustrated reconstruction",16)
    s+=box(330,135,245,140,"Private race evidence",["Apple Health → local import","10 metrics + GPS + HR","Selected workout only"],"#E8F0E7")
    s+=box(610,135,245,140,"Public race knowledge",["WPBA recommendations","Donkey behaviour sources","Event rules need review"])
    s+=box(890,135,270,140,"AI exploration",["gpt-oss-120b / Fireworks","Structured fictional cases","Public summaries only"])
    s+=box(330,385,245,140,"Replay & analysis",["Read-only SQLite","Grafana metrics + map","Recorded-time animation"],"#E8F0E7")
    s+=box(610,385,245,140,"Proposal guardrails",["Pydantic schema checks","Approved citation IDs","Human review required"])
    s+=box(890,385,270,140,"Bounded rehearsal",["Two return confirmations","Companion + capacity checks","Late updates + duplicates"])
    s+=box(35,475,245,205,"Codex built it",["Analyzed the domain","Built the simulator","Wrote repair and tests","Compared both replays","Seeded fault disclosed"],"#F5E5CB")
    s+=box(330,635,245,140,"Streamlit story",["Real / simulated labels","Incident timeline","Care, ethics and vision"])
    s+=box(610,635,245,140,"Independent oracle",["100 comparison cases","150 additional seeds","Protocol checks only"])
    s+=box(890,635,270,140,"Observable evidence",["OpenTelemetry → SQLite","Prometheus /metrics","Grafana outcomes + AI usage"])
    s+=arrow("M575 205 L610 205",None)
    # Private and public inputs have distinct paths; no arrow sends Watch data to AI.
    s=s.replace(arrow("M575 205 L610 205",None),"")
    s+=arrow("M855 205 L890 205")
    s+=arrow("M452 275 L452 385","local only",465,331)
    s+=arrow("M1025 275 L1025 330 L732 330 L732 385","proposal",842,321)
    s+=arrow("M855 455 L890 455")
    s+=arrow("M452 525 L452 635")
    s+=arrow("M1025 525 L1025 635")
    s+=arrow("M732 635 L732 580 L1025 580 L1025 525","replay and check",785,571)
    s+=arrow("M610 705 L575 705")
    s+=arrow("M280 575 L307 575 L307 455 L330 455")
    s+=text(36,831,"Prototype roles are declared simulation roles. Community deployment needs authentication and qualified review.",18)
    return svg(s,1200,860)


def flow():
    s=text(35,52,"A five-minute story with a reproducible result",35,700)
    s+=text(35,84,"The unusual problem is an unfinished animal handoff hidden behind a runner return.",20)
    s+=f'<image x="28" y="127" width="225" height="170" xlink:href="data:image/png;base64,{SPRITE}"/>'
    s+=box(285,128,260,178,"Start with my race",["9.77 km • 1h 40m 18s","Real watch data locally","Illustration follows timestamps"],number=1)
    s+=box(605,128,260,178,"Explore with AI",["Use public source summaries","Generate fictional edge cases","Validate every proposal"],number=2)
    s+=box(925,128,240,178,"Inject an incident",["Runner returns","Burro handoff unknown","Transport constraint unmet"],"#F5E5CB",3)
    s+=box(285,395,260,178,"Codex builds a repair",["Keep the incident open","Require separate evidence","Do not invent confirmations"],number=4)
    s+=box(605,395,260,178,"Replay and evaluate",["87 → 0 false closures / 100","150 additional seeds pass","Actual measured test results"],number=5)
    s+=box(925,395,240,178,"Grow with people",["Organizers + handlers","Veterinary review","Consent + field validation"],"#E8F0E7",6)
    s+=arrow("M253 212 L285 212")+arrow("M545 212 L605 212")+arrow("M865 212 L925 212")
    s+=arrow("M1045 306 L1045 352 L415 352 L415 395")
    s+=arrow("M545 479 L605 479")+arrow("M865 479 L925 479")
    s+=text(35,635,"Animal welfare comes from observation and qualified judgment. Human support requests are voluntary.",20,600)
    s+=text(35,667,"This prototype measures coordination logic. It does not infer emotions or demonstrate welfare improvement.",18)
    return svg(s,1200,710)


if __name__=="__main__":
    (ASSETS/"architecture.svg").write_text(architecture())
    (ASSETS/"flow.svg").write_text(flow())
    print("Editable architecture and flow diagrams written.")
