using UnityEditor;
using UnityEngine;

namespace Dorogomilovo.Editor
{
    public static class House4Model
    {
        public static void Create(Transform parent)
        {
            const string path = "Assets/Game/Art/House4/House4.fbx";
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (!model) throw new System.Exception("Generate the Blender model first: Tools/create_house4.py");
            var obj = (GameObject)PrefabUtility.InstantiatePrefab(model);
            obj.name = "Бережковская 4 • Blender";
            obj.transform.SetParent(parent);
            obj.transform.position = new Vector3(12,0,-2);
            // FBX conversion mirrors Blender's +X frontage into Unity -X.
            obj.transform.rotation = Quaternion.Euler(0,180,0);
            var bounds = new Bounds(); bool first = true;
            foreach (var renderer in obj.GetComponentsInChildren<MeshRenderer>())
            {
                string name = renderer.gameObject.name;
                string materialPath = "Assets/Game/Generated/Materials/House4_" + name + ".mat";
                var mat = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
                if (!mat) { mat = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(mat, materialPath); }
                Color colour;
                switch (name)
                {
                    case "Brick": colour = Color.white; mat.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Game/Art/House4/House4_OchreBrick.png"); break;
                    case "Concrete": colour = new Color(.34f,.32f,.28f); break;
                    case "FrameWhite": colour = new Color(.73f,.72f,.65f); break;
                    case "FrameBrown": colour = new Color(.19f,.16f,.12f); break;
                    case "GlassBlue": colour = new Color(.12f,.23f,.27f); break;
                    case "GlassGrey": colour = new Color(.23f,.27f,.27f); break;
                    default: colour = new Color(.12f,.15f,.17f); break;
                }
                mat.color = colour; mat.SetFloat("_Smoothness",name.StartsWith("Glass") ? .55f : .1f);
                mat.enableInstancing = true; EditorUtility.SetDirty(mat);
                renderer.sharedMaterial = mat;
                Debug.Log("HOUSE4_PART " + name + " center=" + renderer.bounds.center + " material=" + mat.color);
                if (first) { bounds = renderer.bounds; first = false; } else bounds.Encapsulate(renderer.bounds);
            }
            if (bounds.size.y < 25 || bounds.size.y > 28 || bounds.size.z < 31 || bounds.size.z > 34)
                throw new System.Exception("FBX scale/orientation mismatch: " + bounds.size);
            var collider = obj.AddComponent<BoxCollider>(); collider.center = new Vector3(0,13,0); collider.size = new Vector3(7,26,32);
            Debug.Log("HOUSE4_BLENDER_IMPORTED bounds=" + bounds.size);
        }
    }
}
