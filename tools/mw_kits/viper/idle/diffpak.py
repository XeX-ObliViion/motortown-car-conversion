import sys,hashlib,subprocess,shutil;from pathlib import Path
r=str(Path.home()/'tools/repak/bin/repak.exe')
def t(p,o):
    shutil.rmtree(o,ignore_errors=True);subprocess.run([r,'unpack','-q','-o',o,p],check=True);R={x.relative_to(o).as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in Path(o).rglob('*') if x.is_file()};shutil.rmtree(o);return R
a=t(sys.argv[1],'fin/a');b=t(sys.argv[2],'fin/b');print(len(a),len(b));print('\n'.join(sorted(('+ ' if k not in a else '- ' if k not in b else '~ ')+k for k in a.keys()|b.keys() if a.get(k)!=b.get(k))))
