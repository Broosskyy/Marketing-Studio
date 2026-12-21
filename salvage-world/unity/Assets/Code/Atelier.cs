using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kranich
{
    // One shared mesh per design, a single vertex palette, no material per instance.
    public sealed class Atelier
    {
        readonly Dictionary<string, Mesh> models = new Dictionary<string, Mesh>();
        readonly Material[] paint = new Material[3];
        public readonly Material Light;
        public Atelier()
        {
            var shader = Resources.Load<Shader>("Bay");
            var brush = new Texture2D(128,128,TextureFormat.R8,true,true);
            var pattern = new byte[128*128];
            for (int i=0;i<pattern.Length;i++) {
                float x=(i%128)*Mathf.PI/64, y=(i/128)*Mathf.PI/64;
                float w=Mathf.Sin(21*y+3*Mathf.Cos(x)+Mathf.Sin(y*3))*.11f
                    +.14f*Mathf.Sin(7*y+Mathf.Sin(3*x))+.06f*Mathf.Sin(x*19+y*41);
                pattern[i]=(byte)(139+255*w);
            }
            brush.SetPixelData(pattern,0);
            brush.Apply(true,true);
            for (int i=0;i<3;i++) {
                paint[i]=new Material(shader){enableInstancing=true};
                paint[i].SetFloat("_Kind",i);
                paint[i].SetTexture("_Brush",brush);
            }
            Light=Resources.Load<Material>("Settings/Glow");
        }
        public void Read(TextAsset asset)
        {
            using var reader=new BinaryReader(new MemoryStream(asset.bytes));
            int count=reader.ReadInt32(), indices=reader.ReadInt32();
            var pos=new Vector3[count];
            var colors=new Color32[count];
            var triangles=new int[indices];
            for(int i=0;i<count;i++) {
                pos[i]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
                colors[i]=new Color32(reader.ReadByte(),reader.ReadByte(),reader.ReadByte(),reader.ReadByte());
            }
            for(int i=0;i<indices;i++) triangles[i]=reader.ReadUInt16();
            models.Add(asset.name, Make(asset.name,pos,colors,triangles));
            Resources.UnloadAsset(asset);
        }
        static Mesh Make(string name,Vector3[] points,Color32[] colors,int[] faces)
        {
            var m=new Mesh { name=name, vertices=points, colors32=colors, triangles=faces };
            m.RecalculateNormals();
            m.RecalculateBounds();
            m.UploadMeshData(true);
            return m;
        }
        public Transform Put(string name,Vector3 pos,Transform parent=null,int surface=0)
        {
            var t=new GameObject(name).transform;
            if(parent) t.SetParent(parent,false);
            t.localPosition=pos;
            t.gameObject.AddComponent<MeshFilter>().sharedMesh=models[name];
            var r=t.gameObject.AddComponent<MeshRenderer>();
            r.sharedMaterial=paint[surface];
            if(surface==2 || name=="Meadow") r.shadowCastingMode=ShadowCastingMode.Off;
            return t;
        }
        public void Grid(string name,int size,float spacing,System.Func<float,float,Vector3> at,
            System.Func<float,float,Color32> tint,bool solid)
        {
            int n=size+1,k=0;
            var pos=new Vector3[n*n];
            var col=new Color32[n*n];
            int[] faces=new int[size*size*6];
            for(int i=0;i<pos.Length;i++) {
                float x=(i%n-size*.5f)*spacing,z=(i/n-size*.5f)*spacing;
                pos[i]=at(x,z);
                col[i]=tint(x,z);
                if (i%n==size || i/n==size) continue;
                faces[k++]=i; faces[k++]=i+n; faces[k++]=i+1;
                faces[k++]=i+1; faces[k++]=i+n; faces[k++]=i+n+1;
            }
            var m=new Mesh {name=name,vertices=pos,colors32=col,triangles=faces};
            m.RecalculateNormals();
            models.Add(name,m);
            var root=Put(name,Vector3.zero,null,solid?0:2);
            if(solid) root.gameObject.AddComponent<MeshCollider>().sharedMesh=m;
        }
        public static BoxCollider Block(Transform t,Vector3 centre,Vector3 size)
        {
            var b=t.gameObject.AddComponent<BoxCollider>();
            b.center=centre;
            b.size=size;
            return b;
        }
        public LineRenderer Line(Vector3 a,Vector3 b,Color color,float width,float seconds=0)
        {
            var l=new GameObject("Licht").AddComponent<LineRenderer>();
            l.sharedMaterial=Light;
            l.startColor=l.endColor=color;
            l.startWidth=l.endWidth=width;
            l.SetPosition(0,a); l.SetPosition(1,b);
            if(seconds>0) Object.Destroy(l.gameObject,seconds);
            return l;
        }
        public LineRenderer Ring(Vector3 center,float radius,Color color,float seconds=0)
        {
            var l=Line(center,center,color,.085f,seconds);
            l.positionCount=64; l.loop=true;
            for(int i=0;i<64;i++)
                l.SetPosition(i,center+Quaternion.Euler(0,360*i/64f,0)*Vector3.forward*radius);
            return l;
        }
    }
}
