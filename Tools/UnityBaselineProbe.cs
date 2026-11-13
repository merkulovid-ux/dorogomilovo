// Copy to Assets/Editor in a separate plugin-free URP baseline project only.
// Execute with -batchmode -quit -executeMethod ExportBaselineProbe.Run.
using System;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

public static class ExportBaselineProbe
{
    public static void Run()
    {
        var plugin = AppDomain.CurrentDomain.GetAssemblies()
            .Any(a => a.GetName().Name.IndexOf("TriSync", StringComparison.OrdinalIgnoreCase) >= 0);
        var pipeline = GraphicsSettings.defaultRenderPipeline;
        var shader = Shader.Find("Universal Render Pipeline/Lit");
        if (plugin || !pipeline || !shader || ShaderUtil.ShaderHasError(shader))
            throw new Exception("Baseline not ready: require plugin-free compiled URP and valid Lit shader");
        Debug.Log("BASELINE_COMPILE_READY_NO_PLUGIN");
    }
}
