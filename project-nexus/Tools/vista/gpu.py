"""Hardware ray tracing from plain Python: a small Vulkan layer through ctypes, no packages to install.

The shader compiler is the one that ships with the installed Unity editor (dxcompiler.dll), the driver is the one of the
graphics card. Only what the renderer needs: buffers, bottom and top level acceleration structures, one compute pipeline.
"""
import time, ctypes as C, glob, os
import numpy as np

u32, u64, i32, f32, P, sz = C.c_uint32, C.c_uint64, C.c_int32, C.c_float, C.c_void_p, C.c_size_t

# ---------------------------------------------------------------- shader compiler (COM by hand)

class GUID(C.Structure): _fields_ = [('a', u32), ('b', C.c_uint16), ('c', C.c_uint16), ('d', C.c_ubyte*8)]
def _guid(s):
    p = s.split('-'); t = bytes.fromhex(p[3]+p[4]); return GUID(int(p[0], 16), int(p[1], 16), int(p[2], 16), (C.c_ubyte*8)(*t))
class _Buf(C.Structure): _fields_ = [('ptr', P), ('size', sz), ('enc', u32)]
def _call(o, slot, *types):
    t = C.cast(o, C.POINTER(C.POINTER(P)))[0][slot]; return lambda *a: C.WINFUNCTYPE(C.c_long, P, *types)(t)(o, *a)
def _blob(b):
    p = C.cast(b, C.POINTER(C.POINTER(P)))[0]; at = C.WINFUNCTYPE(P, P)(p[3])(b); n = C.WINFUNCTYPE(sz, P)(p[4])(b); return C.string_at(at, n) if n else b''
def compiler():
    e = os.environ.get('UNITY_DATA')
    f = [e+'/Tools/dxcompiler.dll'] if e else sorted(glob.glob('C:/Program Files/Unity/Hub/Editor/*/Editor/Data/Tools/dxcompiler.dll'))
    if not f: raise SystemExit('dxcompiler.dll not found: set UNITY_DATA to <editor>/Editor/Data')
    return C.WinDLL(f[-1])
def compile(src, entry='main', defines=()):
    d = compiler(); c = P(); d.DxcCreateInstance.argtypes = [P, P, P]
    if d.DxcCreateInstance(C.byref(_guid('73e22d93-e6ce-47f3-b5bf-f0664f39c1b0')), C.byref(_guid('228B4687-5A6A-4730-900C-9702B2203F54')), C.byref(c)): raise RuntimeError('no compiler instance')
    raw = src.encode(); b = _Buf(C.cast(C.c_char_p(raw), P), len(raw), 65001)
    a = ['-T', 'cs_6_5', '-E', entry, '-spirv', '-fspv-target-env=vulkan1.2', '-fvk-use-scalar-layout', '-HV', '2021', '-O3', *sum((['-D', x] for x in defines), [])]
    r = P(); g = _guid('58346CDA-DDE7-4497-9461-6F87AF5E0659')
    if _call(c, 3, P, P, u32, P, P, P)(C.byref(b), (C.c_wchar_p*len(a))(*a), len(a), None, C.byref(g), C.byref(r)): raise RuntimeError('compiler call failed')
    st = C.c_long(); _call(r, 3, P)(C.byref(st)); eb = P(); _call(r, 5, P)(C.byref(eb)); msg = _blob(eb).decode(errors='replace') if eb else ''
    if st.value: raise RuntimeError(msg[:6000])
    ob = P(); _call(r, 4, P)(C.byref(ob)); return _blob(ob)

# ---------------------------------------------------------------- Vulkan

def S(name, stype, *fields):
    f = ([('sType', u32), ('pNext', P)] if stype is not None else [])+[(n, t) for n, t in fields]
    def init(self, **k):
        if stype is not None: self.sType = stype
        for n, v in k.items(): setattr(self, n, v)
    return type(name, (C.Structure,), {'_fields_': f, '__init__': init})
H = u64
AppInfo = S('AppInfo', 0, ('an', C.c_char_p), ('av', u32), ('en', C.c_char_p), ('ev', u32), ('api', u32))
InstInfo = S('InstInfo', 1, ('flags', u32), ('app', P), ('nl', u32), ('layers', P), ('ne', u32), ('exts', P))
CacheInfo = S('CacheInfo', 17, ('flags', u32), ('size', sz), ('data', P))
QPool = S('QPool', 11, ('flags', u32), ('type', u32), ('count', u32), ('stats', u32))
QInfo = S('QInfo', 2, ('flags', u32), ('family', u32), ('count', u32), ('prio', P))
DevInfo = S('DevInfo', 3, ('flags', u32), ('nq', u32), ('q', P), ('nl', u32), ('layers', P), ('ne', u32), ('exts', P), ('feat', P))
AsFeat = S('AsFeat', 1000150013, ('accel', u32), ('replay', u32), ('indirect', u32), ('host', u32), ('bind', u32))
RqFeat = S('RqFeat', 1000348013, ('rayQuery', u32))
AddrFeat = S('AddrFeat', 1000257000, ('addr', u32), ('replay', u32), ('multi', u32))
ScalarFeat = S('ScalarFeat', 1000221000, ('scalar', u32))
Features2 = S('Features2', 1000059000, ('f', u32*55))
BufInfo = S('BufInfo', 12, ('flags', u32), ('size', u64), ('usage', u32), ('share', u32), ('nq', u32), ('q', P))
MemReq = S('MemReq', None, ('size', u64), ('align', u64), ('bits', u32))
AllocInfo = S('AllocInfo', 5, ('size', u64), ('type', u32))
AllocFlags = S('AllocFlags', 1000060000, ('flags', u32), ('mask', u32))
MemType = S('MemType', None, ('flags', u32), ('heap', u32)); MemHeap = S('MemHeap', None, ('size', u64), ('flags', u32))
MemProps = S('MemProps', None, ('nt', u32), ('types', MemType*32), ('nh', u32), ('heaps', MemHeap*16))
AddrInfo = S('AddrInfo', 1000244001, ('buffer', H))
PoolInfo = S('PoolInfo', 39, ('flags', u32), ('family', u32))
CmdInfo = S('CmdInfo', 40, ('pool', H), ('level', u32), ('count', u32))
BeginInfo = S('BeginInfo', 42, ('flags', u32), ('inh', P))
Submit = S('Submit', 4, ('nw', u32), ('w', P), ('wm', P), ('nc', u32), ('c', P), ('ns', u32), ('s', P))
Region = S('Region', None, ('src', u64), ('dst', u64), ('size', u64))
MemBar = S('MemBar', 46, ('src', u32), ('dst', u32))
Tris = S('Tris', 1000150005, ('vfmt', u32), ('vdata', u64), ('stride', u64), ('maxv', u32), ('itype', u32), ('idata', u64), ('tdata', u64))
Insts = S('Insts', 1000150004, ('aop', u32), ('data', u64))
class GeoData(C.Union): _fields_ = [('tris', Tris), ('insts', Insts)]
Geo = S('Geo', 1000150006, ('type', u32), ('data', GeoData), ('flags', u32))
Build = S('Build', 1000150000, ('type', u32), ('flags', u32), ('mode', u32), ('src', H), ('dst', H), ('n', u32), ('geos', P), ('pp', P), ('scratch', u64))
Range = S('Range', None, ('count', u32), ('offset', u32), ('first', u32), ('toff', u32))
Sizes = S('Sizes', 1000150020, ('size', u64), ('update', u64), ('build', u64))
AsInfo = S('AsInfo', 1000150017, ('flags', u32), ('buffer', H), ('offset', u64), ('size', u64), ('type', u32), ('addr', u64))
AsAddr = S('AsAddr', 1000150002, ('as_', H))
Binding = S('Binding', None, ('binding', u32), ('type', u32), ('count', u32), ('stages', u32), ('samplers', P))
LayoutInfo = S('LayoutInfo', 32, ('flags', u32), ('n', u32), ('b', P))
PushRange = S('PushRange', None, ('stages', u32), ('offset', u32), ('size', u32))
PipeLayout = S('PipeLayout', 30, ('flags', u32), ('n', u32), ('sets', P), ('np', u32), ('push', P))
ShaderInfo = S('ShaderInfo', 16, ('flags', u32), ('size', sz), ('code', P))
Stage = S('Stage', 18, ('flags', u32), ('stage', u32), ('module', H), ('name', C.c_char_p), ('spec', P))
PipeInfo = S('PipeInfo', 29, ('flags', u32), ('stage', Stage), ('layout', H), ('base', H), ('idx', i32))
PoolSize = S('PoolSize', None, ('type', u32), ('count', u32))
DPoolInfo = S('DPoolInfo', 33, ('flags', u32), ('max', u32), ('n', u32), ('sizes', P))
DAlloc = S('DAlloc', 34, ('pool', H), ('n', u32), ('layouts', P))
BufDesc = S('BufDesc', None, ('buffer', H), ('offset', u64), ('range', u64))
Write = S('Write', 35, ('set', H), ('binding', u32), ('elem', u32), ('count', u32), ('type', u32), ('image', P), ('buf', P), ('view', P))
WriteAs = S('WriteAs', 1000150007, ('n', u32), ('as_', P))

class Gpu:
    def __init__(self, want='NVIDIA'):
        self.vk = vk = C.WinDLL('vulkan-1.dll'); self.keep = []; self.used = 0
        app = AppInfo(an=b'vista', api=(1 << 22) | (2 << 12)); self.inst = P()
        self.ok(vk.vkCreateInstance(C.byref(InstInfo(app=C.cast(C.pointer(app), P))), None, C.byref(self.inst)))
        n = u32(); vk.vkEnumeratePhysicalDevices(self.inst, C.byref(n), None); g = (P*n.value)(); vk.vkEnumeratePhysicalDevices(self.inst, C.byref(n), g)
        self.gpu, self.name = None, ''
        for x in g:
            b = (C.c_ubyte*2048)(); vk.vkGetPhysicalDeviceProperties(P(x), b); nm = bytes(b[20:276]).split(b'\0')[0].decode()
            if self.gpu is None or want in nm: self.gpu, self.name = P(x), nm
        vk.vkGetPhysicalDeviceMemoryProperties(self.gpu, C.byref(mp := MemProps())); self.mp = mp
        pr = f32(0); q = QInfo(family=0, count=1, prio=C.cast(C.pointer(pr), P))
        ex = [b'VK_KHR_acceleration_structure', b'VK_KHR_ray_query', b'VK_KHR_deferred_host_operations']; ea = (C.c_char_p*3)(*ex)
        a = ScalarFeat(scalar=1); b = AddrFeat(addr=1); b.pNext = C.addressof(a); c = RqFeat(rayQuery=1); c.pNext = C.addressof(b); d = AsFeat(accel=1); d.pNext = C.addressof(c)
        f = Features2(); vk.vkGetPhysicalDeviceFeatures(self.gpu, C.byref(f.f)); f.pNext = C.addressof(d)
        di = DevInfo(nq=1, q=C.cast(C.pointer(q), P), ne=3, exts=C.cast(ea, P)); di.pNext = C.addressof(f); self.dev = P()
        self.ok(vk.vkCreateDevice(self.gpu, C.byref(di), None, C.byref(self.dev)))
        self.q = P(); vk.vkGetDeviceQueue(self.dev, 0, 0, C.byref(self.q)); self.pool = H()
        self.ok(vk.vkCreateCommandPool(self.dev, C.byref(PoolInfo(flags=2)), None, C.byref(self.pool)))
        vk.vkGetDeviceProcAddr.restype = P; vk.vkGetDeviceProcAddr.argtypes = [P, C.c_char_p]
        self.fn = lambda s, r, *t: C.WINFUNCTYPE(r, *t)(vk.vkGetDeviceProcAddr(self.dev, s.encode()))
        self.createAS = self.fn('vkCreateAccelerationStructureKHR', i32, P, P, P, P); self.destroyAS = self.fn('vkDestroyAccelerationStructureKHR', None, P, u64, P)
        self.sizesAS = self.fn('vkGetAccelerationStructureBuildSizesKHR', None, P, u32, P, P, P); self.buildAS = self.fn('vkCmdBuildAccelerationStructuresKHR', None, P, u32, P, P)
        self.addrAS = self.fn('vkGetAccelerationStructureDeviceAddressKHR', u64, P, P)
        vk.vkGetBufferDeviceAddress.restype = u64
        c = P(); self.ok(vk.vkAllocateCommandBuffers(self.dev, C.byref(CmdInfo(pool=self.pool, count=1)), C.byref(c))); self.cmd = c

    def ok(self, r):
        if r: raise RuntimeError(f'Vulkan error {r}')

    def buffer(self, size, host=False, usage=0x20000 | 0x80000 | 0x100000 | 0x20 | 3):
        size = max(int(size), 64); b = H(); vk = self.vk
        self.ok(vk.vkCreateBuffer(self.dev, C.byref(BufInfo(size=size, usage=usage)), None, C.byref(b)))
        r = MemReq(); vk.vkGetBufferMemoryRequirements(self.dev, b, C.byref(r)); want = 6 if host else 1
        t = next(i for i in range(self.mp.nt) if r.bits >> i & 1 and self.mp.types[i].flags & want == want and (host or self.mp.types[i].flags & 1))
        if host:    # cached memory reads back faster
            t = next((i for i in range(self.mp.nt) if r.bits >> i & 1 and self.mp.types[i].flags & 14 == 14), t)
        fl = AllocFlags(flags=2); ai = AllocInfo(size=r.size, type=t); ai.pNext = C.addressof(fl); m = H()
        self.ok(vk.vkAllocateMemory(self.dev, C.byref(ai), None, C.byref(m))); self.ok(vk.vkBindBufferMemory(self.dev, b, m, u64(0)))
        self.used += 0 if host else r.size; return b, m, size, r.size if not host else 0

    def free(self, b): self.vk.vkDestroyBuffer(self.dev, b[0], None); self.vk.vkFreeMemory(self.dev, b[1], None); self.used -= b[3]
    def addr(self, b): return self.vk.vkGetBufferDeviceAddress(self.dev, C.byref(AddrInfo(buffer=b[0])))

    def run(self, rec, what='copy'):
        """Runs one job and waits for it. Keeps the time on the clock and the time the card itself needed (timestamps)."""
        vk, c = self.vk, self.cmd
        if not hasattr(self, 'qp'): self.qp = H(); self.ok(vk.vkCreateQueryPool(self.dev, C.byref(QPool(type=2, count=2)), None, C.byref(self.qp))); self.log = []
        self.ok(vk.vkBeginCommandBuffer(c, C.byref(BeginInfo(flags=1)))); vk.vkCmdResetQueryPool(c, self.qp, 0, 2); vk.vkCmdWriteTimestamp(c, 1, self.qp, 0); rec(c); vk.vkCmdWriteTimestamp(c, 0x2000, self.qp, 1); self.ok(vk.vkEndCommandBuffer(c))
        a = (P*1)(c); t = time.perf_counter(); self.ok(vk.vkQueueSubmit(self.q, 1, C.byref(Submit(nc=1, c=C.cast(a, P))), H(0))); self.ok(vk.vkQueueWaitIdle(self.q)); t = time.perf_counter()-t
        r = (u64*2)(); vk.vkGetQueryPoolResults(self.dev, self.qp, 0, 2, C.c_size_t(16), r, u64(8), 3); own = (r[1]-r[0])*1e-9; self.log.append((what, t, own)); self.longest = max(getattr(self, 'longest', 0), t); self.own = own; return t
    def times(self):
        """Text about the jobs since the last call: number, time on the clock and on the card, the three slowest."""
        l = self.log; self.log = []
        if not l: return 'no jobs'
        t = np.array([x[1] for x in l])*1e3; o = np.array([x[2] for x in l])*1e3; w = np.argsort(-t)[:3]; return f'{len(l)} jobs, clock median {np.median(t):.2f} 99.9 % {np.percentile(t, 99.9):.0f} max {t.max():.0f} ms, card median {np.median(o):.2f} max {o.max():.1f} ms, over 100 ms: {(t > 100).sum()}; slowest '+', '.join(f'{l[i][0]} #{i} {t[i]:.0f}/{o[i]:.1f}' for i in w)

    def upload(self, data):
        a = np.ascontiguousarray(data).view(np.uint8).reshape(-1); out = self.buffer(a.nbytes); step = 16 << 20; st = self.buffer(min(step, max(a.nbytes, 64)), True)
        for o in range(0, a.nbytes, step):
            n = min(step, a.nbytes-o); p = P(); self.ok(self.vk.vkMapMemory(self.dev, st[1], u64(0), u64(n), 0, C.byref(p))); C.memmove(p, a.ctypes.data+o, n); self.vk.vkUnmapMemory(self.dev, st[1])
            self.run(lambda c: self.vk.vkCmdCopyBuffer(c, st[0], out[0], 1, C.byref(Region(src=0, dst=o, size=n))))
        self.free(st); return out

    def download(self, b, n):
        st = self.buffer(n, True); self.run(lambda c: self.vk.vkCmdCopyBuffer(c, b[0], st[0], 1, C.byref(Region(src=0, dst=0, size=n))))
        p = P(); self.ok(self.vk.vkMapMemory(self.dev, st[1], u64(0), u64(n), 0, C.byref(p))); r = np.frombuffer(C.string_at(p, n), np.uint8).copy(); self.vk.vkUnmapMemory(self.dev, st[1]); self.free(st); return r

    def _accel(self, type_, geos, counts, ranges=None):
        n = len(geos); ga = (Geo*n)(*geos); b = Build(type=type_, flags=4, n=n, geos=C.cast(ga, P)); s = Sizes(); ca = (u32*n)(*counts)
        self.sizesAS(self.dev, 1, C.byref(b), ca, C.byref(s)); buf = self.buffer(s.size); a = H()
        self.ok(self.createAS(self.dev, C.byref(AsInfo(buffer=buf[0], size=s.size, type=type_)), None, C.byref(a)))
        sc = self.buffer(s.build+256); b.dst = a.value; b.scratch = (self.addr(sc)+255) & ~255; r = ranges or (Range*n)(*[Range(count=x) for x in counts]); rp = (P*1)(C.addressof(r))
        self.run(lambda c: self.buildAS(c, 1, C.byref(b), rp), f'accel {sum(counts)}'); self.free(sc); return a, buf

    def blas(self, vaddr, iaddr, stride, geoms):
        """geoms: (first vertex, vertex count, first index, triangle count, see-through) into the shared buffers."""
        g = []
        for fv, nv, fi, nt, clear in geoms:
            d = GeoData(); d.tris = Tris(vfmt=106, vdata=vaddr+fv*stride, stride=stride, maxv=nv-1, itype=1, idata=iaddr+fi*4); g.append(Geo(type=0, data=d, flags=0 if clear else 1))
        a, buf = self._accel(1, g, [x[3] for x in geoms]); return self.addrAS(self.dev, C.byref(AsAddr(as_=a.value))), a, buf

    def tlas(self, inst):
        b = self.upload(inst); d = GeoData(); d.insts = Insts(data=self.addr(b)); r = self._accel(0, [Geo(type=2, data=d, flags=1)], [len(inst)]); self.free(b); return r

    def _pipe(self, pi, p, store):
        """Creates the pipeline, with the driver's compiled form kept in the file store."""
        vk = self.vk; d = open(store, 'rb').read() if store and os.path.exists(store) else b''; b = C.create_string_buffer(d, len(d)) if d else None; h = H()
        self.ok(vk.vkCreatePipelineCache(self.dev, C.byref(CacheInfo(flags=0, size=len(d), data=C.cast(b, P) if d else None)), None, C.byref(h))); self.ok(vk.vkCreateComputePipelines(self.dev, h, 1, C.byref(pi), None, C.byref(p)))
        if store: n = C.c_size_t(); vk.vkGetPipelineCacheData(self.dev, h, C.byref(n), None); o = C.create_string_buffer(n.value); self.ok(vk.vkGetPipelineCacheData(self.dev, h, C.byref(n), o)); open(store, 'wb').write(o.raw[:n.value])
        vk.vkDestroyPipelineCache(self.dev, h, None)
    def pipeline(self, code, kinds, push, store=None):
        """kinds: per binding 'a' (acceleration structure) or 'b' (storage buffer)."""
        vk = self.vk; n = len(kinds); T = {'a': 1000150000, 'b': 7}
        bs = (Binding*n)(*[Binding(binding=i, type=T[k], count=1, stages=32) for i, k in enumerate(kinds)]); l = H()
        self.ok(vk.vkCreateDescriptorSetLayout(self.dev, C.byref(LayoutInfo(n=n, b=C.cast(bs, P))), None, C.byref(l)))
        pr = PushRange(stages=32, size=push); la = (H*1)(l); pl = H(); self.ok(vk.vkCreatePipelineLayout(self.dev, C.byref(PipeLayout(n=1, sets=C.cast(la, P), np=1, push=C.cast(C.pointer(pr), P))), None, C.byref(pl)))
        cb = C.create_string_buffer(code, len(code)); m = H(); self.ok(vk.vkCreateShaderModule(self.dev, C.byref(ShaderInfo(size=len(code), code=C.cast(cb, P))), None, C.byref(m)))
        pi = PipeInfo(stage=Stage(stage=32, module=m, name=b'main'), layout=pl, idx=-1); p = H(); self._pipe(pi, p, store)
        ps = (PoolSize*2)(PoolSize(type=T['a'], count=4), PoolSize(type=7, count=64)); dp = H(); self.ok(vk.vkCreateDescriptorPool(self.dev, C.byref(DPoolInfo(max=1, n=2, sizes=C.cast(ps, P))), None, C.byref(dp)))
        ds = H(); self.ok(vk.vkAllocateDescriptorSets(self.dev, C.byref(DAlloc(pool=dp, n=1, layouts=C.cast(la, P))), C.byref(ds))); return dict(pipe=p, layout=pl, set=ds, kinds=kinds, push=push)

    def bind(self, pl, things):
        keep = []
        for i, (k, t) in enumerate(zip(pl['kinds'], things)):
            w = Write(set=pl['set'], binding=i, count=1, type=1000150000 if k == 'a' else 7)
            if k == 'a': h = (H*1)(t[0]); x = WriteAs(n=1, as_=C.cast(h, P)); w.pNext = C.addressof(x)
            else: x = BufDesc(buffer=t[0], offset=0, range=2**64-1); h = 0; w.buf = C.cast(C.pointer(x), P)
            keep += [x, h]; self.vk.vkUpdateDescriptorSets(self.dev, 1, C.byref(w), 0, None)

    def dispatch(self, pl, jobs):
        """Runs some small tiles (push constants, groups x, groups y) that do not touch each other in one go, waits, returns the seconds the card needed."""
        b = [C.create_string_buffer(p, len(p)) for p, _, _ in jobs]; vk = self.vk; s = (H*1)(pl['set'])
        def rec(c):
            vk.vkCmdBindPipeline(c, 1, pl['pipe']); vk.vkCmdBindDescriptorSets(c, 1, pl['layout'], 0, 1, s, 0, None)
            for q, (p, gx, gy) in zip(b, jobs): vk.vkCmdPushConstants(c, pl['layout'], 32, 0, len(p), q); vk.vkCmdDispatch(c, gx, gy, 1)
        self.run(rec, 'tile' if len(jobs) == 1 else f'{len(jobs)} tiles'); return self.own

if __name__ == '__main__':
    g = Gpu(); print(g.name, [(t.flags, t.heap) for t in g.mp.types[:g.mp.nt]])
    print(len(compile('[[vk::binding(0)]] RWStructuredBuffer<float4> o; [numthreads(8,8,1)] void main(uint3 i:SV_DispatchThreadID){o[i.x]=1;}')), 'bytes of SPIR-V')
