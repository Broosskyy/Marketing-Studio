"""Builds the headless simulation and runs the scripted walkthrough. Usage: python3 build.py build | python3 build.py <seconds> <opening|city|all>"""
import glob, os, subprocess, sys
D = os.environ.get('UNITY_DATA', '/opt/unity/ed/Editor/Data'); H = os.path.dirname(os.path.abspath(__file__)); A = H+'/../../Unity/Assets/Nexus'; O = os.environ.get('SIM_OUT', '/tmp/nexus-sim'); os.makedirs(O+'/bin', exist_ok=True)
rt = sorted(glob.glob(D+'/NetCoreRuntime/shared/Microsoft.NETCore.App/*'))[-1]; refs = [f for f in glob.glob(rt+'/*.dll') if os.path.basename(f).startswith(('System', 'netstandard', 'mscorlib', 'Microsoft')) and 'Native' not in f]
M = sys.argv[1] if len(sys.argv) > 1 else 'build'
if M == 'build':
    files = glob.glob(H+'/*.cs')+glob.glob(A+'/Core/*.cs')+glob.glob(A+'/Runtime/**/*.cs', recursive=True)
    open(O+'/a.rsp', 'w').write('\n'.join(['-nostdlib', '-noconfig', '-langversion:latest', '-target:exe', '-optimize+', '-debug:embedded', '-nowarn:1701,1702,0649,0169,0414,0108,0660,0661', '-main:UnityEngine.Sim', '-d:UNITY_STANDALONE;UNITY_6000_3_OR_NEWER', f'-out:{O}/bin/sim.dll', *('-r:'+r for r in refs), *(f'"{f}"' for f in files)]))
    r = subprocess.run([D+'/NetCoreRuntime/dotnet', D+'/DotNetSdkRoslyn/csc.dll', '@'+O+'/a.rsp'], capture_output=True, text=True); err = sorted({l for l in r.stdout.splitlines() if ' error ' in l}); print(len(err), 'errors')
    for l in err[:int(os.environ.get('N', 60))]: print(l[l.rfind('/', 0, l.find('('))+1:][:260])
    if err: sys.exit(1)
    open(O+'/bin/sim.runtimeconfig.json', 'w').write('{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"},"configProperties":{"System.GC.Server":false,"System.Reflection.Metadata.MetadataUpdater.IsSupported":false}}}' % os.path.basename(rt))
    sys.exit(0)
part = sys.argv[2] if len(sys.argv) > 2 else 'all'
sys.exit(subprocess.run([D+'/NetCoreRuntime/dotnet', O+'/bin/sim.dll', A+'/Resources', O+'/'+part, M, '-nexus-walk', '-nexus-out', O+'/'+part, '-nexus-part', part]+sys.argv[3:]).returncode)
