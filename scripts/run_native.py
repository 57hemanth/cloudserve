"""FR-09/NFR-01: run the API and optional Prometheus/Grafana natively, with no containers or local LLMs."""
import argparse
import hashlib
import os
import platform
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import tarfile
import time
from pathlib import Path
import httpx
from dotenv import dotenv_values
from src.config import ROOT

STATE=ROOT/'storage/native'


def private_write(path: Path,value: str):
    path.parent.mkdir(parents=True,exist_ok=True)
    descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(descriptor,'w') as fh:fh.write(value)
    path.chmod(0o600)


def local_config():
    p=ROOT/'.env'
    values=dict(dotenv_values(p)) if p.exists() else dict(dotenv_values(ROOT/'.env.example'))
    # Preserve existing user-supplied values. Credentials stay in an ignored private file.
    for key in ['ADMIN_TOKEN','GRAFANA_PASSWORD']:
        if not values.get(key):values[key]=secrets.token_urlsafe(32)
    text='\n'.join(f'{k}={v or ""}' for k,v in values.items())+'\n'
    private_write(p,text)
    return values


def install_grafana():
    version='13.3.2'
    system={'Darwin':'darwin','Linux':'linux'}.get(platform.system())
    arch={'arm64':'arm64','aarch64':'arm64','x86_64':'amd64'}.get(platform.machine())
    if not system or not arch:raise RuntimeError('Unsupported native platform for bundled Grafana')
    destination=STATE/f'tools/grafana-{version}-{system}-{arch}'
    binary=destination/'bin/grafana'
    if binary.exists():return binary,destination
    url=f'https://dl.grafana.com/oss/release/grafana-{version}.{system}-{arch}.tar.gz'
    archive=STATE/f'tools/grafana-{version}.{system}-{arch}.tar.gz'
    archive.parent.mkdir(parents=True,exist_ok=True)
    with httpx.Client(timeout=60,follow_redirects=True) as client:
        checksum=client.get(url+'.sha256');checksum.raise_for_status()
        expected=checksum.text.split()[0].lower()
        if len(expected)!=64 or any(c not in '0123456789abcdef' for c in expected):
            raise RuntimeError('Official Grafana checksum is not a SHA-256 digest')
        print(f'Downloading official Grafana {version} for {system}/{arch} into ignored workspace storage...',flush=True)
        digest=hashlib.sha256()
        with client.stream('GET',url) as response:
            response.raise_for_status()
            with archive.open('wb') as fh:
                for part in response.iter_bytes():fh.write(part);digest.update(part)
    if digest.hexdigest()!=expected:
        archive.unlink(missing_ok=True)
        raise RuntimeError('Grafana archive checksum mismatch; refusing to extract or execute it')
    unpack=archive.parent/'unpack'
    if unpack.exists():shutil.rmtree(unpack)
    unpack.mkdir()
    with tarfile.open(archive) as tf:tf.extractall(unpack,filter='data')
    found=list(unpack.glob('*/bin/grafana'))
    if len(found)!=1:raise RuntimeError('Unexpected Grafana archive structure')
    shutil.move(str(found[0].parent.parent),destination)
    shutil.rmtree(unpack);archive.unlink()
    binary.chmod(binary.stat().st_mode|0o100)
    private_write(destination/'verified-sha256.txt',expected+'\n'+url+'\n')
    return binary,destination


def available(port):
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        try:s.bind(('127.0.0.1',port))
        except OSError:raise RuntimeError(f'Port {port} is already in use; choose another port, without stopping unrelated services') from None


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--port',type=int,default=8011)
    ap.add_argument('--monitoring',action='store_true')
    ap.add_argument('--prometheus-port',type=int,default=9091)
    ap.add_argument('--grafana-port',type=int,default=3001)
    ap.add_argument('--install-tools',action='store_true',help='Download official checksum-verified Grafana into workspace storage if missing')
    args=ap.parse_args()
    STATE.mkdir(parents=True,exist_ok=True)
    values=local_config()
    available(args.port)
    env=os.environ.copy();env.update({k:v for k,v in values.items() if v is not None})
    env.update(API_HOST='127.0.0.1',API_PORT=str(args.port))
    commands=[('api',[sys.executable,'-m','src.api'],env)]
    if args.monitoring:
        available(args.prometheus_port);available(args.grafana_port)
        prometheus=shutil.which('prometheus')
        if not prometheus:raise RuntimeError('Install the native prometheus executable first; no Docker fallback is used')
        if args.install_tools:binary,home=install_grafana()
        else:
            binaries=list((STATE/'tools').glob('grafana-*/bin/grafana'))
            if not binaries:raise RuntimeError('Run with --install-tools once to install checksum-verified Grafana locally')
            binary=binaries[0];home=binary.parent.parent
        token=STATE/'prometheus-token';private_write(token,values['ADMIN_TOKEN'])
        config=STATE/'prometheus.yml'
        config.write_text(f'''global:
  scrape_interval: 5s
scrape_configs:
  - job_name: cloudserve
    static_configs:
      - targets: [127.0.0.1:{args.port}]
    authorization:
      type: Bearer
      credentials_file: {token}
''')
        # Monitoring processes do not inherit model-provider credentials.
        monitor_env={k:v for k,v in os.environ.items() if not any(part in k for part in ['API_KEY','TOKEN','PASSWORD','SECRET'])}
        commands.append(('prometheus',[prometheus,'--config.file='+str(config),
            '--storage.tsdb.path='+str(STATE/'prometheus-data'),'--web.listen-address=127.0.0.1:'+str(args.prometheus_port)],monitor_env))
        provisioning=STATE/'grafana-provisioning'
        (provisioning/'datasources').mkdir(parents=True,exist_ok=True)
        (provisioning/'datasources/prometheus.yml').write_text(f'''apiVersion: 1
datasources:
  - name: Prometheus
    uid: cloudserve-prometheus
    type: prometheus
    access: proxy
    url: http://127.0.0.1:{args.prometheus_port}
    isDefault: true
''')
        (provisioning/'dashboards').mkdir(exist_ok=True)
        (provisioning/'dashboards/cloudserve.yml').write_text(f'''apiVersion: 1
providers:
  - name: CloudServe
    type: file
    options:
      path: {ROOT/'monitoring/grafana/dashboards'}
''')
        grafana_env=monitor_env|{'GF_PATHS_HOME':str(home),'GF_PATHS_DATA':str(STATE/'grafana-data'),
            'GF_PATHS_LOGS':str(STATE/'logs'),'GF_PATHS_PLUGINS':str(STATE/'grafana-plugins'),
            'GF_PATHS_PROVISIONING':str(provisioning),'GF_SERVER_HTTP_ADDR':'127.0.0.1',
            'GF_SERVER_HTTP_PORT':str(args.grafana_port),'GF_SECURITY_ADMIN_USER':'admin',
            'GF_SECURITY_ADMIN_PASSWORD':values['GRAFANA_PASSWORD'],'GF_AUTH_ANONYMOUS_ENABLED':'false',
            'GF_PLUGINS_PREINSTALL_DISABLED':'true','GF_PLUGINS_PREINSTALL_AUTO_UPDATE':'false',
            'GF_ANALYTICS_REPORTING_ENABLED':'false','GF_ANALYTICS_CHECK_FOR_UPDATES':'false'}
        commands.append(('grafana',[str(binary),'server','--homepath',str(home)],grafana_env))
    children=[];logs=[]
    def stop(signum,frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,stop)
    try:
        for name,cmd,process_env in commands:
            log=STATE/f'{name}.log';fh=log.open('a');logs.append(fh)
            child=subprocess.Popen(cmd,cwd=ROOT,env=process_env,stdout=fh,stderr=subprocess.STDOUT)
            children.append(child)
            print(f'{name} started (pid {child.pid}); log {log}',flush=True)
        print(f'Support desk: http://127.0.0.1:{args.port}; reviews: /review',flush=True)
        if args.monitoring:print(f'Prometheus: http://127.0.0.1:{args.prometheus_port}; Grafana: http://127.0.0.1:{args.grafana_port}',flush=True)
        print('Operator credentials are in the ignored .env file, never printed. Ctrl-C stops this launcher and its own children.',flush=True)
        while all(c.poll() is None for c in children):time.sleep(.5)
        failed=[c.returncode for c in children if c.poll() is not None]
        raise SystemExit(f'Native service exited: {failed}; inspect storage/native/*.log')
    except KeyboardInterrupt:pass
    finally:
        for child in children:
            if child.poll() is None:child.terminate()
        for child in children:
            try:child.wait(timeout=10)
            except subprocess.TimeoutExpired:child.kill();child.wait()
        for fh in logs:fh.close()


if __name__=='__main__':main()
