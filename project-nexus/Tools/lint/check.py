"""Compile all C# against the real Unity 6 assemblies and run the engine-free tests. No licence needed.
UNITY_DATA points at Editor/Data, UNITY_REFS at reference assemblies built from the package sources (see build in Docs/Build.md)."""
import glob, os, subprocess, sys, tempfile, re
D = os.environ.get('UNITY_DATA', '/opt/unity/ed/Editor/Data'); R = os.environ.get('UNITY_REFS', '/opt/unity/pk/ref'); H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, '../../Unity/Assets/Nexus'); T = tempfile.mkdtemp()
net = glob.glob(D+'/NetStandard/ref/2.1.0/*.dll')+glob.glob(D+'/NetStandard/compat/2.1.0/shims/netfx/*.dll')+glob.glob(D+'/NetStandard/compat/2.1.0/shims/netstandard/*.dll'); core = glob.glob(D+'/NetCoreRuntime/shared/Microsoft.NETCore.App/*/System*.dll')+glob.glob(D+'/NetCoreRuntime/shared/Microsoft.NETCore.App/*/netstandard.dll')+glob.glob(D+'/NetCoreRuntime/shared/Microsoft.NETCore.App/*/mscorlib.dll'); core = [c for c in core if 'Native' not in c]
uni = [f for f in glob.glob(D+'/Managed/UnityEngine/*.dll')]; engine = [f for f in uni if not os.path.basename(f).startswith('UnityEditor')]; pk = [f for f in glob.glob(R+'/*.dll') if not os.path.basename(f).startswith('x_')]; nunit = glob.glob(D+'/Resources/PackageManager/BuiltInPackages/com.unity.ext.nunit/net40/unity-custom/nunit.framework.dll')
V = 'UNITY_6000_3_OR_NEWER;UNITY_6000_0_OR_NEWER;UNITY_2023_1_OR_NEWER;UNITY_2022_2_OR_NEWER;UNITY_2021_2_OR_NEWER;ENABLE_INPUT_SYSTEM;NET_STANDARD_2_1;ENABLE_LEGACY_INPUT_MANAGER_X'
def cs(name, files, refs, defs='', exe=False):
    out = f'{T}/{name}.dll'; rsp = f'{T}/{name}.rsp'; open(rsp, 'w').write('\n'.join(['-nostdlib', '-noconfig', '-langversion:9', '-target:'+('exe' if exe else 'library'), '-nowarn:1701,1702,0649,0169,0414', '-out:'+out, '-d:'+V+';'+defs, *(f'-r:"{r}"' for r in refs), *(f'"{f}"' for f in files)]))
    r = subprocess.run([D+'/NetCoreRuntime/dotnet', D+'/DotNetSdkRoslyn/csc.dll', '@'+rsp], capture_output=True, text=True, errors='replace'); lines = sorted({l for l in r.stdout.splitlines() if 'error' in l or ('warning' in l and '-w' in sys.argv)}); print(f'{name} [{defs or "-"}]: {len(files)} files, {sum("error" in l for l in lines)} errors')
    for l in lines[:int(os.environ.get('N', '40'))]: print('  ', re.sub(r'^.*Assets/Nexus/', '', l))
    return out if r.returncode == 0 else None
src = lambda d: sorted(glob.glob(f'{A}/{d}/**/*.cs', recursive=True)); bad = 0
c = cs('Nexus.Core', src('Core'), net)
if not c: sys.exit(1)
if '-t' not in sys.argv and src('Runtime'):
    for d in ['UNITY_EDITOR;UNITY_STANDALONE;UNITY_STANDALONE_WIN', 'UNITY_ANDROID', 'UNITY_WEBGL']: bad += not cs('Nexus', src('Runtime'), net+(uni if 'EDITOR' in d else engine)+pk+[c], d)
    if src('Editor') and not bad: e = cs('Nexus', src('Runtime'), net+uni+pk+[c], 'UNITY_EDITOR;UNITY_STANDALONE'); bad += not cs('Nexus.Editor', src('Editor'), net+uni+pk+[c, e], 'UNITY_EDITOR')
if '-n' not in sys.argv:
    t = cs('Nexus.Tests', src('Tests'), core+nunit+[c]); x = cs('Runner', [H+'/Runner.cs'], core, exe=True); bad += not (t and x)
    if t and x:
        import shutil; shutil.copy(nunit[0], T); v = os.path.basename(glob.glob(D+'/NetCoreRuntime/shared/Microsoft.NETCore.App/*')[0]); open(T+'/Runner.runtimeconfig.json', 'w').write('{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' % v); bad += subprocess.run([D+'/NetCoreRuntime/dotnet', x, t]).returncode
sys.exit(bool(bad))
