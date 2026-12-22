"""Builds the dedicated server and the headless test client without a .NET SDK, with the compiler and runtime inside a Unity editor.
Usage: python3 build.py [output folder]. With an SDK use `dotnet publish` instead, see README.md. UNITY_DATA points at Editor/Data."""
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.join(HERE, '../Unity/Assets/Nexus/Core')
DATA = os.environ.get('UNITY_DATA', '/opt/unity/ed/Editor/Data')
DOTNET = DATA+'/NetCoreRuntime/dotnet'


def runtime():
    root = DATA+'/NetCoreRuntime/shared/Microsoft.NETCore.App'
    return sorted(glob.glob(root+'/*'))[-1]


def build(out, name, files):
    rt = runtime()
    refs = [f for f in glob.glob(rt+'/*.dll') if os.path.basename(f).startswith(('System', 'netstandard', 'mscorlib', 'Microsoft')) and 'Native' not in f]
    rsp = os.path.join(out, name+'.rsp')
    lines = ['-nostdlib', '-noconfig', '-langversion:9', '-target:exe', '-optimize+', '-debug:embedded', '-nowarn:1701,1702', '-out:'+os.path.join(out, name+'.dll')]
    lines += ['-r:'+r for r in refs]+['"%s"' % f for f in files]
    with open(rsp, 'w') as f:
        f.write('\n'.join(lines))
    r = subprocess.run([DOTNET, DATA+'/DotNetSdkRoslyn/csc.dll', '@'+rsp], capture_output=True, text=True)
    os.remove(rsp)
    errors = sorted({x for x in r.stdout.splitlines() if ' error ' in x or x.startswith('error')})
    print(name+':', len(errors), 'errors')
    for e in errors[:40]:
        print('  ', e)
    if r.returncode:
        sys.exit(1)
    v = os.path.basename(rt)
    with open(os.path.join(out, name+'.runtimeconfig.json'), 'w') as f:
        f.write('{"runtimeOptions":{"tfm":"net%s.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"},"configProperties":{"System.GC.Concurrent":true}}}' % (v.split('.')[0], v))


def main(out):
    os.makedirs(out, exist_ok=True)
    core = sorted(glob.glob(CORE+'/**/*.cs', recursive=True))
    build(out, 'nexus-server', core+[HERE+'/Program.cs'])
    build(out, 'nexus-client', core+sorted(glob.glob(HERE+'/Client/*.cs')))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out'))
