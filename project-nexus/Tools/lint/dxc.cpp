// Minimal DXC front end: dxc <libdxcompiler.so> <entry> <profile> <file> <include root> [-D...]; prints errors. DXC_OUT=file keeps the result.
#include <dlfcn.h>
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <string>
#include <vector>
#include <fstream>
#include <sstream>
typedef int32_t HR; struct GUID { uint32_t a; uint16_t b, c; uint8_t d[8]; };
struct IUnk { virtual HR QueryInterface(const GUID&, void**) = 0; virtual uint32_t AddRef() = 0; virtual uint32_t Release() = 0; };
struct IBlob : IUnk { virtual void* Ptr() = 0; virtual size_t Size() = 0; };
struct IBlobEnc : IBlob { virtual HR GetEncoding(int*, uint32_t*) = 0; };
struct IOpRes : IUnk { virtual HR Status(HR*) = 0; virtual HR Result(IBlob**) = 0; virtual HR Errors(IBlobEnc**) = 0; };
struct IInc : IUnk { virtual HR LoadSource(const wchar_t*, IBlob**) = 0; };
struct Def { const wchar_t* n; const wchar_t* v; };
struct ILib : IUnk { virtual HR SetMalloc(void*) = 0; virtual HR FromBlob(IBlob*, uint32_t, uint32_t, IBlob**) = 0; virtual HR FromFile(const wchar_t*, uint32_t*, IBlobEnc**) = 0; virtual HR Pinned(const void*, uint32_t, uint32_t, IBlobEnc**) = 0; virtual HR OnHeap(const void*, void*, uint32_t, uint32_t, IBlobEnc**) = 0; virtual HR OnHeapCopy(const void*, uint32_t, uint32_t, IBlobEnc**) = 0; };
struct IComp : IUnk { virtual HR Compile(IBlob*, const wchar_t*, const wchar_t*, const wchar_t*, const wchar_t**, uint32_t, const Def*, uint32_t, IInc*, IOpRes**) = 0; };
static const GUID CLib = {0x6245d6af, 0x66e0, 0x48fd, {0x80, 0xb4, 0x4d, 0x27, 0x17, 0x96, 0x74, 0x8c}}, ILibId = {0xe5204dc7, 0xd18c, 0x4c3c, {0xbd, 0xfb, 0x85, 0x16, 0x73, 0x98, 0x0f, 0xe7}};
static const GUID CComp = {0x73e22d93, 0xe6ce, 0x47f3, {0xb5, 0xbf, 0xf0, 0x66, 0x4f, 0x39, 0xc1, 0xb0}}, ICompId = {0x8c210bf3, 0x011f, 0x4422, {0x8d, 0x70, 0x6f, 0x9a, 0xcb, 0x8d, 0xb6, 0x17}};
static std::wstring W(const std::string& s) { return std::wstring(s.begin(), s.end()); }
struct Inc : IInc
{
    ILib* lib; std::string root, dir; std::vector<std::string*> keep;
    HR QueryInterface(const GUID&, void** p) override { *p = this; return 0; } uint32_t AddRef() override { return 1; } uint32_t Release() override { return 1; }
    HR LoadSource(const wchar_t* f, IBlob** o) override
    {
        std::wstring w(f); std::string p(w.begin(), w.end()); size_t k = p.find("Packages/"); std::vector<std::string> tries; if (k != std::string::npos) tries.push_back(root+"/"+p.substr(k)); tries.push_back(p); tries.push_back(dir+"/"+p);
        for (auto& t : tries) { std::ifstream i(t); if (!i) continue; std::stringstream ss; ss << i.rdbuf(); keep.push_back(new std::string(ss.str())); IBlobEnc* e; if (lib->Pinned(keep.back()->data(), keep.back()->size(), 65001, &e)) return -1; *o = e; return 0; }
        return (HR)0x80070002;
    }
};
int main(int c, char** v)
{
    void* h = dlopen(v[1], RTLD_NOW); if (!h) { puts(dlerror()); return 2; } typedef HR (*Create)(const GUID&, const GUID&, void**); Create f = (Create)dlsym(h, "DxcCreateInstance"); ILib* lib = nullptr; IComp* comp = nullptr;
    if (f(CLib, ILibId, (void**)&lib) || f(CComp, ICompId, (void**)&comp)) { puts("DxcCreateInstance failed"); return 2; }
    std::ifstream i(v[4]); std::stringstream ss; ss << i.rdbuf(); std::string src = ss.str(); IBlobEnc* b; lib->Pinned(src.data(), src.size(), 65001, &b); Inc inc; inc.lib = lib; inc.root = v[5]; inc.dir = "."; std::vector<std::wstring> a; std::vector<const wchar_t*> p; for (int k = 6; k < c; k++) a.push_back(W(v[k])); for (auto& s : a) p.push_back(s.c_str());
    IOpRes* r = nullptr; HR x = comp->Compile(b, W(v[4]).c_str(), W(v[2]).c_str(), W(v[3]).c_str(), p.data(), p.size(), nullptr, 0, &inc, &r); if (x || !r) { printf("Compile call failed %x\n", x); return 2; }
    HR s; r->Status(&s); IBlobEnc* e = nullptr; r->Errors(&e); if (s && e && e->Size()) printf("%.*s\n", (int)e->Size(), (char*)e->Ptr()); const char* out = getenv("DXC_OUT"); IBlob* o = nullptr; if (!s && out && !r->Result(&o) && o) std::ofstream(out, std::ios::binary).write((char*)o->Ptr(), o->Size()); return s ? 1 : 0;
}
