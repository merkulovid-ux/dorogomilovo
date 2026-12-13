using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Profiling;
using Object = UnityEngine.Object;

namespace Dorogomilovo.Editor
{
    // Disposable editor experiment. Never save the modified scene.
    public static class GarageAtlas29
    {
        const string Dir = "Evidence/Sprint29/Atlas/";
        const string Source = "Assets/Game/Scenes/Sprint29Garage.unity";

        public static void Compare()
        {
            Directory.CreateDirectory(Dir);
            EditorSceneManager.OpenScene(Source);
            var pair = Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None)
                .Where(r => r.name.Contains("Courtyard - garages")).OrderBy(r => r.name).ToArray();
            if (pair.Length != 2 || pair.Any(r => r.sharedMaterials.Length != 1 || !r.enabled))
                throw new InvalidDataException("Expected two single-material renderers");
            var camera = new GameObject("Atlas comparison").AddComponent<Camera>();
            camera.fieldOfView = 64;
            camera.nearClipPlane = .1f;
            Vector3 At(float s,float d,float h) => new Vector3(31.85f,h,40.27f) +
                new Vector3(-53.57f,0,-91.37f).normalized*s + new Vector3(91.37f,0,-53.57f).normalized*d;
            using var log = new StreamWriter(Dir+"metrics.txt");
            void Shot(string name,Vector3 eye, Vector3 target)
            {
                camera.transform.position = eye;
                camera.transform.LookAt(target);
                ReconstructionMaterialReview.Capture(camera,Dir+name+".png",960,720);
                log.WriteLine($"{name} editorDrawCalls={UnityStats.drawCalls} editorBatches={UnityStats.batches}");
            }
            void Views(string prefix)
            {
                Shot(prefix+"flank",At(32,38,3),At(30,46,1.4f));
                Shot(prefix+"near",At(34,45,1.64f),At(31,45,1.4f));
                Shot(prefix+"inside",At(37,49,1.64f),At(36,58,1.6f));
            }
            Views("base_");
            var parts = new CombineInstance[2];
            var color = new Texture2D(8,4,TextureFormat.RGBA32,false,true);
            var metal = new Texture2D(8,4,TextureFormat.RGBA32,false,true);
            int triangles = 0;
            for (int i=0;i<2;i++)
            {
                var r = pair[i];
                var m = r.sharedMaterial;
                var mesh = Object.Instantiate(r.GetComponent<MeshFilter>().sharedMesh);
                if (mesh.subMeshCount!=1 || !m.HasProperty("_BaseColor") || m.GetTexture("_BaseMap")!=null ||
                    m.GetTexture("_MetallicGlossMap")!=null || m.shader.name!="Universal Render Pipeline/Lit")
                    throw new InvalidDataException(m.name+" "+m.shader.name);
                log.WriteLine($"{r.name} {m.name} {mesh.vertexCount} vertices, {mesh.triangles.Length/3} triangles");
                triangles += mesh.triangles.Length/3;
                mesh.uv = Enumerable.Repeat(new Vector2(.25f+i*.5f,.5f),mesh.vertexCount).ToArray();
                parts[i] = new CombineInstance {mesh=mesh, transform=r.localToWorldMatrix};
                for(int y=0;y<4;y++) for(int x=i*4;x<i*4+4;x++)
                {
                    color.SetPixel(x,y,m.GetColor("_BaseColor"));
                    metal.SetPixel(x,y,new Color(m.GetFloat("_Metallic"),0,0,m.GetFloat("_Smoothness")));
                }
                r.enabled=false;
            }
            color.Apply(); metal.Apply();
            var mat = new Material(pair[0].sharedMaterial);
            mat.SetColor("_BaseColor",Color.white);
            mat.SetTexture("_BaseMap",color);
            mat.SetTexture("_MetallicGlossMap",metal);
            mat.SetFloat("_Smoothness",1);
            mat.EnableKeyword("_METALLICSPECGLOSSMAP");
            var combined = new Mesh();
            combined.CombineMeshes(parts,true,true);
            if(combined.triangles.Length!=triangles*3 || combined.subMeshCount!=1)
                throw new InvalidDataException("Topology mismatch");
            var go = new GameObject("Atlas experiment");
            go.AddComponent<MeshFilter>().sharedMesh=combined;
            go.AddComponent<MeshRenderer>().sharedMaterial=mat;
            log.WriteLine($"triangles={triangles} textureBytes={color.GetRawTextureData().Length+metal.GetRawTextureData().Length} memory={Profiler.GetRuntimeMemorySizeLong(color)+Profiler.GetRuntimeMemorySizeLong(metal)}");
            Views("atlas_");
            EditorSceneManager.OpenScene(Source);
        }
    }
}
