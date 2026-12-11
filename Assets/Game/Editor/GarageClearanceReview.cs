using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Dorogomilovo.Editor
{
    public static class GarageClearanceReview
    {
        const float Radius = 0.28f;

        public static void Run()
        {
            EditorSceneManager.OpenScene(UnifiedDistrictV41Build.ScenePath, OpenSceneMode.Single);
            Physics.SyncTransforms();
            var report = new List<string> { "route,s,d,ground_y,blocked_by" };
            foreach (float s in new[] { 19.5f, 20.25f, 21f })
                for (float d = 37; d <= 61; d += 0.5f)
                    Record("between_rows", s, d, report);
            foreach (float d in new[] { 33.25f, 34f, 34.75f })
                for (float s = 23; s <= 34; s += 0.5f)
                    Record("a07_approach", s, d, report);

            var positive = Physics.RaycastAll(Map(20.25f, 60f, 1.3f), Map(30f, 60f, 1.3f) - Map(20.25f, 60f, 1.3f),
                9.75f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            if (!positive.Any(hit => hit.collider.name == "Garage connected provisional wall envelope"))
                throw new InvalidOperationException("Garage wall positive control did not hit.");

            const string directory = "Evidence/Sprint23/DEF-23-07";
            Directory.CreateDirectory(directory);
            File.WriteAllLines(Path.Combine(directory, "unity-clearance.csv"), report);
            Debug.Log($"DEF2307_CLEARANCE points={report.Count - 1} positive={positive.Length}");
        }

        static void Record(string route, float s, float d, List<string> report)
        {
            Vector3 point = Map(s, d, 0f);
            var groundHits = Physics.RaycastAll(point + Vector3.up * 0.3f, Vector3.down, 0.8f,
                Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            var ground = groundHits.Where(hit => hit.normal.y > 0.6f)
                .OrderBy(hit => hit.distance).FirstOrDefault();
            if (!ground.collider)
            {
                report.Add(FormattableString.Invariant($"{route},{s},{d},,NO_GROUND"));
                return;
            }
            var blockers = Physics.OverlapCapsule(ground.point + Vector3.up * 0.45f,
                ground.point + Vector3.up * 1.45f, Radius, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            string names = string.Join("|", blockers.Where(collider => collider != ground.collider)
                .Select(collider => collider.name).Distinct().OrderBy(name => name));
            report.Add(FormattableString.Invariant($"{route},{s},{d},{ground.point.y:F3},\"{names.Replace("\"", "\"\"")}\""));
        }

        static Vector3 Map(float s, float d, float z)
        {
            var along = new Vector2(53.57f, 91.37f).normalized;
            var outward = new Vector2(-along.y, along.x);
            var point = new Vector2(-31.85f, -40.27f) + along * s + outward * d;
            return new Vector3(-point.x, z, -point.y);
        }
    }
}
