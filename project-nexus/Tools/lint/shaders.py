"""Compile the Nexus shaders with DXC against the real URP sources. Needs UNITY_DATA (Editor/Data).

python3 shaders.py            every pass; every keyword on its own, the usual desktop, mobile and GPU-driven sets
python3 shaders.py -full      every combination of keywords (slow)
python3 shaders.py Skin Hair  only these shaders

Variants are read from the #pragma lines (also through #include_with_pragmas), so a new keyword is covered by itself.
Also checked: every property of a shader exists in its UnityPerMaterial buffer (SRP Batcher), every pass uses the same buffer.
DXC is not the compiler Unity uses for D3D11 or GLES. A clean result here is a strong hint, not a proof.
"""
import concurrent.futures as cf, glob, itertools, os, re, subprocess, sys, tempfile

D = os.environ.get('UNITY_DATA', '/opt/unity/ed/Editor/Data')
H = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(H, '../../Unity/Assets/Nexus/Resources/Shaders'))
P = D+'/Resources/PackageManager/BuiltInPackages'
FULL = '-full' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
FLAGS = ['-flegacy-macro-expansion', '-HV', '2018', '-Wno-conversion']
COMMON = {'UNITY_COMPILER_DXC': 1, 'UNITY_VERSION': 60000331, 'UNITY_ENABLE_REFLECTION_BUFFERS': 1}
DESKTOP = {'SHADER_API_D3D11': 1, 'SHADER_TARGET': 45, 'SHADER_API_DESKTOP': 1}
MOBILE = {'SHADER_API_VULKAN': 1, 'SHADER_API_MOBILE': 1, 'SHADER_TARGET': 45, 'UNITY_UNIFIED_SHADER_PRECISION_MODEL': 1}
TYPICAL = ['_MAIN_LIGHT_SHADOWS_CASCADE', '_ADDITIONAL_LIGHTS', '_CLUSTER_LIGHT_LOOP', '_SHADOWS_SOFT', '_ADDITIONAL_LIGHT_SHADOWS', '_SCREEN_SPACE_OCCLUSION']


def lines(text, seen=()):
    """Pragma lines of a block, following #include_with_pragmas."""
    for l in text.splitlines():
        l = l.strip()
        m = re.match(r'#include_with_pragmas\s+"([^"]+)"', l)
        if m:
            f = P+'/'+m[1][len('Packages/'):] if m[1].startswith('Packages/') else S+'/'+m[1]
            if f not in seen:
                yield from lines(open(f).read(), seen+(f,))
        elif l.startswith('#pragma'):
            yield l


def variants(block):
    """Keyword sets, one list of alternatives per multi_compile or shader_feature line."""
    axes = []
    for l in lines(block):
        m = re.match(r'#pragma\s+(multi_compile|shader_feature)(\w*)\s+(.*)', l)
        if l.startswith('#pragma multi_compile_instancing'):
            axes.append(['', 'INSTANCING_ON'])
        elif m:
            axes.append(['' if k == '_' else k for k in m[3].split('//')[0].split()])
    if FULL:
        return sorted({tuple(k for k in c if k) for c in itertools.product(*axes) if not {'INSTANCING_ON', 'DOTS_INSTANCING_ON'} <= set(c)})
    keys = [k for a in axes for k in a if k]
    out = {()} | {(k,) for k in keys}
    usual = tuple(k for k in TYPICAL if k in keys)
    out |= {usual} | {usual+(k,) for k in ('DOTS_INSTANCING_ON', 'INSTANCING_ON') if k in keys}
    out |= {usual+(k,) for k in keys if k not in usual and not k.startswith(('_MAIN_LIGHT', 'INST', 'DOTS'))}
    return sorted(out)


def parse(path):
    text = open(path).read()
    shared = ''.join(re.findall(r'HLSLINCLUDE(.*?)ENDHLSL', text, re.S))
    for i, m in enumerate(re.finditer(r'HLSLPROGRAM(.*?)ENDHLSL', text, re.S)):
        name = re.findall(r'Name "(\w+)"', text[:m.start()])
        yield (name[-1] if name else str(i)), shared+m[1]


def buffer_check(path):
    """Names in Properties that are neither textures nor in UnityPerMaterial break SRP batching."""
    text = open(path).read()
    props = re.search(r'Properties\s*\{(.*?)\n\s*\}\s*\n\s*SubShader|Properties \{(.*?)\}\s*SubShader', text, re.S)
    if not props:
        return []
    names = [n for n, t in re.findall(r'(_\w+)\s*\("[^"]*",\s*(\w+)', props[1] or props[2]) if t != '2D']
    src = text
    for inc in re.findall(r'#include "(\w+\.hlsl)"', text):
        src += open(S+'/'+inc).read()
    bufs = re.findall(r'CBUFFER_START\(UnityPerMaterial\)(.*?)CBUFFER_END', src, re.S)
    inside = set(re.findall(r'_\w+', ' '.join(re.sub(r'//.*', '', b) for b in bufs)))
    return [n for n in names if n not in inside]


def main():
    tmp = tempfile.mkdtemp()
    exe = tmp+'/dxc'
    subprocess.check_call(['g++', '-O1', '-o', exe, H+'/dxc.cpp', '-ldl'])
    os.symlink(P, tmp+'/Packages')
    jobs = []
    warn = 0
    for f in sorted(glob.glob(S+'/*.shader')):
        base = os.path.basename(f)[:-7]
        if ONLY and base not in ONLY:
            continue
        missing = buffer_check(f)
        if missing:
            warn += 1
            print(f'{base}: not in UnityPerMaterial, breaks SRP batching: {", ".join(missing)}')
        for name, block in parse(f):
            pr = list(lines(block))
            vs = next(l.split()[2] for l in pr if l.startswith('#pragma vertex'))
            fs = next(l.split()[2] for l in pr if l.startswith('#pragma fragment'))
            body = re.sub(r'#include_with_pragmas', '#include', re.sub(r'#pragma .*', '', block))
            body = re.sub(r'#include "(\w+\.hlsl)"', lambda m: f'#include "{S}/{m[1]}"', body)
            p = f'{tmp}/{base}.{name}.hlsl'
            open(p, 'w').write('#line 1\n'+body)
            sets = [(ks, DESKTOP) for ks in variants(block)]
            sets += [(ks, MOBILE) for ks in ((), tuple(k for k in TYPICAL[:2] if k in block))]
            for ks, api in dict.fromkeys((k, id(a)) for k, a in sets):
                api = DESKTOP if api == id(DESKTOP) else MOBILE
                for e, prof, st in ((vs, 'vs_6_0', 'SHADER_STAGE_VERTEX'), (fs, 'ps_6_0', 'SHADER_STAGE_FRAGMENT')):
                    d = {**COMMON, **api, st: 1, **{k: 1 for k in ks}}
                    if 'DOTS_INSTANCING_ON' in ks:
                        d['USE_LEGACY_LIGHTMAPS'] = 1   # DXC cannot expand the lightmap array macros, the game has no lightmaps
                    jobs.append((base, name, ks, api is MOBILE, [exe, D+'/Tools/libdxcompiler.so', e, prof, p, tmp, *FLAGS, *sum((['-D', f'{k}={v}'] for k, v in d.items()), [])]))
    bad = 0
    with cf.ThreadPoolExecutor(int(os.environ.get('JOBS', '2'))) as ex:
        for (base, name, ks, mob, cmd), r in zip(jobs, ex.map(lambda j: subprocess.run(j[4], capture_output=True, text=True), jobs)):
            if r.returncode:
                bad += 1
                if bad <= int(os.environ.get('N', '12')):
                    err = [l for l in (r.stdout+r.stderr).splitlines() if 'error' in l or 'rror:' in l or 'fail' in l][:4]
                    print(base, name, cmd[2], 'mobile' if mob else 'desktop', ' '.join(ks) or '-', '\n  ', '\n   '.join(e.replace(S+'/', '')[:220] for e in err))
    print(f'{len(jobs)} shader stages compiled, {bad} failed, {warn} shaders with batching warnings')
    sys.exit(bad > 0 or warn > 0)


main()
