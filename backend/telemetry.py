import psutil, socket, os
from detection import network_risk, risk_label

def system():
    cpu=psutil.cpu_percent(interval=0.15); vm=psutil.virtual_memory(); # Use the current system drive/root. On Windows, '/' may not be a valid disk mountpoint.
    disk_root = os.path.abspath(os.sep)
    try:
        disk = psutil.disk_usage(disk_root)
    except (OSError, PermissionError):
        # On Windows, fall back to the drive containing the current working directory.
        drive = os.path.splitdrive(os.path.abspath(os.getcwd()))[0]
        try:
            disk = psutil.disk_usage((drive + os.sep) if drive else os.getcwd())
        except (OSError, PermissionError):
            disk = None
    pids=psutil.pids()
    conns=[]
    try:
        for c in psutil.net_connections(kind='inet')[:150]:
            l=f'{c.laddr.ip}:{c.laddr.port}' if c.laddr else ''
            r=f'{c.raddr.ip}:{c.raddr.port}' if c.raddr else ''
            pname='unknown'
            if c.pid:
                try: pname=psutil.Process(c.pid).name()
                except: pass
            rs,sev,reasons=network_risk(r,c.status,pname)
            conns.append({'local':l,'remote':r,'status':c.status,'pid':c.pid,'process':pname,'risk_score':rs,'severity':sev,'reason':'; '.join(reasons)})
    except Exception: pass
    return {'cpu_percent':round(cpu,1),'memory_percent':round(vm.percent,1),'memory_used_gb':round(vm.used/1e9,2),'memory_total_gb':round(vm.total/1e9,2),'disk_percent':round(disk.percent,1) if disk else None,'process_count':len(pids),'connection_count':len(conns),'connections':conns}

def top_processes(limit=20):
    out=[]
    for p in psutil.process_iter(['pid','name','cpu_percent','memory_percent']):
        try:
            d=p.info; out.append({'pid':d['pid'],'name':d['name'] or 'unknown','cpu':round(d['cpu_percent'] or 0,1),'memory':round(d['memory_percent'] or 0,1)})
        except: pass
    return sorted(out,key=lambda x:(x['cpu'],x['memory']),reverse=True)[:limit]
