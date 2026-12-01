from flask import Flask, jsonify, request, send_from_directory, redirect
from flask_cors import CORS
from pathlib import Path
from datetime import datetime, timezone
import json, os
from database import init_db,execute,now
from auth import register,login
from detection import analyze_url,risk_label
from ml_model import load_model, extract_features, predict
from telemetry import system,top_processes

ROOT=Path(__file__).resolve().parents[1]; FRONT=ROOT/'frontend'
ML=load_model(ROOT/'backend'/'model.json')
app=Flask(__name__,static_folder=None); CORS(app)

@app.after_request
def prevent_stale_frontend_cache(response):
    # Prevent an old cached app_core.js from masking a newly extracted fixed build.
    if request.path == '/' or request.path.startswith('/api/') or request.path.endswith(('.js', '.css', '.html')):
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response

init_db()

def event_from_url(a,source='Browser Extension'):
    if a['score']<30: return None
    eid=execute('INSERT INTO events(title,event_type,severity,risk_score,source,description,evidence,status,detected_at) VALUES(?,?,?,?,?,?,?,?,?)',('Suspicious URL detected','URL Threat',a['severity'],a['score'],source,'Browser navigation matched local threat indicators.',json.dumps(a['indicators']),'New',now()))
    execute('INSERT INTO audit_log(action,details,created_at) VALUES(?,?,?)',('URL_DETECTED',json.dumps({'event_id':eid,'url':a['url'],'score':a['score']}),now()))
    return eid

def create_incident_if_needed(event_id):
    e=execute('SELECT * FROM events WHERE id=?',(event_id,),True,True)
    if not e or e['risk_score']<60:return None
    code='INC-'+datetime.now().strftime('%Y%m%d')+'-'+str(event_id).zfill(4)
    try:
        return execute('INSERT INTO incidents(incident_code,title,severity,risk_score,status,summary,evidence,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)',(code,e['title'],e['severity'],e['risk_score'],'New',e['description'],e['evidence'],e['detected_at'],now()))
    except:return None

@app.get('/')
def root(): return send_from_directory(FRONT,'index.html')
@app.get('/login')
def log(): return send_from_directory(FRONT,'login.html')
@app.get('/<path:path>')
def static(path):
    if path.startswith('api/'): return jsonify(error='not found'),404
    p=FRONT/path
    return send_from_directory(FRONT,path) if p.exists() and p.is_file() else send_from_directory(FRONT,'index.html')

@app.get('/api/health')
def health(): return jsonify(application='DarkPulse',status='running',build_id='2026-10-11-personal-security-v1',app_root=str(ROOT),timestamp=now(),database='SQLite',mode='Defensive local monitoring',ai_model=ML.get('model_version','1.0'),ai_algorithm=ML.get('algorithm','Logistic Regression'),ai_metrics=ML.get('metrics',{}))
@app.post('/api/auth/register')
def api_register():
    d=request.json or {}; ok,msg=register(d.get('full_name',''),d.get('email',''),d.get('password','')); return jsonify(ok=ok,message=msg),200 if ok else 400
@app.post('/api/auth/login')
def api_login():
    d=request.json or {}; u=login(d.get('email',''),d.get('password','')); return jsonify(ok=bool(u),user=u,message='Signed in' if u else 'Invalid credentials'),200 if u else 401

@app.get('/api/telemetry')
def api_telemetry():
    try:
        return jsonify(system=system(),processes=top_processes())
    except Exception as exc:
        # Return JSON diagnostics rather than Flask's generic HTML error page.
        app.logger.exception('Telemetry collection failed')
        return jsonify(error='Local telemetry collection failed',detail=str(exc)),503
@app.get('/api/summary')
def summary():
    s={}
    for k,q in {'threats':'SELECT COUNT(*) n FROM events','alerts':"SELECT COUNT(*) n FROM events WHERE status!='Resolved'",'incidents':'SELECT COUNT(*) n FROM incidents WHERE status NOT IN (\'Resolved\',\'False Positive\')','urls':'SELECT COUNT(*) n FROM browser_events','network':'SELECT COUNT(*) n FROM network_events'}.items(): s[k]=execute(q,(),True,True)['n']
    last=execute('SELECT * FROM browser_events ORDER BY id DESC LIMIT 1',(),True,True); last=dict(last) if last else None
    sev=execute('SELECT severity,COUNT(*) n FROM events GROUP BY severity',(),True); s['severity']={r['severity']:r['n'] for r in sev}; s['last_browser']=last
    return jsonify(s)

@app.post('/api/analyze-url')
def analyze():
    d=request.json or {}; a=analyze_url(d.get('url','')); eid=None
    if a['url'].startswith(('http://','https://')):
        f=extract_features(a['url']); prob,label=predict(ML,f)
        # Combine explainable rule score with ML probability; keep AI confidence separate.
        a['ml_probability']=round(prob,4); a['ml_label']=label; a['model_version']=ML.get('model_version','1.0')
        a['score']=min(100, round(a['score']*0.45 + prob*100*0.55))
        a['severity']=risk_label(a['score'])
        a['indicators'].append(f'Local ML model: {label} ({prob:.0%} confidence)')
        execute('INSERT INTO browser_events(url,host,event_type,risk_score,severity,indicators,detected_at) VALUES(?,?,?,?,?,?,?)',(a['url'],a['host'],'navigation',a['score'],a['severity'],json.dumps(a['indicators']),now()))
        eid=event_from_url(a,d.get('source','Browser Extension'))
        if eid:create_incident_if_needed(eid)
    return jsonify(**a,event_id=eid,blocked=False)

@app.post('/api/test-event')
def test_event():
    a=analyze_url('http://example.com/login/verify/account/password/secure/update'); a['score']=82; a['severity']='Critical'; a['indicators'].append('Controlled DarkPulse demonstration event')
    execute('INSERT INTO browser_events(url,host,event_type,risk_score,severity,indicators,detected_at) VALUES(?,?,?,?,?,?,?)',(a['url'],a['host'],'controlled_demo',a['score'],a['severity'],json.dumps(a['indicators']),now()))
    eid=event_from_url(a,'Controlled Demo — clearly labelled'); iid=create_incident_if_needed(eid)
    return jsonify(ok=True,event_id=eid,incident_id=iid,**a)

@app.get('/api/events')
def events():
    limit=min(int(request.args.get('limit',100)),300); rows=execute('SELECT * FROM events ORDER BY id DESC LIMIT ?', (limit,),True); return jsonify(events=[dict(r) for r in rows])

@app.get('/api/search')
def search_api():
    q=request.args.get('q','').strip()[:120]
    if not q:
        return jsonify(results=[])
    like=f'%{q}%'; results=[]
    rows=execute('SELECT id,title,event_type,severity,risk_score,source,description,detected_at,status FROM events WHERE title LIKE ? OR event_type LIKE ? OR source LIKE ? OR description LIKE ? ORDER BY id DESC LIMIT 25',(like,like,like,like),True)
    for r in rows:
        x=dict(r); x['kind']='Event'; results.append(x)
    rows=execute('SELECT id,url,host,event_type,severity,risk_score,detected_at FROM browser_events WHERE url LIKE ? OR host LIKE ? ORDER BY id DESC LIMIT 25',(like,like),True)
    for r in rows:
        x=dict(r); x['kind']='Browser Event'; x['title']=x.get('host') or x.get('url'); results.append(x)
    rows=execute('SELECT id,incident_code,title,severity,risk_score,status,summary,created_at FROM incidents WHERE title LIKE ? OR incident_code LIKE ? OR summary LIKE ? ORDER BY id DESC LIMIT 25',(like,like,like),True)
    for r in rows:
        x=dict(r); x['kind']='Incident'; x['detected_at']=x.get('created_at'); results.append(x)
    results.sort(key=lambda x:x.get('detected_at') or '', reverse=True)
    return jsonify(results=results[:40])
@app.get('/api/browser-events')
def browser_events():
    rows=execute('SELECT * FROM browser_events ORDER BY id DESC LIMIT 100',(),True); return jsonify(events=[dict(r) for r in rows])
@app.get('/api/network-events')
def network_events():
    rows=execute('SELECT * FROM network_events ORDER BY id DESC LIMIT 100',(),True); return jsonify(events=[dict(r) for r in rows])
@app.get('/api/incidents')
def incidents():
    rows=execute('SELECT * FROM incidents ORDER BY id DESC LIMIT 100',(),True); return jsonify(incidents=[dict(r) for r in rows])
@app.patch('/api/incidents/<int:iid>')
def update_incident(iid):
    d=request.json or {}; status=d.get('status','Investigating')
    allowed={'New','Investigating','Resolved','False Positive'}
    if status not in allowed: return jsonify(ok=False,error='Invalid incident status'),400
    existing=execute('SELECT id FROM incidents WHERE id=?',(iid,),True,True)
    if not existing: return jsonify(ok=False,error='Incident not found'),404
    execute('UPDATE incidents SET status=?,updated_at=? WHERE id=?',(status,now(),iid))
    execute('INSERT INTO audit_log(action,details,created_at) VALUES(?,?,?)',('INCIDENT_STATUS_UPDATED',json.dumps({'incident_id':iid,'status':status}),now()))
    return jsonify(ok=True,id=iid,status=status)

@app.get('/api/analytics')
def analytics():
    sev=execute('SELECT severity,COUNT(*) n FROM events GROUP BY severity',(),True)
    typ=execute('SELECT event_type,COUNT(*) n FROM events GROUP BY event_type',(),True)
    timeline=execute("SELECT substr(detected_at,1,10) day,COUNT(*) n FROM events GROUP BY day ORDER BY day DESC LIMIT 14",(),True)
    return jsonify(severity=[dict(r) for r in sev],types=[dict(r) for r in typ],timeline=[dict(r) for r in reversed(timeline)])
@app.get('/api/reports')
def reports():
    return jsonify(generated_at=now(),summary=summary().json,events=events().json,incidents=incidents().json)
@app.post('/api/ingest-network')
def ingest_network():
    d=request.json or {}; execute('INSERT INTO network_events(local_address,remote_address,status,process_name,pid,risk_score,severity,reason,detected_at) VALUES(?,?,?,?,?,?,?,?,?)',(d.get('local'),d.get('remote'),d.get('status'),d.get('process'),d.get('pid'),d.get('risk_score',0),d.get('severity','Low'),d.get('reason',''),now())); return jsonify(ok=True)

if __name__=='__main__': app.run(host='127.0.0.1',port=5000,debug=False)
