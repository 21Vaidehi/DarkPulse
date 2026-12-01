import csv,json,math
from pathlib import Path
from ml_model import FEATURES,extract_features,sigmoid
BASE=Path(__file__).resolve().parents[1]; rows=[]
with (BASE/'data'/'url_training.csv').open(encoding='utf-8') as f:
    for r in csv.DictReader(f): rows.append((extract_features(r['url']),int(r['label'])))
mean={k:sum(x[k] for x,y in rows)/len(rows) for k in FEATURES}; std={k:(sum((x[k]-mean[k])**2 for x,y in rows)/len(rows))**.5 or 1 for k in FEATURES}
w={k:0.0 for k in FEATURES}; b=0.0; lr=.08
for _ in range(1600):
    gw={k:0 for k in FEATURES}; gb=0
    for x,y in rows:
        z=b+sum(w[k]*((x[k]-mean[k])/std[k]) for k in FEATURES); e=sigmoid(z)-y; gb+=e
        for k in FEATURES: gw[k]+=e*((x[k]-mean[k])/std[k])
    b-=lr*gb/len(rows)
    for k in FEATURES:w[k]-=lr*gw[k]/len(rows)
tp=tn=fp=fn=0
for x,y in rows:
    p=sigmoid(b+sum(w[k]*((x[k]-mean[k])/std[k]) for k in FEATURES)); q=p>=.5
    if q and y:tp+=1
    elif not q and not y:tn+=1
    elif q:fp+=1
    else:fn+=1
acc=(tp+tn)/len(rows); prec=tp/(tp+fp) if tp+fp else 0; rec=tp/(tp+fn) if tp+fn else 0; f1=2*prec*rec/(prec+rec) if prec+rec else 0
m={'model_version':'1.0','algorithm':'Logistic Regression','threshold':.5,'features':FEATURES,'mean':mean,'std':std,'weights':w,'bias':b,'metrics':{'accuracy':acc,'precision':prec,'recall':rec,'f1':f1,'samples':len(rows)}}
(BASE/'backend'/'model.json').write_text(json.dumps(m,indent=2),encoding='utf-8')
print('DarkPulse AI model trained | Accuracy %.3f | Precision %.3f | Recall %.3f | F1 %.3f'%(acc,prec,rec,f1))
