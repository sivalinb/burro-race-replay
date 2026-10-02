from pathlib import Path
import json
import os
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from burro import watch
from burro.engine import reconcile
from burro.scenarios import flagship, rehearsal
from burro.evals import evaluate
from burro.guardrails import security_checks
from burro.replay import replay_html
from burro.telemetry import rows

ROOT = Path(__file__).resolve().parent
PUBLIC = os.environ.get("BURRO_PUBLIC_MODE") == "1"
if not PUBLIC and (ROOT/".streamlit/secrets.toml").exists():
    import tomllib
    local_config=tomllib.loads((ROOT/".streamlit/secrets.toml").read_text())
    for name in ["BURRO_OPENAI_KEY_FILE","BURRO_MISTRAL_KEY_FILE","BURRO_FIREWORKS_KEY_FILE"]:
        if name in local_config:os.environ.setdefault(name,local_config[name])
st.set_page_config(page_title="Siva & Miles · Burro Race Rehearsal", page_icon="🐴", layout="wide")
st.markdown('''<style>
.block-container{max-width:1440px;padding-top:2.1rem}h1{font-size:3.25rem!important;letter-spacing:-1.8px;line-height:1.08!important}h2{letter-spacing:-.5px}
div[data-testid="stMetric"]{background:#fffdf8;border:1px solid #deded2;padding:18px;border-radius:16px}
.eyebrow{font-size:12px;letter-spacing:2px;font-weight:700;color:#087f75;margin-bottom:15px}
.intro{font-size:21px;line-height:1.55;color:#45605b;max-width:700px}.note{font-size:13px;color:#65726a}
.card{padding:22px;border-radius:16px;background:#fffdf8;border:1px solid #deded2;height:100%;line-height:1.6}.card b{display:block;font-size:20px;margin-bottom:9px}
[data-testid="stHeader"]{background:transparent}a{color:#087f75} .stButton>button{border-radius:10px;padding:.65rem 1.2rem}
</style>''', unsafe_allow_html=True)


def metric_row(values):
    for col, (name, value, caption) in zip(st.columns(len(values)), values):
        with col:
            st.metric(name, value)
            st.caption(caption)


def read_json(path, fallback=None):
    file=ROOT/path
    return json.loads(file.read_text()) if file.exists() else fallback


def start():
    left, right = st.columns([1.12, 1], gap="large")
    with left:
        st.markdown('<div class="eyebrow">A PERSONAL RACE → A COMMUNITY REHEARSAL</div>', unsafe_allow_html=True)
        st.title("Two teammates. One return plan.")
        st.markdown('<p class="intro">I ran with Miles. Codex helped turn my Apple Watch replay into a way to rehearse the support a runner and a burro might need.</p>', unsafe_allow_html=True)
        st.write("The problem: an incident tracker can say **resolved** when the runner returns, while the burro’s handoff is still unknown.")
        if st.button("Explore the rehearsal →", type="primary"):
            st.switch_page(PAGES["Rehearse"])
        st.caption("Illustrated reconstruction · fictional care incidents · actual local watch replay")
    with right:
        st.image(str(ROOT/"assets/siva-and-miles.png"), width="stretch")
    actual = watch.public_summary()
    metric_row([("My recorded distance", f'{actual["recorded_distance_m"]/1000:.2f} km', "Apple Watch workout total"),
        ("Recorded duration", "1h 40m 18s", "Elapsed time, including any stops"),
        ("GPS observations", f'{actual["point_count"]:,}', "Exact course retained locally"),
        ("Heart-rate samples", f'{actual["hr_count"]:,}', "Runner measurements retained locally")])
    st.subheader("Why a burro race?")
    a,b,c=st.columns(3)
    with a:
        st.markdown('<div class="card"><b>⛏️ A living tradition</b>Organized Fairplay racing began in 1949. Runners travel on foot beside burros, recalling the region’s mining history.</div>',unsafe_allow_html=True)
    with b:
        st.markdown('<div class="card"><b>🐴 A team with different needs</b>Animal behaviour can be subtle. Support depends on observations, handler knowledge and qualified review.</div>',unsafe_allow_html=True)
    with c:
        st.markdown('<div class="card"><b>🧪 A place to rehearse</b>Combine delayed updates, missing confirmations and transport limits. Find a broken assumption before relying on the software.</div>',unsafe_allow_html=True)
    st.caption("Sources: [Burro Days history](https://burrodays.org/history/) · [WPBA recommendations](https://www.packburroracing.org/programs/rules) · [Donkey behaviour](https://www.ivis.org/library/clinical-companion-of-donkey-2nd-edition/behaviour)")


def replay():
    st.title("Replay the recorded effort")
    available=(ROOT/"private/workout.sqlite").exists() and not PUBLIC
    real=st.toggle("Use my private Apple Watch workout", value=available, disabled=not available)
    data=watch.load(real)
    r=data["race"]
    st.info("REAL DATA · This workout and its exact course are served locally. The illustration follows recorded timestamps." if real else "PUBLIC SIMULATION · This course and its sample readings are fictional. My real workout is available only in the private local mode.")
    components.html(replay_html(data,real),height=540,scrolling=False)
    metric_row([("Watch distance",f'{r["recorded_distance_m"]/1000:.2f} km',"Recorded total"),
        ("Elapsed",f'{int(r["elapsed_s"])//60}m {int(r["elapsed_s"])%60:02d}s',"Recorded timestamps"),
        ("Sample mean HR",f'{r["avg_hr_bpm"]:.0f} bpm',"Arithmetic mean of imported samples"),
        ("Active energy",f'{r["energy_kcal"]:.0f} kcal',"Apple exported total")])
    hr=pd.DataFrame(data["hr"])
    fig=go.Figure(go.Scatter(x=hr.elapsed_s/60,y=hr.bpm,line_color="#087f75",fill="tozeroy",fillcolor="rgba(8,127,117,.08)"))
    fig.update_layout(height=245,margin=dict(l=15,r=15,t=15,b=15),xaxis_title="Elapsed minutes",yaxis_title="Runner heart rate (bpm)",paper_bgcolor="#F8F6F0",plot_bgcolor="#F8F6F0")
    st.plotly_chart(fig,width="stretch")
    if data["statistics"]:
        st.subheader("Every numeric metric exported with this workout")
        stats=pd.DataFrame(data["statistics"])
        st.dataframe(stats[["label","unit","average","minimum","maximum","total","provenance"]],hide_index=True,width="stretch")
        st.caption("Exported averages can differ from an arithmetic sample mean. Step and energy totals are exported interval quantities. Unavailable fields remain blank.")
        samples=pd.DataFrame(data["samples"])
        if not samples.empty:
            options=list(dict.fromkeys(samples.metric_type))
            chosen=st.selectbox("Explore a sensor timeline",options,format_func=lambda k:k.replace("HKQuantityTypeIdentifier",""))
            series=samples[samples.metric_type==chosen]
            fig=go.Figure(go.Scatter(x=series.elapsed_s/60,y=series.value,line_color="#BD792A",mode="lines"))
            fig.update_layout(height=245,xaxis_title="Elapsed minutes",yaxis_title=f'Sample value ({series.unit.iloc[0]})',margin=dict(l=15,r=15,t=15,b=15),paper_bgcolor="#F8F6F0",plot_bgcolor="#F8F6F0")
            st.plotly_chart(fig,width="stretch")
    st.subheader("Open the full Grafana analysis")
    uid="burro-community-watch" if real else "burro-community-public"
    base=os.environ.get("BURRO_GRAFANA_URL","http://127.0.0.1:3047")
    st.link_button("Open Grafana: metrics, geographic map & animation ↗",f"{base}/d/{uid}?orgId=1&kiosk")
    if st.toggle("Show Grafana inside the demo", value=False):
        components.iframe(f"{base}/d/{uid}?orgId=1&kiosk",height=1050,scrolling=True)
    st.caption("No animal biometric sensor was used. Heart rate, stops and route position do not establish Miles’s emotional or clinical state.")


def rehearse():
    st.markdown('<div class="eyebrow">FICTIONAL INCIDENT · ACTUAL EXECUTABLE LOGIC</div>',unsafe_allow_html=True)
    st.title("The runner returned. Is the team accounted for?")
    st.write("A fictional runner requests withdrawal. A handler asks for review. The first transport proposal has one animal slot, while a fictional handler-entered companion requirement needs two. A checkpoint message arrives late.")
    t=st.slider("Move through the simulated incident",min_value=0,max_value=260,value=160,step=5)
    s=flagship();before=reconcile(s,t,legacy=True);after=reconcile(s,t)
    a,b=st.columns(2)
    with a:
        st.subheader("Before repair · seeded fault")
        if before.status=="RESOLVED":st.error("RESOLVED — runner return alone closes the incident")
        else:st.warning("OPEN — runner has not returned")
        st.caption("Intentionally faulty comparison policy, created for this exercise.")
    with b:
        st.subheader("After repair · evidence required")
        if after.status=="RESOLVED":st.success("RESOLVED — all configured confirmations are present")
        else:st.warning("OPEN — required confirmations are still missing")
        st.caption("A support request remains visible until every configured requirement is satisfied.")
    metric_row([("Runner return","Confirmed" if after.runner_returned else "Unknown","Checkpoint confirmation"),
        ("Burro handoff","Confirmed" if after.burro_returned else "Unknown","Handler confirmation"),
        ("Qualified review","Confirmed" if after.review_cleared else "Pending","Fictional veterinarian event"),
        ("Transport","Approved" if after.transport_approved else "Pending","Identity, companion & capacity checks")])
    if after.blocked_reasons:
        st.write("**What still needs attention**")
        for reason in after.blocked_reasons:st.write(f"• {reason}")
    events=[e.model_dump(mode="json") for e in s.events if e.received_s<=t]
    st.dataframe(pd.DataFrame(events)[["event_id","kind","source","occurred_s","received_s","subject_id"]] if events else pd.DataFrame(),hide_index=True,width="stretch")
    st.caption(f"Duplicate deliveries ignored: {after.duplicate_events}. A late observation cannot substitute for a return confirmation. These roles are simulation labels, not production authentication.")
    with st.expander("See the repair in code"):
        st.code('before: resolved = runner_returned\n\nafter: resolved = (runner_returned and burro_returned\n                   and qualified_review_confirmed\n                   and handler_approved_feasible_transport)',language="python")
    st.info("People choose whether to pause or withdraw. Qualified handlers and veterinary professionals assess animal welfare. This prototype rehearses coordination; it issues no clinical or animal-handling instructions.")


def evals():
    st.title("Prove the software change")
    st.write("The same scenarios run against the seeded faulty policy and the repaired policy. A separate evidence oracle checks return identities, review requirements and transport feasibility.")
    report=read_json("evidence/evaluation.json")
    if st.button("Run 100 cases + 150 held-out cases",type="primary"):
        with st.spinner("Replaying cases against the independent oracle…"):
            report={"before":evaluate(legacy=True),"after":evaluate(),"held_out":evaluate(count=150,seed_start=970000),"security":security_checks()}
        st.session_state["eval_report"]=report
    report=st.session_state.get("eval_report",report)
    if not report:st.info("Run the suite to produce measured results.");return
    metric_row([("Before · false closures",str(report["before"]["false_closures"]),f'Out of {report["before"]["cases"]} synthetic cases'),
        ("After · false closures",str(report["after"]["false_closures"]),f'Out of {report["after"]["cases"]} identical cases'),
        ("Held-out pass rate",f'{report["held_out"]["pass_rate"]:.0%}',f'{report["held_out"]["cases"]} additional seeds'),
        ("Output & egress checks",f'{sum(c["passed"] for c in report["security"])} / {len(report["security"])}',"Schema, citations, authority & public-source allowlist")])
    chart=go.Figure([go.Bar(name="Passed",x=["Before repair","After repair","Held-out"],y=[report[k]["cases"]-report[k]["mismatches"] for k in ["before","after","held_out"]],marker_color="#087f75"),
        go.Bar(name="Failed",x=["Before repair","After repair","Held-out"],y=[report[k]["mismatches"] for k in ["before","after","held_out"]],marker_color="#E79169")])
    chart.update_layout(barmode="stack",height=310,yaxis_title="Synthetic protocol cases",paper_bgcolor="#F8F6F0",plot_bgcolor="#F8F6F0",margin=dict(l=15,r=15,t=15,b=15))
    st.plotly_chart(chart,width="stretch")
    with st.expander("Inspect every evaluated case"):
        st.dataframe(pd.DataFrame(report["after"]["results"]),hide_index=True,width="stretch")
    st.caption("These results measure the specified software protocol. They do not demonstrate reduced distress, clinical accuracy or real-world event safety. Held-out seeds use the same scenario grammar.")
    st.subheader("Observability you can inspect")
    a,b=st.columns(2)
    with a:st.link_button("Grafana rehearsal telemetry ↗","http://127.0.0.1:3047/d/burro-community-ops?orgId=1&kiosk")
    with b:st.link_button("Prometheus exposition ↗","http://127.0.0.1:8797/metrics")
    trace=rows("spans")[:20]
    st.dataframe(pd.DataFrame(trace),hide_index=True,width="stretch")


def guardrails():
    st.title("Care needs judgment. Software needs boundaries.")
    st.write("The prototype protects the distinction between observations, AI proposals, simulation events and human decisions.")
    a,b,c=st.columns(3)
    for col,title,body in [(a,"🐴 Animal welfare","The watch measures the runner. Animal concerns come from direct observations and qualified review. Companion needs are recorded individually."),
        (b,"🤝 Human dignity","A voluntary support request is not a diagnosis. The vision includes graceful withdrawal and a private debrief; this prototype uses fictional requests."),
        (c,"🔐 Data boundaries","Raw Health, GPS and biometric data stay local. Model requests contain only approved public source summaries. Credentials never appear in the UI or repository.")]:
        with col:st.markdown(f'<div class="card"><b>{title}</b>{body}</div>',unsafe_allow_html=True)
    st.subheader("Run the adversarial checks")
    checks=security_checks()
    st.dataframe(pd.DataFrame(checks),hide_index=True,width="stretch")
    st.write("**Executable protections:** strict schemas; allowlisted citations; no model authority to approve actions; identity checks; duplicate handling; read-only workout queries; loopback-only services; no arbitrary URL fetch, shell tool or file browser in the app.")
    st.write("**Before community deployment:** authenticated roles, participant consent, expert review, an event-specific procedure and field validation. The prototype’s declared roles do not authenticate real people.")
    st.caption("Source validation proves that a citation ID is recognized, not that every generated sentence is supported. Human factual review remains required.")


def architecture():
    st.title("Follow the evidence")
    st.image(str(ROOT/"assets/architecture.png"),width="stretch")
    st.image(str(ROOT/"assets/flow.png"),width="stretch")
    st.subheader("Technology map")
    technologies=read_json("data/technologies.json",[])
    st.dataframe(pd.DataFrame(technologies),hide_index=True,width="stretch")
    st.caption("The map names implemented components and optional future integrations separately. A configured API key alone is not evidence that a technology was used.")


def ai_lab():
    st.title("Let AI explore the overlooked cases")
    st.write("A configured language model analyzes approved public race and donkey-behaviour summaries, then proposes structured fictional scenarios. Each candidate is validated and mapped to a bounded simulator case. It cannot issue approvals.")
    recorded=read_json("evidence/ai-exploration.json")
    from burro.ai import api_key,mistral_key,fireworks_key,explore
    provider=st.selectbox("Scenario provider",["Fireworks","Mistral","OpenAI"])
    ready={"Fireworks":fireworks_key,"Mistral":mistral_key,"OpenAI":api_key}[provider]()
    if st.button("Generate new scenarios",disabled=PUBLIC or not ready,type="primary"):
        try:
            with st.spinner("Analyzing public source summaries…"):recorded=explore(provider)
            st.session_state["exploration"]=recorded
        except Exception as error:
            st.error(f"AI exploration could not complete ({type(error).__name__}). Recorded results remain available.")
    recorded=st.session_state.get("exploration",recorded)
    if recorded:
        metric_row([("Provider",recorded["provider"],recorded["model"]),("Input tokens",str(recorded["input_tokens"]),"Observed API usage"),
            ("Output tokens",str(recorded["output_tokens"]),"Observed API usage"),("Latency",f'{recorded["duration_ms"]/1000:.1f}s',"Measured wall time")])
        st.caption(recorded["egress"])
        from burro.guardrails import grounding_review
        reviews=grounding_review(recorded["exploration"])
        for i,candidate in enumerate(recorded["exploration"]["candidates"]):
            with st.expander(candidate["title"],expanded=i==0):
                st.write(candidate["explanation"])
                st.caption("Fictional candidate · human review required · cited IDs: "+", ".join(candidate["source_ids"]))
                flagged=reviews[i]["flags"]
                if flagged:st.warning("Source review needed: "+"; ".join(flagged))
                else:st.caption("No phrase flags detected. This does not prove factual grounding; human review is required.")
                if st.button("Test this failure family",key=f"candidate-{i}",disabled=bool(flagged)):
                    scenario=rehearsal(1407,variant=candidate["failure_kind"])
                    outcome=reconcile(scenario)
                    st.warning(f"Simulator status: {outcome.status}. "+"; ".join(outcome.blocked_reasons)) if outcome.status=="OPEN" else st.success("Configured confirmations satisfied; late report did not regress status.")
        st.write("**Model uncertainty:** "+recorded["exploration"]["uncertainty"])
    else:st.info("Configure a local model key to run exploration. The deterministic rehearsal and evaluations work without it.")
    st.subheader("Evidence sources")
    for source in read_json("data/sources.json",[]):
        st.markdown(f'[{source["title"]}]({source["url"]}) — {source["summary"]}')


def vision():
    st.title("From my race to a community tool")
    st.write("The vision is to help organizers, runners, handlers and volunteers practice support together, while keeping responsibility with people who know the animal and the event.")
    if (ROOT/"assets/community.png").exists():st.image(str(ROOT/"assets/community.png"),width="stretch")
    a,b,c=st.columns(3)
    for col,title,body in [(a,"Before the race","Practice checkpoint handoffs, event-specific procedures, borrowed-burro preparation and support requests."),
        (b,"During the race","Maintain separate return evidence for both teammates, preserve uncertainty and show unresolved support needs."),
        (c,"After the race","Hold a voluntary debrief. Use anonymized operational lessons to improve the next rehearsal.")]:
        with col:st.markdown(f'<div class="card"><b>{title}</b>{body}</div>',unsafe_allow_html=True)
    st.write("The current build demonstrates one fictional incident, a local real-data replay, structured AI scenario exploration and reproducible protocol evaluations. Community demand and welfare outcomes still need interviews, qualified review and field research.")
    links=read_json("data/submission-links.json",{})
    if links.get("repository"):st.link_button("Public repository ↗",links["repository"])
    if links.get("video"):st.link_button("Watch the five-minute demo ↗",links["video"])
    if links.get("document"):st.link_button("Submission Google Doc ↗",links["document"])


PAGES={name:st.Page(fn,title=name,url_path=slug,default=name=="Start") for name,fn,slug in [
    ("Start",start,"start"),("Watch replay",replay,"watch"),("Rehearse",rehearse,"rehearse"),("Evals",evals,"evals"),
    ("Guardrails",guardrails,"guardrails"),("Architecture",architecture,"architecture"),("AI lab",ai_lab,"ai"),("Vision",vision,"vision")]}
st.navigation(list(PAGES.values()),position="top").run()
