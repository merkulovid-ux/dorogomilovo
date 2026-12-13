using UnityEngine;
using UnityEditor;
using System.Collections.Generic;
namespace Dorogomilovo.Editor {
public static class Area30 {
    static readonly Vector3 O=new Vector3(31.85f,0,40.27f);
    static readonly Vector3 S=new Vector3(-53.57f,0,-91.37f).normalized;
    static readonly Vector3 D=new Vector3(91.37f,0,-53.57f).normalized;
    static readonly Vector3 Y=Vector3.up;
    public static void Install(Material dark,Material grey,Material glass,Material enamel){
        int total=0;
        var night=Object.FindFirstObjectByType<SeasonNightGlowController>();
        void Group(string key,float s,float d,float height,int type){
            var v=new List<Vector3>();
            var faces=new[]{new List<int>(),new List<int>(),new List<int>(),new List<int>()};
            void Ring(int slot,Vector3 a,Vector3 b,float ra,float rb,int n=10,float ratio=1){
                var w=(b-a).normalized;
                var u=Vector3.Cross(w,Mathf.Abs(w.y)>.9f?D:Y).normalized;
                var q=Vector3.Cross(w,u);
                int start=v.Count;
                var t=faces[slot];
                for(int i=0;i<n;i++){
                    var angle=2*Mathf.PI*(i+.5f)/n;
                    var dir=u*Mathf.Cos(angle)+q*(ratio*Mathf.Sin(angle));
                    v.Add(a+ra*dir);v.Add(b+rb*dir);
                }
                for(int i=0;i<n;i++){
                    int j=start+2*i,k=start+2*((i+1)%n);
                    t.AddRange(new[]{j,k,j+1,k,k+1,j+1});
                    if(i>0&&i<n-1)t.AddRange(new[]{start,k,j,start+1,j+1,k+1});
                }
            }
            void Box(int slot,Vector3 c,float width,float depth,float h){
                Ring(slot,c-Y*h/2,c+Y*h/2,width*.7071068f,width*.7071068f,4,depth/width);
            }
            Vector3 bulb;
            if(type==0){
                Ring(1,Y*0,Y*2.35f,.105f,.084f);
                Ring(0,Y*2.34f,Y*3.59f,.091f,.074f);
                for(int i=0;i<4;i++){
                    var dir=new[]{S,-S,D,-D}[i];
                    var p=Y*2.84f;
                    for(int j=1;j<=6;j++){
                        float a=j*Mathf.PI/12;
                        var end=Y*(2.84f+.36f*(1-Mathf.Cos(a)))+dir*(.59f*Mathf.Sin(a));
                        Ring(0,p,end,.024f,.024f,6);
                        p=end;
                    }
                    Ring(0,p,p+Y*.1f,.053f,.108f);
                    var center=p+Y*.303f;
                    // Shared latitude loops, single vertices at the poles. No internal caps.
                    int bottom=v.Count;
                    v.Add(center-Y*.225f);
                    for(int j=1;j<10;j++){
                        float phi=j*Mathf.PI/10;
                        for(int k=0;k<16;k++){
                            float theta=k*Mathf.PI/8;
                            v.Add(center+.225f*(Mathf.Sin(phi)*(S*Mathf.Cos(theta)+D*Mathf.Sin(theta))-Y*Mathf.Cos(phi)));
                        }
                    }
                    int top=v.Count;
                    v.Add(center+Y*.225f);
                    for(int k=0;k<16;k++){
                        int u=bottom+1+k,h=bottom+1+(k+1)%16;
                        faces[2].AddRange(new[]{bottom,u,h,top,h+128,u+128});
                        for(int j=0;j<8;j++,u+=16,h+=16)
                            faces[2].AddRange(new[]{u,u+16,h,h,u+16,h+16});
                    }
                }
                bulb=Y*3.45f;
            }else if(type==1){
                Ring(1,Y*0,Y*8.15f,.175f,.105f,12);
                Ring(0,Y*8.1f,Y*8.26f,.117f,.117f);
                var p=Y*8.23f;
                for(int i=1;i<=9;i++){
                    float a=i*Mathf.PI/18;
                    var end=Y*(8.23f+2.42f*Mathf.Sin(a))-D*(2.22f*(1-Mathf.Cos(a)));
                    Ring(1,p,end,.049f,.049f,8);
                    p=end;
                }
                bulb=p-D*.39f;
                Ring(0,bulb-Y*.045f,bulb+Y*.113f,.185f,.117f,12,2.52f);
                Ring(2,bulb-Y*.112f,bulb-Y*.044f,.123f,.177f,12,2.52f);
            }else{
                for(int i=0;i<4;i++){
                    var c=S*((i-1.5f)*.725f);
                    foreach(float x in new[]{-.15f,.15f})
                        Box(0,c+S*x+Y*.24f,.048f,.09f,.48f);
                    Box(3,c+Y*.831f,.50f,.32f,.88f);
                    Box(1,c+Y*1.285f,.536f,.36f,.04f);
                    Box(1,c+Y*.83f-D*.168f,.457f,.02f,.816f);
                    Box(0,c+Y*.84f-D*.185f+S*.166f,.026f,.018f,.074f);
                }
                bulb=Vector3.zero;
            }
            string path="Assets/Game/Art/Entry30/"+key+".asset";
            var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if(!mesh){mesh=new Mesh();AssetDatabase.CreateAsset(mesh,path);}
            mesh.Clear();mesh.SetVertices(v);mesh.subMeshCount=4;
            for(int i=0;i<4;i++)mesh.SetTriangles(faces[i],i);
            mesh.RecalculateNormals();mesh.RecalculateBounds();EditorUtility.SetDirty(mesh);
            total+=mesh.triangles.Length/3;
            var obj=new GameObject("S30 "+key);
            obj.transform.position=O+S*s+D*d+Y*height;
            obj.AddComponent<MeshFilter>().sharedMesh=mesh;
            obj.AddComponent<MeshRenderer>().sharedMaterials=new[]{dark,grey,glass,enamel};
            if(type==2)return;
            var light=new GameObject("EveningLight "+key).AddComponent<Light>();
            light.transform.SetParent(night.eveningLightsRoot.transform);
            light.transform.position=obj.transform.position+bulb-Y*.18f;
            light.type=LightType.Point;
            light.range=type==0?6:14;
            light.intensity=type==0?4:24;
            light.color=new Color(1,.89f,.72f);
            light.shadows=LightShadows.None;
        }
        Group("Podium30",138,37.48f,1.44f,0);
        Group("River30A",21,-36.34f,.065f,1);
        Group("River30B",55,-36.34f,.065f,1);
        Group("River30C",88,-36.34f,.065f,1);
        Group("Cabinets30",53,-30,.065f,2);
        Debug.Log("AREA30 tris="+total);
        if(total+472+228>15000)throw new System.IO.InvalidDataException("YARD-028 budget");
    }
}
}