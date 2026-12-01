import re, math
from urllib.parse import urlparse

SUSPICIOUS_WORDS={'login':14,'verify':16,'account':12,'password':18,'secure':8,'update':10,'wallet':18,'signin':14,'confirm':14,'reset':12,'bank':16,'invoice':10}

def analyze_url(url):
    u=url.strip(); indicators=[]; score=0
    p=urlparse(u if '://' in u else 'http://'+u); host=p.hostname or ''
    scheme=p.scheme.lower(); path=(p.path or '').lower(); full=u.lower()
    if scheme=='http': score+=12; indicators.append('Unencrypted HTTP')
    if host.endswith('.onion'): score+=8; indicators.append('Tor .onion context (not inherently malicious)')
    if len(host)>45: score+=12; indicators.append('Unusually long hostname')
    if '@' in (p.netloc or ''): score+=18; indicators.append('@ symbol in authority')
    if '%' in full: score+=6; indicators.append('Percent-encoded URL content')
    if host.count('.')>=4: score+=8; indicators.append('Deep subdomain structure')
    for word,pts in SUSPICIOUS_WORDS.items():
        if word in path or word in host: score+=pts; indicators.append(f'Security-sensitive keyword: {word}')
    if re.search(r'xn--',host): score+=15; indicators.append('Punycode hostname')
    if re.search(r'\d{5,}',host): score+=8; indicators.append('Numeric-heavy hostname')
    score=min(100,score)
    severity='Critical' if score>=80 else 'High' if score>=60 else 'Medium' if score>=30 else 'Low'
    if score>=80: action='Block or isolate according to policy; investigate immediately.'
    elif score>=60: action='Do not submit credentials; investigate the domain and related activity.'
    elif score>=30: action='Review indicators before proceeding.'
    else: action='No strong local indicators detected; continue normal monitoring.'
    return {'url':u,'host':host,'score':score,'severity':severity,'indicators':indicators,'action':action}

def network_risk(remote,status,process):
    score=0; reasons=[]
    if status in ('SYN_SENT','SYN_RECV'): score+=8; reasons.append('Connection handshake in progress')
    try:
        port=int((remote or '').rsplit(':',1)[-1])
        if port in (23,2323): score+=35; reasons.append('Legacy Telnet port')
        elif port in (445,3389): score+=10; reasons.append('Sensitive remote-service port')
    except: pass
    if process in ('powershell.exe','cmd.exe','wscript.exe','cscript.exe'): score+=5; reasons.append('Command/script process context')
    sev='Critical' if score>=80 else 'High' if score>=60 else 'Medium' if score>=30 else 'Low'
    return score,sev,reasons

def risk_label(score): return 'Critical' if score>=80 else 'High' if score>=60 else 'Medium' if score>=30 else 'Low'
