"""Compile every pass of the Nexus shaders with DXC against the real URP sources. Needs UNITY_DATA (Editor/Data)."""
import concurrent.futures as cf, os, re, sys, glob, subprocess, tempfile
D = os.environ.get('UNITY_DATA', '/opt/unity/ed/Editor/Data'); H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, '../../Unity/Assets/Nexus/Resources/Shaders')
tmp = tempfile.mkdtemp(); exe = tmp+'/dxc'; subprocess.check_call(['g++', '-O1', '-o', exe, H+'/dxc.cpp', '-ldl']); os.symlink(D+'/Resources/PackageManager/BuiltInPackages', tmp+'/Packages')
BASE = ['-D', 'SHADER_API_D3D11=1', '-D', 'UNITY_COMPILER_DXC=1', '-D', 'SHADER_TARGET=45', '-D', 'UNITY_VERSION=60000331', '-D', 'SHADER_API_DESKTOP=1', '-D', 'UNITY_ENABLE_REFLECTION_BUFFERS=1', '-flegacy-macro-expansion', '-HV', '2018', '-Wno-conversion']
SETS = [[], ['_MAIN_LIGHT_SHADOWS_CASCADE', '_ADDITIONAL_LIGHTS', '_CLUSTER_LIGHT_LOOP', '_SHADOWS_SOFT', '_ADDITIONAL_LIGHT_SHADOWS', '_SCREEN_SPACE_OCCLUSION'], ['INSTANCING_ON', '_MAIN_LIGHT_SHADOWS', '_ADDITIONAL_LIGHTS']]
bad = n = 0
for f in sorted(glob.glob(S+'/*.shader')):
    text = open(f).read()
    for i, block in enumerate(re.findall(r'HLSLPROGRAM(.*?)ENDHLSL', text, re.S)):
        vs, fs = re.search(r'#pragma vertex (\w+)', block)[1], re.search(r'#pragma fragment (\w+)', block)[1]
        body = re.sub(r'#pragma .*', '', block); body = body.replace('#include "Nexus.hlsl"', '#include "%s/Nexus.hlsl"' % os.path.abspath(S)); p = f'{tmp}/{os.path.basename(f)}.{i}.hlsl'; open(p, 'w').write('#line 1\n'+body)
        for ks in SETS if i == 0 else SETS[:1]:
            for e, prof, st in ((vs, 'vs_6_0', 'SHADER_STAGE_VERTEX=1'), (fs, 'ps_6_0', 'SHADER_STAGE_FRAGMENT=1')):
                n += 1; r = subprocess.run([exe, D+'/Tools/libdxcompiler.so', e, prof, p, tmp, *BASE, '-D', st, *sum((['-D', k+'=1'] for k in ks), [])], capture_output=True, text=True)
                if r.returncode: bad += 1; print(os.path.basename(f), 'pass', i, e, ks[:1], '\n  ', '\n   '.join([l for l in (r.stdout+r.stderr).splitlines() if 'error' in l or 'rror:' in l or 'fail' in l][:4]))
print(f'{n} shader stages compiled, {bad} failed'); sys.exit(bad > 0)
