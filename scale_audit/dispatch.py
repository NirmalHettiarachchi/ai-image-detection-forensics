"""Trace only this script's own fixed LibRaw test worker on Windows."""
import csv,hashlib,json,subprocess,sys,os,runpy,contextlib
from pathlib import Path
sys.path[:0]=['.','tmp/scale_tools']
dllhash='9741ded60922afcf33289d9a533fa4af9790e3df57ee578542bb2d3461fa19fe'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def worker():
    import raw_sensitivity as rs
    assert rs.rawpy.libraw_version==(0,21,4) and rs.rawpy.__version__=='0.25.1'
    dll=Path(rs.rawpy.__file__).parent/'raw_r.dll'
    assert sha(dll)==dllhash
    root=Path.cwd()
    work=root/'tmp/scale_fixture'
    work.mkdir(exist_ok=True,parents=True)
    os.chdir(work)
    with contextlib.redirect_stdout(sys.stderr):
        vals=runpy.run_path(str(root/'raw_smoke.py'),run_name='__main__')
    os.chdir(root)
    fixture=work/'fixture.dng'
    fixture.write_bytes(vals['dng'].getvalue())
    control={a:rs.hashed(rs.render(fixture,a).tobytes()) for a in ('AHD','VNG')}
    assert control['AHD']==json.loads(Path('raw_check.json').read_text())['sha256']
    print(os.getpid(),os.getppid(),flush=True)
    for r in [dict(file='fixture.dng',**control)]+[x for x in rs.read('followup/manifest.csv') if x['decision']=='include']:
        p=fixture if r['file']=='fixture.dng' else Path('tmp/f2')/r['file']
        if p!=fixture: assert sha(p)==r['sha256']
        for a in ('AHD','VNG'):
            assert input()=='render'
            pixels=rs.render(p,a)
            print(json.dumps(dict(file=r['file'],arm=a,reference=r[a],observed=rs.hashed(pixels.tobytes()))),flush=True)
    input()
def trace(out):
    import frida
    out.mkdir(exist_ok=True,parents=True)
    proc=subprocess.Popen([sys.executable,__file__,'--worker'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    try:
        pid,ppid=map(int,proc.stdout.readline().split())
        assert proc.pid in (pid,ppid)
        session=frida.attach(pid)
        script=session.create_script("""
        const lib=Process.getModuleByName("raw_r.dll");
        const hits=[];
        const symbols=["?ahd_interpolate@LibRaw@@IEAAXXZ","?vng_interpolate@LibRaw@@IEAAXXZ"];
        for (const symbol of symbols) {
          Interceptor.attach(lib.getExportByName(symbol),{onEnter(){hits.push(symbol);}});
        }
        Interceptor.flush();
        rpc.exports={path(){return lib.path},take(){return hits.splice(0)}};
        """)
        script.on("message",lambda msg,data:print(msg,flush=True))
        script.load()
        api=script.exports_sync
        assert sha(api.path())==dllhash
        with open(out/'dispatch.csv','w',newline='') as f:
            for i in range(24):
                print('render',file=proc.stdin,flush=True)
                r=json.loads(proc.stdout.readline())
                hits=api.take()
                r.update(calls='|'.join(hits),equal=r['reference']==r['observed'],dll=dllhash,rawpy='0.25.1',LibRaw='0.21.4',frida=frida.__version__)
                if not i:
                    writer=csv.DictWriter(f,fieldnames=list(r),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(r)
                f.flush()
                print(r['file'],hits,r['equal'],flush=True)
                assert hits==['?'+r['arm'].lower()+'_interpolate@LibRaw@@IEAAXXZ'] and r['equal']
        session.detach()
        print('done',file=proc.stdin,flush=True)
        assert proc.wait(timeout=30)==0
    finally:
        if proc.poll() is None:proc.terminate()
if __name__=='__main__':
    if sys.argv[1:]==['--worker']:worker()
    else:trace(Path(sys.argv[1] if len(sys.argv)>1 else 'tmp/scale_replay'))


