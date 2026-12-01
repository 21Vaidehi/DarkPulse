import json, math
from pathlib import Path
FEATURES=['url_length','host_length','subdomains','is_https','suspicious_tokens','special_chars','encoded_chars','has_onion','numeric_host','path_depth']
TOKENS=['login','verify','secure','account','update','password','wallet','free','bonus','download','confirm','signin','bank']
def extract_features(url):
    from urllib.parse import urlparse
    u=urlparse(url if '://' in url else 'http://'+url); host=(u.hostname or '').lower(); path=u.path or ''
    return {'url_length':len(url),'host_length':len(host),'subdomains':max(0,len(host.split('.'))-2),'is_https':int(u.scheme.lower()=='https'),'suspicious_tokens':sum(t in url.lower() for t in TOKENS),'special_chars':sum(url.count(c) for c in ['@','%','=','&','_','-']),'encoded_chars':url.count('%'),'has_onion':int(host.endswith('.onion')),'numeric_host':int(host.replace('.','').isdigit()),'path_depth':len([x for x in path.split('/') if x])}
def sigmoid(z): return 0 if z<-60 else 1 if z>60 else 1/(1+math.exp(-z))
def load_model(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def predict(model,f):
    z=model['bias']
    for k in FEATURES: z+=model['weights'][k]*((f[k]-model['mean'][k])/(model['std'][k] or 1))
    p=sigmoid(z); return p,('Suspicious' if p>=model.get('threshold',.5) else 'Benign')
