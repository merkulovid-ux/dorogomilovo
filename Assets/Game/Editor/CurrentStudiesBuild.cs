using System;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace Dorogomilovo.Editor
{
    public static class CurrentStudiesBuild
    {
        const string Folder = "Assets/Game/Art/CurrentStudies/";
        const string ScenePath = "Assets/Game/Scenes/DistrictEntrancePassage.unity";
        const string PlayerPath = "Builds/DistrictEntrancePassage/Berezhki.exe";

        public static void Run()
        {
            var previousPipeline = GraphicsSettings.defaultRenderPipeline;
            var previousQuality = QualitySettings.renderPipeline;
            try
            {
                var scene = EditorSceneManager.OpenScene(ReconstructionBuild.ScenePath);
                var walk = UnityEngine.Object.FindFirstObjectByType<ReconstructionWalk>();
                if (!walk || Mathf.Abs(walk.GetComponent<CharacterController>().height - 1.76f) > .001f)
                    throw new InvalidOperationException("Missing 1.76 m walk controller");

                var previewPipeline = AssetDatabase.LoadAssetAtPath<RenderPipelineAsset>("Assets/Game/Art/Lighting/ReconstructionReviewURP.asset");
                GraphicsSettings.defaultRenderPipeline = previewPipeline;
                QualitySettings.renderPipeline = previewPipeline;
                InstallEntranceBoxes();
                InstallEntranceFive();
                InstallSouthPipe();

                // Place both unregistered models on a separate platform for inspection.
                var yard = Place("YardEntryCombinedStudyV5", new Vector3(650, 0, -13));
                var facade = Place("House4Entry5RearSprint4LocalDetailsV41", new Vector3(650, 0, 14));
                var ground = GameObject.CreatePrimitive(PrimitiveType.Cube);
                ground.name = "Current studies review platform";
                ground.transform.position = new Vector3(650, -.3f, 0);
                ground.transform.localScale = new Vector3(105, .6f, 95);

                walk.studyYardSpawn = new Vector3(650, .1f, -31);
                walk.studyFacadeSpawn = new Vector3(650, .1f, 4);
                walk.studyTarget = facade.center;
                if (yard.Intersects(facade)) throw new InvalidOperationException("Review models overlap");
                Physics.SyncTransforms();
                foreach (var spawn in new[] { walk.studyYardSpawn, walk.studyFacadeSpawn })
                    if (!Physics.Raycast(spawn + Vector3.up, Vector3.down, out var hit, 2) ||
                        hit.collider.gameObject != ground)
                        throw new InvalidOperationException("Review spawn misses platform");

                walk.transform.position = walk.courtyardSpawn;
                EditorSceneManager.SaveScene(scene, ScenePath, true);
                var pipeline = AssetDatabase.LoadAssetAtPath<RenderPipelineAsset>(
                    "Assets/Game/Art/Lighting/ReconstructionReviewURP.asset");
                if (!pipeline) throw new InvalidOperationException("Missing review URP profile");
                GraphicsSettings.defaultRenderPipeline = pipeline;
                QualitySettings.renderPipeline = pipeline;
                var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                    scenes = new[] { ScenePath }, locationPathName = PlayerPath,
                    target = BuildTarget.StandaloneWindows64
                });
                if (report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
                    throw new InvalidOperationException("Current studies build failed");
                Debug.Log("CURRENT_STUDIES_BUILD_PASS " + report.summary.totalSize);
            }
            finally
            {
                GraphicsSettings.defaultRenderPipeline = previousPipeline;
                QualitySettings.renderPipeline = previousQuality;
                AssetDatabase.SaveAssets();
            }
        }

        static void InstallEntranceFive()
        {
            var renderers = UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None);
            MeshRenderer Door(int index) => renderers.Single(r => r.name == $"House4 entrance {index:00} — Door");
            var door = Door(5);
            var axis = Door(6).bounds.center - Door(1).bounds.center;
            axis.y = 0;
            var outward = Vector3.Cross(axis.normalized, Vector3.up);
            var house = renderers.Single(r => r.name == "Бережковская набережная 4");
            if (Vector3.Dot(outward, door.bounds.center - house.bounds.center) < 0)
                outward = -outward;

            var asset = AssetDatabase.LoadAssetAtPath<GameObject>(Folder + "Entrance5/Entry5Context.fbx");
            if (!asset) throw new InvalidOperationException("Missing Entrance 5 FBX");
            var model = (GameObject)PrefabUtility.InstantiatePrefab(asset);
            model.name = "House4 entrance 05 — reconstructed";
            var manifest = ReconstructionPbrTransfer.LoadManifest(Folder + "Entrance5/manifest.json");
            var newRenderers = model.GetComponentsInChildren<MeshRenderer>();
            if (newRenderers.Length != manifest.mesh_count)
                throw new InvalidOperationException("Entrance 5 source mesh count mismatch");
            var materialPath = Folder + "Entrance5/Materials";
            if (!AssetDatabase.IsValidFolder(materialPath))
                AssetDatabase.CreateFolder(Folder + "Entrance5", "Materials");
            var shader = Shader.Find("Universal Render Pipeline/Lit");
            var materials = manifest.materials.ToDictionary(m => m.name, m => {
                var safe = string.Concat(m.name.Select(c => char.IsLetterOrDigit(c) ? c : '_'));
                var path = materialPath + "/" + safe + ".mat";
                var material = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (!material) {
                    material = new Material(shader);
                    AssetDatabase.CreateAsset(material, path);
                }
                ReconstructionPbrTransfer.ApplyConstant(material, m, 2);
                EditorUtility.SetDirty(material);
                return material;
            });

            model.transform.rotation = Quaternion.LookRotation(outward);
            var position = door.bounds.center + outward * .08f;
            var approach = renderers.Single(r => r.name == "House4 entrance 05 — Paving");
            var districtGround = renderers.Where(r => r.name == "District Grass" || r.name == "District Ground"
                || r.name == "District Asphalt" || r.name == "District Paving")
                .Select(r => r.GetComponent<Collider>()).Where(c => c).ToArray();
            var groundRay = new Ray(position + outward * .65f + Vector3.up * 3, Vector3.down);
            var groundHeight = float.NegativeInfinity;
            foreach (var surface in districtGround)
                if (surface.Raycast(groundRay, out var hit, 6)) groundHeight = Mathf.Max(groundHeight, hit.point.y);
            if (float.IsNegativeInfinity(groundHeight))
                throw new InvalidOperationException("No district surface at entrance 5 approach");
            position.y = groundHeight;
            model.transform.position = position;

            foreach (var renderer in newRenderers)
            {
                if (renderer.name.StartsWith("Entry wall ", StringComparison.Ordinal) || renderer.name == "Ground proxy")
                {
                    renderer.gameObject.SetActive(false);
                    continue;
                }
                renderer.sharedMaterials = renderer.sharedMaterials.Select(m => materials[m.name]).ToArray();
                var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
                if (mesh && renderer.bounds.size.y > .15f) renderer.gameObject.AddComponent<MeshCollider>().sharedMesh = mesh;
            }
            foreach (var oldPart in renderers.Where(r => r != approach && r.name.StartsWith("House4 entrance 05 — ", StringComparison.Ordinal)))
                oldPart.gameObject.SetActive(false);

            Physics.SyncTransforms();
            OpenCurb(renderers.Single(r => r.name == "House4 facade — White stone"), approach, position, axis.normalized, outward);
            Debug.Log("ENTRANCE5_APPROACH_PASS surface=" + groundHeight + " paving=" + approach.bounds);
            Debug.Log("ENTRANCE5_INSTALLED " + position + " outward=" + outward);
            var camera = new GameObject("Entrance 5 QA camera").AddComponent<Camera>();
            camera.transform.position = position + outward * 9 + Vector3.up * 2.2f - axis.normalized * 2.5f;
            camera.transform.LookAt(position + Vector3.up * 1.75f);
            camera.fieldOfView = 48;
            ReconstructionMaterialReview.Capture(camera, "Evidence/Entrance5Passage-first.png");
            ReconstructionMaterialReview.Capture(camera, "Evidence/Entrance5Passage.png");
            UnityEngine.Object.DestroyImmediate(camera.gameObject);
        }
        static void InstallEntranceBoxes()
        {
            var renderers = UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None);
            MeshRenderer Door(int i) => renderers.Single(r => r.name == $"House4 entrance {i:00} — Door");
            var along = Door(6).bounds.center - Door(1).bounds.center;
            along.y = 0;
            var outward = Vector3.Cross(along.normalized, Vector3.up);
            var house = renderers.Single(r => r.name == "Бережковская набережная 4");
            if (Vector3.Dot(outward, Door(1).bounds.center - house.bounds.center) < 0) outward = -outward;
            var rotation = Quaternion.LookRotation(outward);
            var right = rotation * Vector3.right;
            var asset = AssetDatabase.LoadAssetAtPath<GameObject>(Folder + "Entrance1/Entry1Boxes.fbx");
            if (!asset) throw new InvalidOperationException("Missing Entrance 1 box export");
            var model = (GameObject)PrefabUtility.InstantiatePrefab(asset);
            var parts = model.GetComponentsInChildren<MeshRenderer>();
            if (parts.Length != 4) throw new InvalidOperationException("Expected four Entrance 1 detail meshes");
            model.name = "House4 entrance 01 — source boxes";
            var origin = Door(1).bounds.center - outward * .09f;
            origin.y = Door(1).bounds.min.y - .12f;
            model.transform.SetPositionAndRotation(origin, rotation);
            var projected = parts.Select(r => Vector3.Dot(r.bounds.center - origin, right)).ToArray();
            if (projected.Min() > -.5f || projected.Max() < .5f)
                throw new InvalidOperationException("Entrance 1 source boxes must flank the door");

            int removedBoxes = 0;
            for (int index = 1; index <= 6; index++)
            {
                if (index == 5) continue; // The reconstructed fifth entrance replaces its old objects.
                var prefix = $"House4 entrance {index:00} — ";
                var oldPanel = renderers.Single(r => r.name == prefix + "Signboard");
                oldPanel.gameObject.SetActive(false);
                foreach (var curtain in renderers.Where(r => r.name == prefix + "Curtain"))
                    curtain.gameObject.SetActive(false);
                var metal = renderers.Single(r => r.name == prefix + "Metal");
                var door = Door(index);
                var anchor = door.bounds.center - outward * .09f;
                anchor.y = door.bounds.min.y;
                var filter = metal.GetComponent<MeshFilter>();
                var mesh = filter.sharedMesh;
                var positions = mesh.vertices.Select(metal.transform.TransformPoint).ToArray();
                bool IsBoxVertex(int j)
                {
                    var delta = positions[j] - anchor;
                    return Mathf.Abs(Mathf.Abs(Vector3.Dot(delta, right)) - .96f) < .08f &&
                           Mathf.Abs(Vector3.Dot(delta, outward) - .10f) < .055f &&
                           Mathf.Abs(delta.y - 1.48f) < .125f;
                }
                var triangles = mesh.triangles;
                var keep = new System.Collections.Generic.List<int>(triangles.Length);
                for (int j = 0; j < triangles.Length; j += 3)
                {
                    if (IsBoxVertex(triangles[j]) && IsBoxVertex(triangles[j + 1]) && IsBoxVertex(triangles[j + 2]))
                        continue;
                    keep.Add(triangles[j]);
                    keep.Add(triangles[j + 1]);
                    keep.Add(triangles[j + 2]);
                }
                if (mesh.subMeshCount != 1 || triangles.Length - keep.Count != 36)
                    throw new InvalidOperationException($"Entrance {index}: expected 12 old box triangles, got {(triangles.Length - keep.Count) / 3}");
                var replacement = UnityEngine.Object.Instantiate(mesh);
                replacement.SetTriangles(keep, 0);
                var path = Folder + $"Entrance1/Entrance{index:00}MetalWithoutBox.asset";
                var saved = AssetDatabase.LoadAssetAtPath<Mesh>(path);
                if (saved) { EditorUtility.CopySerialized(replacement, saved); UnityEngine.Object.DestroyImmediate(replacement); }
                else { saved = replacement; AssetDatabase.CreateAsset(saved, path); }
                filter.sharedMesh = saved;
                if (metal.TryGetComponent<MeshCollider>(out var collider)) collider.sharedMesh = saved;
                removedBoxes++;
            }
            var materialNames = new[] { "Metal", "Signboard", "Curtain" };
            foreach (var part in parts)
            {
                part.sharedMaterials = part.sharedMaterials.Select(m => {
                    var name = m.name.Split('.')[0];
                    if (!materialNames.Contains(name))
                        throw new InvalidOperationException("Unexpected Entrance 1 box material " + m.name);
                    return renderers.Single(r => r.name == "House4 entrance 01 — " + name).sharedMaterial;
                }).ToArray();
            }
            Debug.Log("ENTRANCE_BOXES_PASS added=" + parts.Length + " old_metal_boxes_removed=" + removedBoxes);
            var camera = new GameObject("Entrance 1 QA").AddComponent<Camera>();
            camera.transform.position = origin + outward * 7 + Vector3.up * 2.3f - right * 1.3f;
            camera.transform.LookAt(origin + Vector3.up * 1.7f);
            camera.fieldOfView = 48;
            ReconstructionMaterialReview.Capture(camera, "Evidence/Entrance1Details-first.png");
            ReconstructionMaterialReview.Capture(camera, "Evidence/Entrance1Details.png");
            UnityEngine.Object.DestroyImmediate(camera.gameObject);
        }
        static void InstallSouthPipe()
        {
            var renderers = UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None);
            const string prefix = "Latest source study — SouthGable ";
            var main = renderers.Single(r => r.name.StartsWith(prefix + "gas main", StringComparison.Ordinal));
            var oldValve = renderers.Single(r => r.name.StartsWith(prefix + "rounded valve", StringComparison.Ordinal));
            var house = renderers.Single(r => r.name == "Бережковская набережная 4");
            var door1 = renderers.Single(r => r.name == "House4 entrance 01 — Door");
            var door6 = renderers.Single(r => r.name == "House4 entrance 06 — Door");
            var outward = door6.bounds.center - door1.bounds.center;
            outward.y = 0;
            outward.Normalize();
            if (Vector3.Dot(outward, main.bounds.center - house.bounds.center) < 0) outward = -outward;

            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Game/Art/Studies/GP09Pipe/GP09Pipe.prefab");
            if (!prefab) throw new InvalidOperationException("Missing reviewed GP09 pipe prefab");
            var pipe = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            pipe.name = "House4 south gable — GP09 gas pipe";
            var parts = pipe.GetComponentsInChildren<MeshRenderer>();
            if (parts.Length != 9) throw new InvalidOperationException("Unexpected GP09 pipe part count");
            var valve = parts.First(r => r.name.Contains("valve_", StringComparison.OrdinalIgnoreCase)
                && !r.name.Contains("stub", StringComparison.OrdinalIgnoreCase));
            pipe.transform.rotation = Quaternion.LookRotation(outward);
            pipe.transform.position += oldValve.bounds.center - valve.bounds.center;
            if (Vector3.Distance(valve.bounds.center, oldValve.bounds.center) > .005f)
                throw new InvalidOperationException("GP09 valve registration failed");

            var replaced = new[] { "gas main", "gas service branch", "ground riser", "dark service band",
                "rounded valve", "valve left stub" };
            foreach (var renderer in renderers.Where(r => replaced.Any(n => r.name.StartsWith(prefix + n, StringComparison.Ordinal))))
                renderer.gameObject.SetActive(false);
            Debug.Log("GP09_PIPE_PLACED parts=" + parts.Length + " valve=" + valve.bounds.center);

            var camera = new GameObject("South gable pipe QA").AddComponent<Camera>();
            camera.transform.position = valve.bounds.center + outward * 10 + Vector3.up * 1.1f;
            camera.transform.LookAt(valve.bounds.center + Vector3.up * .4f);
            camera.fieldOfView = 48;
            ReconstructionMaterialReview.Capture(camera, "Evidence/GP09Integrated-first.png");
            ReconstructionMaterialReview.Capture(camera, "Evidence/GP09Integrated.png");
            UnityEngine.Object.DestroyImmediate(camera.gameObject);
        }
        static void OpenCurb(MeshRenderer curb, MeshRenderer paving, Vector3 origin, Vector3 along, Vector3 outward)
        {
            var filter = curb.GetComponent<MeshFilter>();
            var mesh = filter.sharedMesh;
            var vertices = mesh.vertices.Select(curb.transform.TransformPoint).ToArray();
            bool InStrip(int i)
            {
                var p = vertices[i];
                return Mathf.Abs(Vector3.Dot(p - origin, outward) - 2.55f) < .10f &&
                       p.y >= .005f && p.y <= .20f;
            }

            var retained = new System.Collections.Generic.List<int>();
            var removed = new System.Collections.Generic.List<int>();
            var tris = mesh.triangles;
            for (int i = 0; i < tris.Length; i += 3)
            {
                var target = InStrip(tris[i]) && InStrip(tris[i + 1]) && InStrip(tris[i + 2]) ? removed : retained;
                target.Add(tris[i]); target.Add(tris[i + 1]); target.Add(tris[i + 2]);
            }
            if (mesh.subMeshCount != 1 || removed.Count != 36)
                throw new InvalidOperationException($"Expected one curb box, found {removed.Count / 3} triangles");
            var points = removed.Select(i => vertices[i]).ToArray();
            var start = points.Min(p => Vector3.Dot(p, along));
            var end = points.Max(p => Vector3.Dot(p, along));
            var front = points.Max(p => Vector3.Dot(p, outward));
            var back = points.Min(p => Vector3.Dot(p, outward));
            var bottom = points.Min(p => p.y);
            var top = points.Max(p => p.y);
            var path = paving.GetComponent<MeshFilter>().sharedMesh.vertices
                .Select(paving.transform.TransformPoint).Select(p => Vector3.Dot(p, along)).ToArray();
            var left = path.Min();
            var right = path.Max();
            if (end - start < 50f || !(start < left && right < end) || right - left > 2.1f)
                throw new InvalidOperationException("Unexpected curb or approach dimensions");

            var revised = UnityEngine.Object.Instantiate(mesh);
            revised.SetTriangles(retained, 0);
            const string meshPath = Folder + "Entrance5/FacadeWhiteStonePassage.asset";
            var saved = AssetDatabase.LoadAssetAtPath<Mesh>(meshPath);
            if (saved) { EditorUtility.CopySerialized(revised, saved); UnityEngine.Object.DestroyImmediate(revised); }
            else { saved = revised; AssetDatabase.CreateAsset(saved, meshPath); }
            filter.sharedMesh = saved;
            if (curb.TryGetComponent<MeshCollider>(out var collider)) collider.sharedMesh = saved;
            void Segment(float a, float b)
            {
                var piece = GameObject.CreatePrimitive(PrimitiveType.Cube);
                piece.name = "House4 courtyard curb beside entrance 5";
                piece.transform.SetPositionAndRotation(along * ((a + b) / 2) +
                    outward * ((front + back) / 2) + Vector3.up * ((bottom + top) / 2), Quaternion.LookRotation(outward));
                piece.transform.localScale = new Vector3(b - a, top - bottom, front - back);
                piece.GetComponent<MeshRenderer>().sharedMaterial = curb.sharedMaterial;
            }
            Segment(start, left);
            Segment(right, end);
            Debug.Log("ENTRANCE5_CURB_OPEN width=" + (right - left));
        }
        public static void ProbeEntranceCurb()
        {
            EditorSceneManager.OpenScene(ScenePath);
            var entry = GameObject.Find("House4 entrance 05 — reconstructed");
            if (!entry) throw new InvalidOperationException("Missing reconstructed entrance");
            Physics.queriesHitBackfaces = true;
            var lines = new System.Collections.Generic.List<string>();
            foreach (var renderer in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None)
                .Where(r => r.bounds.SqrDistance(entry.transform.position) < 36f))
            {
                var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
                if (!mesh) continue;
                var collider = renderer.GetComponent<MeshCollider>();
                var temporary = !collider;
                if (temporary) collider = renderer.gameObject.AddComponent<MeshCollider>();
                collider.sharedMesh = mesh;
                Physics.SyncTransforms();
                var heights = new System.Collections.Generic.List<string>();
                for (int i = 0; i <= 90; i++)
                {
                    float d = i * .05f;
                    var origin = entry.transform.position + entry.transform.forward * d + Vector3.up;
                    if (collider.Raycast(new Ray(origin, Vector3.down), out var hit, 2))
                        heights.Add($"{d:F2}:{hit.point.y:F3}");
                }
                if (heights.Count > 0) lines.Add(renderer.name + " " + string.Join(" ", heights));
                if (temporary) UnityEngine.Object.DestroyImmediate(collider);
            }
            System.IO.File.WriteAllLines("Evidence/Entrance5CurbMeshProfile.txt", lines);
        }
        static Bounds Place(string name, Vector3 center)
        {
            var asset = AssetDatabase.LoadAssetAtPath<GameObject>(Folder + name + ".fbx");
            if (!asset) throw new InvalidOperationException("Missing imported FBX: " + name);
            var model = (GameObject)PrefabUtility.InstantiatePrefab(asset);
            var renderers = model.GetComponentsInChildren<MeshRenderer>();
            if (renderers.Length == 0) throw new InvalidOperationException("No imported meshes: " + name);
            var bounds = renderers.Select(r => r.bounds).Aggregate((a, b) => { a.Encapsulate(b); return a; });
            var offset = center - new Vector3(bounds.center.x, bounds.min.y, bounds.center.z);
            model.transform.position += offset;
            foreach (var renderer in renderers)
            {
                var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
                if (mesh && mesh.vertexCount > 0) renderer.gameObject.AddComponent<MeshCollider>().sharedMesh = mesh;
            }
            bounds.center += offset;
            Debug.Log("CURRENT_STUDY_IMPORTED " + name + " " + renderers.Length + " " + bounds);
            return bounds;
        }
    }
}
