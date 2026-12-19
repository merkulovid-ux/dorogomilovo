using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Dorogomilovo
{
    [Serializable]
    public struct WalkWaypoint
    {
        public string label;
        public Vector3 position;
        public Vector3 lookTarget;
    }

    [Serializable]
    public sealed class QaSmokePipelineReport
    {
        public bool urpActive;
        public string pipelineName;
        public string globalRenderPipelineTag;
        public int invalidShaderRendererCount;
        public string[] invalidShaderNames;
    }

    [Serializable]
    public sealed class QaSmokeUmbraReport
    {
        public bool cameraUseOcclusionCulling;
        public int occlusionAreaCount;
        public int totalActiveRenderers;
        public int visibleWithOcclusion;
        public int visibleWithoutOcclusion;
        public int culledByUmbraCount;
        public bool passed;
    }

    [Serializable]
    public sealed class QaSmokeWaypointReport
    {
        public string key;
        public string label;
        public float positionY;
        public bool grounded;
        public float moveDeltaM;
        public string screenshotFile;
    }

    [Serializable]
    public sealed class QaSmokeSeasonsReport
    {
        public string initialSeason;
        public bool initialIsEvening;
        public bool summerApplied;
        public int summerNodesActive;
        public bool winterNodesInactiveInSummer;
        public bool snowStoppedInSummer;
        public bool eveningApplied;
        public float nightShaderWeight;
        public bool eveningLightsActive;
        public bool audioControllerPresent;
        public int snowClipCount;
        public float maxSnowPeak;
        public float footstepGainScale;
    }

    [Serializable]
    public sealed class QaSmokeGateReport
    {
        public string name;
        public string displayName;
        public string motionKind;
        public float durationSeconds;
        public bool isOpenAfter;
        public float positionDeltaM;
        public float angleDeltaDeg;
        public bool passed;
    }

    [Serializable]
    public sealed class QaSmokeLogsReport
    {
        public int errorCount;
        public int exceptionCount;
        public int assertCount;
        public string[] samples;
    }

    [Serializable]
    public sealed class QaSmokeAtmosphereReport
    {
        public bool fpsGovernorPresent;
        public float renderScale;
        public float smoothedFps;
        public int qualityTier;
        public bool fogEnabled;
        public float winterWeightWinter;
        public float winterWeightSummer;
        public bool precipDomeActive;
        public bool postProcessVolumePresent;
        public bool mainCameraPostProcessing;
        public bool hasTonemapping;
        public bool hasLiftGammaGain;
        public float vignetteIntensity;
        public float filmGrainIntensity;
        public bool hasBloom;
        public int spatialEmitterCount;
        public int spatialAudioClipCount;
        public float maxSpatialAudioPeak;
        public bool boilerHumEmitterPresent;
        public int steamParticleCount;
        public bool spindriftParticlePresent;
        public bool windShaderActive;
        public bool wallWeatheringActive;
    }

    [Serializable]
    public sealed class QaSmokeReport
    {
        public string schemaVersion;
        public bool passed;
        public string timestampUtc;
        public string unityVersion;
        public string graphicsDeviceType;
        public int screenWidth;
        public int screenHeight;
        public float durationSeconds;
        public QaSmokePipelineReport pipeline;
        public QaSmokeUmbraReport umbra;
        public QaSmokeWaypointReport[] waypoints;
        public QaSmokeSeasonsReport seasons;
        public QaSmokeAtmosphereReport atmosphere;
        public QaSmokeGateReport[] gates;
        public QaSmokeLogsReport runtimeLogs;
        public string[] screenshots;
    }

    [RequireComponent(typeof(CharacterController))]
    public sealed class ReconstructionWalk : MonoBehaviour
    {
        public Vector3 courtyardSpawn, riverSpawn, houseTarget;
        public Vector3 studyYardSpawn, studyFacadeSpawn, studyTarget;
        public string evidenceDirectory;
        public GameObject provisionalStudy;
        public WalkWaypoint[] waypoints;

        CharacterController motor;
        Camera view;
        float yaw, pitch, fall;
        InteractiveGate[] interactiveGates;
        InteractiveGate nearestGate;
        bool showWaypointsPanel;
        string toastMessage;
        float toastTimer;
        GUIStyle barStyle;
        GUIStyle panelStyle;

        bool qaSmokeActive;
        bool lightRouteActive;
        bool logHooked;
        int smokeLogErrors;
        int smokeLogExceptions;
        int smokeLogAsserts;
        readonly List<string> smokeLogSamples = new List<string>();

        static readonly KeyCode[] WaypointKeys =
        {
            KeyCode.F1, KeyCode.F2, KeyCode.F3, KeyCode.F4,
            KeyCode.F5, KeyCode.F6, KeyCode.F7, KeyCode.F8,
        };

        void Start()
        {
            motor = GetComponent<CharacterController>();
            view = GetComponentInChildren<Camera>();
            interactiveGates = FindObjectsByType<InteractiveGate>(FindObjectsSortMode.None);
            if (waypoints != null && waypoints.Length > 0)
                Teleport(waypoints[0].position, waypoints[0].lookTarget, waypoints[0].label);
            else
                Teleport(courtyardSpawn);

            var args = Environment.GetCommandLineArgs();
            if (ParseCliValue(args, "-qa29-dir=") is string directory29)
            {
                qaSmokeActive = lightRouteActive = Application.runInBackground = true;
                StartCoroutine(Capture27(directory29,true,true));
                return;
            }
            if (ParseCliValue(args, "-qa28-dir=") is string directory28)
            {
                qaSmokeActive = lightRouteActive = Application.runInBackground = true;
                StartCoroutine(Capture27(directory28,true));
                return;
            }
            if (ParseCliValue(args, "-qa27-dir=") is string directory27)
            {
                qaSmokeActive = lightRouteActive = Application.runInBackground = true;
                StartCoroutine(Capture27(directory27));
                return;
            }
            if (ParseCliValue(args, "-qa-light-dir=") is string lightDirectory)
            {
                qaSmokeActive = true;
                Application.runInBackground = true;
                lightRouteActive = true;
                StartCoroutine(CaptureLightRoute(lightDirectory));
            }
            else if (ParseCliValue(args, "-qa-fence-dir=") is string fenceDirectory)
            {
                qaSmokeActive = true;
                Application.runInBackground = true;
                StartCoroutine(CaptureFenceReview(fenceDirectory));
            }
            else if (Array.IndexOf(args, "-qa-smoke") >= 0)
            {
                qaSmokeActive = true;
                Application.runInBackground = true;
                Application.logMessageReceived += OnSmokeLogMessage;
                logHooked = true;
                string outDir = ParseCliValue(args, "-qa-smoke-dir=") ?? Path.GetFullPath("Evidence/SmokeQA");
                StartCoroutine(QaSmoke(outDir));
            }
            else if (Array.IndexOf(args, "-reconstruction-smoke") >= 0)
            {
                StartCoroutine(Smoke());
            }
        }

        [Serializable] class Route27 { public Shot27[] views; }
        [Serializable] class Shot27 { public string name; public float[] eye, aim; public float fov; }

        IEnumerator Capture27(string directory,bool sprint28=false,bool sprint29=false)
        {
            yield return new WaitForSecondsRealtime(1);
            var scene=UnityEngine.SceneManagement.SceneManager.GetActiveScene();
            bool entry29=sprint29 && Array.IndexOf(Environment.GetCommandLineArgs(),"-entry29")>=0;
            if(scene.name!=(entry29?"Sprint30Yard":sprint29?"Sprint29District":sprint28?"Sprint28District":"Sprint27District") || !GameObject.Find("S27 REF066FDoors")){
                Debug.LogError("S27 Wrong scene"); Application.Quit(2); yield break;
            }
            var route=JsonUtility.FromJson<Route27>(File.ReadAllText(Path.Combine(directory,"views.json")));
            FindFirstObjectByType<SeasonController>().ApplySeason(SeasonKind.Winter);
            FindFirstObjectByType<SeasonNightGlowController>().ApplyEveningState(false);
            Vector3 Map(float[] a)=>new Vector3(-a[0],a[2],-a[1]);
            var cam=new GameObject("QA27").AddComponent<Camera>();
            cam.enabled=false;
            cam.nearClipPlane=.08f;
            cam.farClipPlane=2000;
            cam.GetUniversalAdditionalCameraData().renderPostProcessing=true;
            var rt=RenderTexture.GetTemporary(900,720,24);
            var tex=new Texture2D(900,720,TextureFormat.RGB24,false);
            cam.targetTexture=rt;
            bool park30=entry29 && Array.IndexOf(Environment.GetCommandLineArgs(),"-isolate30")>=0;
            void AreaViews(string state){
                var d=new Vector3(91.37f,0,-53.57f).normalized;
                var s=new Vector3(-53.57f,0,-91.37f).normalized;
                void View(string key,Vector3 offset,float height,float fov){
                    var target=GameObject.Find("S30 "+key).transform.position;
                    cam.transform.position=target+offset+Vector3.up*(1.63f-target.y);
                    cam.transform.LookAt(target+Vector3.up*height);
                    cam.fieldOfView=fov;
                    CaptureShot(key+state);
                }
                View("Podium30",-s*4-d*8,2.1f,45);
                View("Cabinets30",s*.5f-d*6,.76f,34);
                foreach(string key in new[]{"River30A","River30B","River30C"})
                    View(key,s*13-d*6,5.3f,57);
            }
            void ParkView(){
                var post=GameObject.Find("S30 Park lamp").transform.position;
                var d=new Vector3(91.37f,0,-53.57f).normalized;
                var s=new Vector3(-53.57f,0,-91.37f).normalized;
                cam.transform.position=post-d*10.1f+s*2.3f+Vector3.up*1.58f;
                cam.transform.LookAt(post+s*2.3f+Vector3.up*1.64f);
                cam.fieldOfView=36;
            }
            if(park30){
                var s=new Vector3(-53.57f,0,-91.37f).normalized;
                var d=new Vector3(91.37f,0,-53.57f).normalized;
                void Gallery(string key,float x,float depth,float y,float a,float z,float fov){
                    var origin=new Vector3(31.85f,0,40.27f);
                    cam.transform.position=origin+s*x+d*depth+Vector3.up*y;
                    cam.transform.LookAt(origin+s*a+Vector3.up*z);
                    cam.fieldOfView=fov;
                    CaptureShot("F30_"+key);
                }
                Gallery("niche",40.42f,3.4f,31.3f,42.37f,32.1f,38);
                Gallery("upper",25.07f,2.52f,25.24f,27.18f,26.8f,43);
                Gallery("lower",25.07f,2.52f,22f,27.18f,23.55f,43);
                Gallery("wide",35,28,12,35,23,42);
                void Store(string key,float x,float depth,float aim,float h,float fov){
                    var origin=new Vector3(31.85f,0,40.27f);
                    cam.transform.position=origin+s*x+d*depth+Vector3.up*1.63f;
                    cam.transform.LookAt(origin+s*aim-d*15+Vector3.up*h);
                    cam.fieldOfView=fov;
                    CaptureShot("H30_"+key);
                }
                Store("portal",86,-21,83,1.8f,43);
                Store("pipe",86.25f,-17,85.16f,2.77f,35);
                Store("soffit",93,-17.2f,87,2.71f,43);
                Store("corner",119,-18,116,.55f,34);
            }
            if(park30){ParkView();yield return null;CaptureShot("Park30_day");AreaViews("_day");}
            foreach(var shot in route.views){
                cam.transform.position=Map(shot.eye);
                if(park30 && shot.name=="B_bench"){
                    var lamp=GameObject.Find("S30 Park lamp").transform.position;
                    var dir=new Vector3(91.37f,0,-53.57f).normalized;
                    cam.transform.position=lamp-dir*6.8f+Vector3.up*1.58f;
                    cam.transform.LookAt(lamp-dir*1.4f+Vector3.up*.89f);
                }else cam.transform.LookAt(Map(shot.aim));
                cam.fieldOfView=shot.fov;
                yield return null;
                CaptureShot(shot.name);
            }
            if(entry29){
                foreach(var code in new[]{"V41","E01","E02","E03","E04","E06"}){
                var border=GameObject.Find(code+" :: Q07 lawn border (photo estimate)").GetComponent<Renderer>();
                var along=new Vector3(-53.57f,0,-91.37f).normalized;
                var outward=new Vector3(91.37f,0,-53.57f).normalized;
                var center=border.bounds.center;
                cam.transform.position=center-along*1.7f+outward*1.65f+Vector3.up*.92f;
                cam.transform.LookAt(center-along*.2f+Vector3.up*.23f);
                cam.fieldOfView=49;
                yield return null;
                CaptureShot(code=="V41"?"Q07":"Q07_"+code);
                if(Array.IndexOf(Environment.GetCommandLineArgs(),"-isolate30")>=0){
                    var aim=GameObject.Find(code+" :: Entry5 lamp frosted face.001").GetComponent<Renderer>().bounds.center;
                    aim.y=1.57f;
                    cam.transform.position=aim+outward*2.85f+along*.84f;
                    cam.transform.LookAt(aim+along*.84f);
                    cam.fieldOfView=45;
                    yield return null;
                    CaptureShot("Board_"+code);
                    if(code=="E01"){
                        cam.transform.position=aim+outward*7f-along*2.8f;
                        cam.transform.LookAt(aim-along*2.8f+Vector3.up*1.35f);
                        yield return null;
                        CaptureShot("Street_E01");
                    }
                }
                }
            }
            if(sprint28){
                var night=FindFirstObjectByType<SeasonNightGlowController>();
                var lamp=night.eveningLightsRoot.transform.Find("EveningLight — Booth canopy").GetComponent<Light>();
                if(lamp.isActiveAndEnabled)throw new InvalidDataException("Day booth light");
                night.ApplyEveningState(true);
                yield return null;
                if(!lamp.isActiveAndEnabled)throw new InvalidDataException("Night booth light");
                if(park30){
                    ParkView();
                    yield return null;
                    CaptureShot("Park30_night");
                    var bulb=GameObject.Find("EveningLight Park30").GetComponent<Light>();
                    bulb.enabled=false;
                    CaptureShot("Park30_off");
                    bulb.enabled=true;AreaViews("_night");
                }
                foreach(var shot in route.views){
                    if(shot.name!="A" && shot.name!="A_road" && shot.name!="C" && shot.name!="H_side")continue;
                    cam.transform.position=Map(shot.eye);
                    cam.transform.LookAt(Map(shot.aim));
                    cam.fieldOfView=shot.fov;
                    yield return null;
                    CaptureShot(shot.name+"_night");
                    lamp.enabled=false;
                    CaptureShot(shot.name+"_off");
                    lamp.enabled=true;
                }
                if(entry29)
                {
                    var pool=night.eveningLightsRoot.transform.Find("E6 Threshold").gameObject;
                    var outward=new Vector3(91.37f,0,-53.57f).normalized;
                    bool isolate=Array.IndexOf(Environment.GetCommandLineArgs(),"-isolate30")>=0;
                    var codes=new[]{"E01","V41","E03","E04","E02","E06"};
                    for(int i=0;i<(isolate?6:2);i++)
                    {
                        string id="E"+(6-i);
                        var lens=GameObject.Find(codes[i]+" :: Entry5 lamp frosted face.001").GetComponent<Renderer>();
                        var mask=night.eveningLightsRoot.transform.Find(id+" Threshold")?.gameObject;
                        var nearby=new List<Light>();
                        foreach(var light in FindObjectsByType<Light>(FindObjectsSortMode.None))
                            if(light.type!=LightType.Directional && light.isActiveAndEnabled &&
                                Vector3.Distance(light.transform.position,lens.bounds.center)<2.5f)
                            {
                                Debug.Log($"ENTRY30 {id} {light.name} {light.intensity} {light.range} {lens.sharedMaterial.name}");
                                nearby.Add(light);
                            }
                        if(isolate && nearby.Count==0)throw new InvalidDataException("No local light "+id);
                        foreach(var metres in new[]{6f,1.8f})
                        {
                            var eye=lens.bounds.center+outward*metres;
                            eye.y=1.77f;
                            cam.transform.position=eye;
                            cam.transform.LookAt(new Vector3(lens.bounds.center.x,1.32f,lens.bounds.center.z));
                            cam.fieldOfView=metres>2?54:95;
                            yield return null;
                            var key=id+(metres>2?"_approach":"_near");
                            CaptureShot(key);
                            if(mask){
                                mask.SetActive(false);
                                CaptureShot(key+"_bare");
                                mask.SetActive(true);
                            }
                            if(isolate){
                                foreach(var light in nearby)light.enabled=false;
                                CaptureShot(key+"_unlit");
                                foreach(var light in nearby)light.enabled=true;
                                lens.enabled=false;
                                CaptureShot(key+"_noLens");
                                lens.enabled=true;
                                CaptureShot(key+"_restore");
                            }
                        }
                    }
                    night.ApplyEveningState(false);
                    if(pool.activeInHierarchy)throw new InvalidDataException("Day entry spill");
                }
                night.ApplyEveningState(false);
            }
            void CaptureShot(string key)
            {
                var prev=RenderTexture.active;
                cam.Render();
                cam.Render();
                RenderTexture.active=rt;
                tex.ReadPixels(new Rect(0,0,900,720),0,0);
                tex.Apply();
                RenderTexture.active=prev;
                File.WriteAllBytes(Path.Combine(directory,"p_"+key+".png"),tex.EncodeToPNG());
            }
            cam.targetTexture=null;
            RenderTexture.ReleaseTemporary(rt);
            Destroy(tex);
            Debug.Log((sprint29?"S29":sprint28?"S28":"S27")+$"_PLAYER_OK {scene.name} {route.views.Length} {SystemInfo.graphicsDeviceType}");
            Application.Quit(0);
        }

        IEnumerator Tour30(string directory)
        {
            Vector3 s=new Vector3(-53.57f,0,-91.37f).normalized,d=new Vector3(91.37f,0,-53.57f).normalized;
            Vector3 P(float x,float y)=>new Vector3(31.85f,0,40.27f)+x*s+y*d;
            var routes=new[]{
                ("yard",new[]{P(10,5.4f),P(100,5.4f),P(120,5.4f),P(120,-19),P(97,-19)}),
                ("park",new[]{P(4,10.65f),P(1,10.65f),P(-2,20),P(-4.9f,26),P(-5.3f,29)}),
                ("bench",new[]{P(-2,24),P(-4.9f,27),P(-5.5f,29)}),
                ("garage",new[]{P(25,6),P(25,16),P(32,23),P(40,26)}),
                ("north",new[]{P(120,-14),P(120,8),P(123,25),P(130,32)}),
                ("river",new[]{P(106,-19),P(60,-19),P(5,-19),P(-4,-19),P(-4,5)}),
                ("quay",new[]{P(18,-38),P(99,-38)}),
                ("gate",new[]{P(-7,5.4f),P(10,5.4f),P(20,5.4f)})};
            bool open30=Array.IndexOf(Environment.GetCommandLineArgs(),"-open30")>=0;
            if(open30)routes=new[]{
                ("wicket",new[]{P(4,10.65f),P(1,10.65f),P(-2,20),P(-4.9f,26),P(-5.3f,29)}),
                ("south",new[]{P(5,-19),P(-14,-19),P(-14,5),P(12,5)}),
                ("glass1",new[]{P(-6,-19),P(-6,-12)}),
                ("glass2",new[]{P(4,-19),P(4,-12)}),
                ("glass3",new[]{P(48,-19),P(48,-12)}),
                ("glass4",new[]{P(94,-19),P(94,-12)}),
                ("guard",new[]{P(119,-19),P(119,8),P(106,8)}),
                ("seat",new[]{P(-3,28.67f),P(-8,28.67f)})};
            var prev=view.targetTexture;
            var rt=new RenderTexture(960,600,24);
            view.targetTexture=rt;
            var tex=new Texture2D(960,600,TextureFormat.RGB24,false);
            using(var log=new StreamWriter(Path.Combine(directory,"tour.csv"))){
                log.WriteLine("route,leg,frame,x,z,y,grounded,flags,remaining");
                foreach(var (name,pts) in routes){
                    Teleport(pts[0]+Vector3.up*.45f,pts[1]);
                    float vy=0;bool stop=false;
                    for(int j=1;j<pts.Length&&!stop;j++){
                        int stuck=0;
                        for(int i=0;i<1000;i++){
                            if(name=="wicket" && j==1 && i==9){
                                UpdateGateInteraction();
                                if(nearestGate){
                                    Debug.Log("TOUR30_TOGGLE "+nearestGate.name);
                                    nearestGate.Toggle();
                                    yield return new WaitForSecondsRealtime(3);
                                }else Debug.Log("TOUR30_NO_INTERACTION");
                            }
                            var before=transform.position;
                            var delta=Vector3.ProjectOnPlane(pts[j]-before,Vector3.up);
                            if(delta.magnitude<.15f)break;
                            var dir=delta.normalized;
                            transform.rotation=Quaternion.LookRotation(dir);
                            view.transform.localRotation=Quaternion.Euler(-3,0,0);
                            vy=motor.isGrounded?-2:vy+Physics.gravity.y*.05f;
                            var flags=motor.Move((dir*(i<8?0:4.5f)+Vector3.up*vy)*.05f);
                            yield return null;
                            var pos=transform.position;
                            var remain=Vector3.ProjectOnPlane(pts[j]-pos,Vector3.up).magnitude;
                            log.WriteLine(FormattableString.Invariant($"{name},{j},{i},{pos.x},{pos.z},{pos.y},{motor.isGrounded},{(int)flags},{remain}"));
                            stuck=i>=8 && delta.magnitude-remain<.01f?stuck+1:0;
                            stop=stuck>=10||i==999||pos.y< -2;
                            if(i==8||i%40==39||stop||remain<.15f){
                                void Shot(string suffix){
                                    var old=RenderTexture.active;
                                    view.Render();RenderTexture.active=rt;
                                    tex.ReadPixels(new Rect(0,0,960,600),0,0);tex.Apply();RenderTexture.active=old;
                                    File.WriteAllBytes(Path.Combine(directory,$"{name}_{j}_{i:D3}_{suffix}.jpg"),tex.EncodeToJPG(93));
                                }
                                Shot("ahead");
                                if(stop||remain<.15f||i%80==39){
                                    view.transform.localRotation=Quaternion.Euler(0,-80,0);Shot("left");
                                    view.transform.localRotation=Quaternion.Euler(0,80,0);Shot("right");
                                }
                            }
                            if(stop)break;
                        }
                    }
                    log.Flush();
                }
            }
            view.targetTexture=prev;rt.Release();Destroy(rt);Destroy(tex);
            Debug.Log("TOUR30_COMPLETE");Application.Quit(0);
        }

        IEnumerator Walk29(string directory)
        {
            var poles=new Transform[5];
            for(int i=0;i<5;i++)
                poles[i]=GameObject.Find("CC0 :: StreetLamp Courtyard 0"+(i+1)).transform;
            var levels=new LOD[5][];
            var observed=new int[5];
            for(int j=0;j<5;j++){
                levels[j]=poles[j].GetComponent<LODGroup>().GetLODs();
                for(int l=0;l<levels[j].Length;l++)
                    foreach(var r in levels[j][l].renderers){
                        if(!r)continue;
                        var probe=r.gameObject.AddComponent<LampProbe30>();
                        probe.Bind(view,observed,j,l);
                    }
            }
            var axis=(poles[0].position-poles[4].position).normalized;
            var side=new Vector3(-axis.z,0,axis.x);
            var offset=float.Parse(ParseCliValue(Environment.GetCommandLineArgs(),"-offset29=") ?? "3.5",
                                   System.Globalization.CultureInfo.InvariantCulture);
            var origin=poles[4].position+side*offset-axis*4f;
            float length=Vector3.Distance(poles[0].position,poles[4].position)+8f;
            Teleport(origin+Vector3.up*.25f,origin+axis*20f);
            var previous=view.targetTexture;
            var target=new RenderTexture(Screen.width,Screen.height,24);
            view.targetTexture=target;
            var image=new Texture2D(Screen.width,Screen.height,TextureFormat.RGBA32,false);
            var pipeline=GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            using(var log=new StreamWriter(Path.Combine(directory,"walk.csv")))
            {
                log.WriteLine("leg,frame,progress,lateral,eyeY,grounded,flags,scale,lamp,x,y,depth,peak,distance,lodMask,visibleMask,luma");
                float vertical=0;
                for(int leg=0;leg<2;leg++)
                {
                    var forward=leg==0?axis:-axis;
                    transform.rotation=Quaternion.LookRotation(forward);
                    view.transform.localRotation=Quaternion.Euler(-6f,0,0);
                    var start=transform.position;
                    int stalled=0;
                    for(int i=0;i<1600;i++)
                    {
                        // The starting luminaire is overhead and outside the forward walk frame.
                        if(i==0 && Array.IndexOf(Environment.GetCommandLineArgs(), "-look30")>=0)
                            view.transform.LookAt(poles[leg==0?4:0].TransformPoint(0,7.2375f,1.62f));
                        if(i==10)view.transform.localRotation=Quaternion.Euler(-6f,0,0);
                        const float dt=.05f; // fixed 20 Hz walk samples
                        vertical=motor.isGrounded?-2f:vertical+Physics.gravity.y*dt;
                        var before=transform.position;
                        var flags=motor.Move((forward*(i<10?0f:3.5f)+Vector3.up*vertical)*dt);
                        yield return new WaitForEndOfFrame();
                        var progress=Vector3.Dot(transform.position-start,forward);
                        var lateral=Vector3.Dot(transform.position-origin,side);
                        var old=RenderTexture.active;
                        Array.Clear(observed,0,observed.Length);
                        view.Render();
                        RenderTexture.active=target;
                        image.ReadPixels(new Rect(0,0,Screen.width,Screen.height),0,0);
                        RenderTexture.active=old;
                        var pixels=image.GetRawTextureData<Color32>();
                        for(int j=0;j<5;j++)
                        {
                            var q=view.WorldToScreenPoint(poles[j].TransformPoint(0,7.2375f,1.62f));
                            int x=Mathf.RoundToInt(q.x),y=Mathf.RoundToInt(q.y),peak=-1,luma=-1,visible=0;
                            var distance=Vector3.Distance(view.transform.position,poles[j].TransformPoint(0,7.2375f,1.62f));
                            for(int l=0;l<levels[j].Length;l++)
                                foreach(var r in levels[j][l].renderers)
                                    if(r && r.enabled && r.isVisible)visible|=1<<l;
                            if(q.z>0 && x>=6 && y>=6 && x<Screen.width-6 && y<Screen.height-6)
                                for(int u=-5;u<=5;u++)for(int v=-5;v<=5;v++)
                                {
                                    var c=pixels[(y+v)*Screen.width+x+u];
                                    peak=Mathf.Max(peak,c.r-c.b);
                                    luma=Mathf.Max(luma,(54*c.r+183*c.g+19*c.b+128)>>8);
                                }
                            log.WriteLine(FormattableString.Invariant($"{leg},{i},{progress},{lateral},{view.transform.position.y},{motor.isGrounded},{(int)flags},{pipeline.renderScale},{j+1},{x},{y},{q.z},{peak},{distance},{observed[j]},{visible},{luma}"));
                        }
                        stalled=i>10 && Vector3.Dot(transform.position-before,forward)<.001f?stalled+1:0;
                        if(i%30==0 || progress>=length || stalled>=15)
                            File.WriteAllBytes(Path.Combine(directory,$"walk{leg}_{i:D4}.jpg"),image.EncodeToJPG(90));
                        if(progress>=length || stalled>=15 || i==1599)
                        {
                            Debug.Log($"WALK29 leg={leg} progress={progress} expected={length} lateral={lateral} stalled={stalled}");
                            break;
                        }
                    }
                }
            }
            view.targetTexture=previous;
            target.Release();
            Destroy(target);
            Destroy(image);
            Debug.Log("WALK29_COMPLETE");
            Application.Quit(0);
        }

        IEnumerator CaptureLightRoute(string directory)
        {
            Directory.CreateDirectory(directory);
            yield return new WaitForSecondsRealtime(1f);
            var night = FindFirstObjectByType<SeasonNightGlowController>();
            var lamp = GameObject.Find("CC0 :: StreetLamp Courtyard 01");
            var door = GameObject.Find("House4 entrance 04 \u2014 Door");
            if (!night || !night.courtyardLampEveningGlass || !lamp || !door || !lamp.TryGetComponent<LODGroup>(out var group))
            {
                Debug.LogError($"LIGHT025_MISSING night={night} lamp={lamp} control={door}");
                Application.Quit(2);
                yield break;
            }
            FindFirstObjectByType<SeasonController>()?.ApplySeason(SeasonKind.Winter);
            if(Array.IndexOf(Environment.GetCommandLineArgs(),"-tour30")>=0){
                night.ApplyEveningState(false);
                yield return Tour30(directory);
                yield break;
            }
            if(Array.IndexOf(Environment.GetCommandLineArgs(),"-walk29")>=0)
            {
                night.ApplyEveningState(true);
                yield return Walk29(directory);
                yield break;
            }
            night.ApplyEveningState(false);
            var slots = new List<(Renderer renderer, int index, Material day)>();
            foreach (var level in group.GetLODs())
            foreach (var renderer in level.renderers)
            {
                var mats = renderer.sharedMaterials;
                int index = Array.FindIndex(mats, m => m && m.name.StartsWith("street_lamp_01_glass", StringComparison.Ordinal));
                if (index >= 0) slots.Add((renderer, index, mats[index]));
            }
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-light026") >= 0)
            {
                if (slots.Count == 0) { Application.Quit(2); yield break; }
                var levels = group.GetLODs();
                var first = slots[0];
                var mesh = first.renderer.GetComponent<MeshFilter>().sharedMesh;
                var aim = first.renderer.transform.TransformPoint(mesh.GetSubMesh(first.index).bounds.center);
                Debug.Log($"LIGHT026 aim={aim} levels={levels.Length} FOV={view.fieldOfView} bias={QualitySettings.lodBias}");
                night.ApplyEveningState(true);
                var target = new RenderTexture(1280,720,24);
                var crop = new Texture2D(128,128,TextureFormat.RGB24,false);
                // Keep the legacy ray for regression. The drive follows the longitudinal house axis.
                bool drive28=Array.IndexOf(Environment.GetCommandLineArgs(), "-drive28")>=0;
                var axis = (drive28 ? new Vector3(-53.57f,0,-91.37f) : new Vector3(5,0,15)).normalized;
                Debug.Log($"LIGHT026_AXIS drive={drive28} axis={axis}");
                view.targetTexture = target;
                var old = RenderTexture.active;
                using (var csv = new StreamWriter(Path.Combine(directory,"route.csv")))
                {
                    csv.WriteLine("frame,distance,lod");
                    int hold = Array.IndexOf(Environment.GetCommandLineArgs(), "-hold29") >= 0 ? 8 : 0;
                    for (int frame=-hold; frame<=292+hold; frame++)
                    {
                        if(frame==293 && Array.IndexOf(Environment.GetCommandLineArgs(), "-force29")>=0)
                        {
                            group.ForceLOD(2);
                            Debug.Log("LIGHT029_FORCE_LOD2");
                        }
                        float distance = 1f + Mathf.Abs(Mathf.Clamp(frame,0,292)-146)*0.5f;
                        var pos = aim + axis*distance;
                        pos.y = 1.64f;
                        view.transform.SetPositionAndRotation(pos, Quaternion.LookRotation(aim-pos));
                        yield return new WaitForEndOfFrame();
                        if(frame<=0 || frame>=291)
                        {
                            var pipeline = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
                            if(pipeline && frame>292 && Array.IndexOf(Environment.GetCommandLineArgs(), "-scale29")>=0)
                                pipeline.renderScale = frame<=294 || frame>=299 ? 1f : frame<=296 ? 0.92f : 0.85f;
                            var ray = new Ray(view.transform.position,(aim-view.transform.position).normalized);
                            var hits = Physics.RaycastAll(ray, Vector3.Distance(view.transform.position,aim));
                            var blockers = string.Join(",", Array.ConvertAll(hits,h => h.collider.name));
                            Debug.Log($"TRACE29 {frame} scale={pipeline?.renderScale} hits={blockers} vp={(view.projectionMatrix*view.worldToCameraMatrix).ToString("F6").Replace("\n"," ")}");
                        }
                        if(frame<=0 || frame>=291)
                            Debug.Log($"LIGHT026_END {frame} position={view.transform.position} aim={view.WorldToScreenPoint(aim)} bias={QualitySettings.lodBias} fov={view.fieldOfView}");
                        // Probe each LOD separately without changing which mesh Unity selects.
                        // A visible glass slot is the one whose day substitution changes the crop.
                        for (int pass=0; pass<=levels.Length; pass++)
                        {
                            foreach(var slot in slots)
                            {
                                var mats=slot.renderer.sharedMaterials;
                                bool probe=pass>0 && Array.IndexOf(levels[pass-1].renderers,slot.renderer)>=0;
                                mats[slot.index]=probe ? slot.day : night.courtyardLampEveningGlass;
                                slot.renderer.sharedMaterials=mats;
                            }
                            view.Render();
                            RenderTexture.active=target;
                            crop.ReadPixels(new Rect(576,296,128,128),0,0);
                            File.WriteAllBytes(Path.Combine(directory,$"{frame:D3}-{pass}.png"),crop.EncodeToPNG());
                        }
                        if(frame>=0 && frame<=292) csv.WriteLine(FormattableString.Invariant($"{frame},{distance},probe"));
                        RenderTexture.active=old;
                    }
                }
                view.targetTexture=null;
                target.Release();
                Destroy(target); Destroy(crop);
                Debug.Log("LIGHT026_COMPLETE");
                Application.Quit(0);
                yield break;
            }
            var control = door.GetComponent<Renderer>().bounds.center;
            var pole = new Vector3(33.05f, 2.75f, 24.73f);
            var entry = new Vector3(21.3f, 2.1f, 21.8f);
            var route = new[] {
                ("approach", new Vector3(29f,1.64f,17f), entry),
                ("canopy", new Vector3(23f,1.64f,20.8f), entry),
                ("control", new Vector3(control.x+7f,1.64f,control.z-4f), control),
                ("near", new Vector3(28f,1.64f,27f), pole),
                ("far", new Vector3(38f,1.64f,40f), pole)
            };
            view.fieldOfView = 52f;
            var rt = new RenderTexture(1280,720,24);
            var tex = new Texture2D(1280,720,TextureFormat.RGB24,false);
            bool ok = slots.Count == 3;
            for (int step=0; step<3; step++)
            {
                night.ApplyEveningState(step==1);
                foreach (var (label, eye, target) in route)
                {
                    view.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(target-eye));
                    yield return new WaitForSecondsRealtime(.6f);
                    yield return new WaitForEndOfFrame();
                    var previous = RenderTexture.active;
                    var oldTarget = view.targetTexture;
                    view.targetTexture = rt;
                    if (step == 1 && (label == "approach" || label == "control"))
                    {
                        var pool = GameObject.Find("E5 Threshold")?.GetComponent<MeshRenderer>();
                        if (pool)
                        {
                            pool.enabled = false;
                            view.Render();
                            view.Render();
                            RenderTexture.active = rt;
                            tex.ReadPixels(new Rect(0,0,1280,720),0,0);
                            File.WriteAllBytes(Path.Combine(directory, $"without-pool-{label}.png"), tex.EncodeToPNG());
                            pool.enabled = true;
                        }
                        else ok = false;
                    }
                    view.Render();
                    view.Render();
                    RenderTexture.active = rt;
                    tex.ReadPixels(new Rect(0,0,1280,720),0,0);
                    view.targetTexture = oldTarget;
                    RenderTexture.active = previous;
                    File.WriteAllBytes(Path.Combine(directory, $"{step}-{label}.png"), tex.EncodeToPNG());
                    foreach (var slot in slots)
                    {
                        ok &= slot.renderer.sharedMaterials[slot.index] == (step==1 ? night.courtyardLampEveningGlass : slot.day);
                        if (slot.renderer.isVisible) Debug.Log($"LIGHT025_VISIBLE {step} {label} {slot.renderer.name}");
                    }
                }
            }
            Destroy(tex);
            rt.Release();
            Destroy(rt);
            Debug.Log($"LIGHT025_MATERIAL_CHECK ok={ok} slots={slots.Count}");
            Application.Quit(ok ? 0 : 2);
        }

        IEnumerator CaptureFenceReview(string directory)
        {
            Directory.CreateDirectory(directory);
            yield return null;
            FindFirstObjectByType<SeasonController>()?.ApplySeason(SeasonKind.Winter);
            FindFirstObjectByType<SeasonNightGlowController>()?.ApplyEveningState(false);
            view.fieldOfView = 46.4f;
            var along = new Vector2(53.57f, 91.37f).normalized;
            var outward = new Vector2(-along.y, along.x);
            Vector3 Map(float s, float d, float z)
            {
                var point = new Vector2(-31.85f, -40.27f) + along * s + outward * d;
                return new Vector3(-point.x, z, -point.y);
            }

            var frames = new[]
            {
                ("from_a07", Map(27.5f, 28.5f, 1.64f), Map(2.87f, 30f, 1.05f)),
                ("along_fence", Map(11.8f, 41.5f, 1.64f), Map(2.87f, 24f, 1.05f)),
                ("from_a06", Map(14f, 31.5f, 1.64f), Map(2.87f, 30f, 1.05f)),
            };
            foreach (var (name, eye, target) in frames)
            {
                Teleport(eye - Vector3.up * view.transform.localPosition.y, target);
                yield return new WaitForSecondsRealtime(0.7f);
                view.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(target - eye));
                var previous = RenderTexture.active;
                var previousTarget = view.targetTexture;
                var targetTexture = RenderTexture.GetTemporary(900, 600, 24);
                var frame = new Texture2D(900, 600, TextureFormat.RGB24, false);
                try
                {
                    view.targetTexture = targetTexture;
                    view.Render();
                    RenderTexture.active = targetTexture;
                    frame.ReadPixels(new Rect(0, 0, 900, 600), 0, 0);
                    File.WriteAllBytes(Path.Combine(directory, $"player-{name}.png"), frame.EncodeToPNG());
                }
                finally
                {
                    view.targetTexture = previousTarget;
                    RenderTexture.active = previous;
                    RenderTexture.ReleaseTemporary(targetTexture);
                    Destroy(frame);
                }
            }
            Debug.Log($"DEF23_FENCE_PLAYER frames={frames.Length} occlusion={view.useOcclusionCulling}");
            Application.Quit();
        }

        static string ParseCliValue(string[] args, string prefix)
        {
            if (args == null) return null;
            foreach (var a in args)
            {
                if (!string.IsNullOrEmpty(a) && a.StartsWith(prefix, StringComparison.OrdinalIgnoreCase))
                    return a.Substring(prefix.Length).Trim('"');
            }
            return null;
        }

        void OnSmokeLogMessage(string condition, string stackTrace, LogType type)
        {
            if (type == LogType.Exception) smokeLogExceptions++;
            else if (type == LogType.Error) smokeLogErrors++;
            else if (type == LogType.Assert) smokeLogAsserts++;
            else return;

            if (smokeLogSamples.Count < 20)
                smokeLogSamples.Add($"[{type}] {condition}");
        }

        void UnhookSmokeLogs()
        {
            if (logHooked)
            {
                Application.logMessageReceived -= OnSmokeLogMessage;
                logHooked = false;
            }
        }

        void Teleport(Vector3 position, Vector3? target = null, string toast = null)
        {
            motor.enabled = false;
            transform.position = position;
            motor.enabled = true;
            fall = 0f;
            var eye = position + Vector3.up * (view ? view.transform.localPosition.y : 1.64f);
            var direction = ((target ?? houseTarget) - eye);
            if (direction.sqrMagnitude > 0.001f)
            {
                var flat = new Vector3(direction.x, 0f, direction.z);
                if (flat.sqrMagnitude > 0.0001f)
                    yaw = Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg;
                pitch = Mathf.Clamp(-Mathf.Asin(Mathf.Clamp(direction.normalized.y, -0.95f, 0.95f)) * Mathf.Rad2Deg, -65f, 65f);
            }
            // Apply rotation immediately so deterministic QA / same-frame captures look straight at target
            transform.rotation = Quaternion.Euler(0f, yaw, 0f);
            if (view) view.transform.localRotation = Quaternion.Euler(pitch, 0f, 0f);

            if (!string.IsNullOrEmpty(toast))
            {
                toastMessage = toast;
                toastTimer = 2.6f;
            }
        }

        void Update()
        {
            if (lightRouteActive) return;
            if (qaSmokeActive)
            {
                if (toastTimer > 0f) toastTimer -= Time.deltaTime;
                transform.rotation = Quaternion.Euler(0f, yaw, 0f);
                if (view) view.transform.localRotation = Quaternion.Euler(pitch, 0f, 0f);
                if (motor.isGrounded && fall < 0f) fall = -2f;
                fall += Physics.gravity.y * Time.deltaTime;
                motor.Move(Vector3.up * (fall * Time.deltaTime));
                return;
            }

            if (Input.GetKeyDown(KeyCode.Escape)) { Cursor.lockState = CursorLockMode.None; Cursor.visible = true; }
            if (Input.GetMouseButtonDown(0)) { Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false; }
            if (Input.GetKeyDown(KeyCode.Tab)) showWaypointsPanel = !showWaypointsPanel;

            if (waypoints != null && waypoints.Length > 0)
            {
                int count = Mathf.Min(waypoints.Length, WaypointKeys.Length);
                for (int i = 0; i < count; i++)
                {
                    if (Input.GetKeyDown(WaypointKeys[i]))
                        Teleport(waypoints[i].position, waypoints[i].lookTarget, waypoints[i].label);
                }
            }
            else
            {
                if (Input.GetKeyDown(KeyCode.F1)) Teleport(courtyardSpawn);
                if (Input.GetKeyDown(KeyCode.F2)) Teleport(riverSpawn);
            }

            if (toastTimer > 0f) toastTimer -= Time.deltaTime;

            if (Cursor.lockState == CursorLockMode.Locked)
            {
                yaw += Input.GetAxisRaw("Mouse X") * 2f;
                pitch = Mathf.Clamp(pitch - Input.GetAxisRaw("Mouse Y") * 2f, -80f, 80f);
            }
            transform.rotation = Quaternion.Euler(0f, yaw, 0f);
            if (view) view.transform.localRotation = Quaternion.Euler(pitch, 0f, 0f);

            float x = (Input.GetKey(KeyCode.D) ? 1f : 0f) - (Input.GetKey(KeyCode.A) ? 1f : 0f);
            float z = (Input.GetKey(KeyCode.W) ? 1f : 0f) - (Input.GetKey(KeyCode.S) ? 1f : 0f);
            if (motor.isGrounded && fall < 0f) fall = -2f;
            fall += Physics.gravity.y * Time.deltaTime;
            var move = Vector3.ClampMagnitude(transform.right * x + transform.forward * z, 1f);
            motor.Move((move * (Input.GetKey(KeyCode.LeftShift) ? 6f : 3.5f) + Vector3.up * fall) * Time.deltaTime);
            if (transform.position.y < -8f) Teleport(courtyardSpawn);
            UpdateGateInteraction();
        }

        void UpdateGateInteraction()
        {
            nearestGate = null;
            if (interactiveGates == null || interactiveGates.Length == 0) return;
            float bestDist = float.MaxValue;
            Vector3 playerPos = transform.position + Vector3.up * 1.0f;
            foreach (var gate in interactiveGates)
            {
                if (!gate) continue;
                float d = Vector3.Distance(playerPos, gate.GetInteractionWorldPoint());
                if (d <= gate.interactionRadius && d < bestDist)
                {
                    bestDist = d;
                    nearestGate = gate;
                }
            }
            if (nearestGate != null && Input.GetKeyDown(KeyCode.E))
                nearestGate.Toggle();
        }

        void OnGUI()
        {
            if (barStyle == null)
            {
                barStyle = new GUIStyle(GUI.skin.box)
                {
                    fontSize = 13,
                    alignment = TextAnchor.MiddleLeft,
                    padding = new RectOffset(10, 10, 4, 4),
                };
                barStyle.normal.textColor = new Color(0.95f, 0.96f, 0.98f, 0.95f);
            }
            if (panelStyle == null)
            {
                panelStyle = new GUIStyle(GUI.skin.box)
                {
                    fontSize = 13,
                    alignment = TextAnchor.UpperLeft,
                    padding = new RectOffset(10, 10, 8, 8),
                };
                panelStyle.normal.textColor = new Color(0.95f, 0.97f, 1f, 0.95f);
            }

            string audioTxt = DistrictAudioController.IsMuted ? "Звук: ВЫКЛ [M]" : "Звук: ВКЛ [M]";
            GUI.Box(
                new Rect(14f, 48f, 680f, 26f),
                $"WASD · Shift Бег · E Ворота · F1–F8 Локации · {audioTxt} · Tab Маршрут · Esc Курсор",
                barStyle
            );

            if (showWaypointsPanel && waypoints != null && waypoints.Length > 0)
            {
                var lines = "Маршрутные точки (F1–F8):";
                for (int i = 0; i < waypoints.Length && i < 8; i++)
                    lines += "\n" + waypoints[i].label;
                GUI.Box(new Rect(14f, 80f, 360f, 28f + waypoints.Length * 19f), lines, panelStyle);
            }

            if (toastTimer > 0f && !string.IsNullOrEmpty(toastMessage))
            {
                // QA-006: Clean 22px vertical clearance below top control bar (y=74 -> y=96)
                GUI.Box(new Rect((Screen.width - 420f) * 0.5f, 96f, 420f, 30f), toastMessage, barStyle);
            }

            if (nearestGate != null)
            {
                GUI.Box(new Rect((Screen.width - 420f) * 0.5f, Screen.height - 80f, 420f, 34f), nearestGate.GetPromptText(), barStyle);
            }
        }

        // -------------------------------------------------------------------
        // QA-005: Post-build deterministic DX11 runtime smoke runner (-qa-smoke)
        // -------------------------------------------------------------------
        IEnumerator QaSmoke(string smokeDir)
        {
            float tStart = Time.realtimeSinceStartup;
            Directory.CreateDirectory(smokeDir);

            // Step 0: Stabilize Start() of SeasonController, NightGlow, Audio & Gates
            yield return null;
            yield return null;
            yield return new WaitForSeconds(0.6f);

            var seasonCtrl = FindFirstObjectByType<SeasonController>();
            var nightCtrl = FindFirstObjectByType<SeasonNightGlowController>();
            var audioCtrl = FindFirstObjectByType<DistrictAudioController>();
            var govCtrl = FindFirstObjectByType<DorogomilovoQualityGovernor>();
            float winterWeightInWinter = Shader.GetGlobalFloat("_DorogomilovoWinterWeight");
            bool precipDomeInWinter = seasonCtrl && seasonCtrl.winterSnowfallParticles && seasonCtrl.winterSnowfallParticles.isPlaying;

            // Pipeline & shader validity check
            var badShaders = new List<string>();
            var allRenderers = FindObjectsByType<MeshRenderer>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            foreach (var r in allRenderers)
            {
                if (!r) continue;
                var mats = r.sharedMaterials;
                if (mats == null) continue;
                foreach (var m in mats)
                {
                    if (!m || !m.shader || !m.shader.isSupported || m.shader.name.Contains("InternalErrorShader"))
                    {
                        if (badShaders.Count < 16)
                            badShaders.Add(r.name + ":" + (m ? (m.shader ? m.shader.name : "null_shader") : "null_mat"));
                    }
                }
            }
            var pipeReport = new QaSmokePipelineReport
            {
                urpActive = GraphicsSettings.currentRenderPipeline != null && RenderPipelineManager.currentPipeline != null && Shader.globalRenderPipeline == "UniversalPipeline",
                pipelineName = GraphicsSettings.currentRenderPipeline ? GraphicsSettings.currentRenderPipeline.name : "none",
                globalRenderPipelineTag = Shader.globalRenderPipeline ?? "",
                invalidShaderRendererCount = badShaders.Count,
                invalidShaderNames = badShaders.ToArray(),
            };

            string initialSeason = seasonCtrl ? seasonCtrl.CurrentSeason.ToString() : "MISSING";
            bool initialEvening = nightCtrl && nightCtrl.IsEvening;

            var shotNames = new List<string>();
            var shotPaths = new List<string>();
            var wpReports = new List<QaSmokeWaypointReport>();

            IEnumerator CaptureNamedShot(string fileName)
            {
                string absPath = Path.Combine(smokeDir, fileName);
                yield return new WaitForEndOfFrame();
                ScreenCapture.CaptureScreenshot(absPath);
                yield return null;
                yield return null;
                yield return null;
                shotNames.Add(fileName);
                shotPaths.Add(absPath);
            }

            void GoWaypoint(int idx, Vector3 fallbackPos)
            {
                if (waypoints != null && idx >= 0 && idx < waypoints.Length)
                    Teleport(waypoints[idx].position, waypoints[idx].lookTarget, waypoints[idx].label);
                else
                    Teleport(fallbackPos);
            }

            int CountVisibleRenderers()
            {
                int vis = 0;
                var activeR = FindObjectsByType<MeshRenderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None);
                for (int i = 0; i < activeR.Length; i++)
                    if (activeR[i] && activeR[i].enabled && activeR[i].isVisible) vis++;
                return vis;
            }

            // Step 1: F1 (Winter_Day) + movement + runtime A/B Umbra Occlusion Culling check
            GoWaypoint(0, courtyardSpawn);
            yield return new WaitForSeconds(0.4f);
            Physics.SyncTransforms();
            bool f1Ground = Physics.Raycast(transform.position + Vector3.up * 0.5f, Vector3.down, 3.5f);
            var posBeforeMove = transform.position;
            motor.Move(transform.right * 0.4f);
            float f1MoveDelta = Vector3.Distance(posBeforeMove, transform.position);
            GoWaypoint(0, courtyardSpawn);
            yield return null;
            yield return null;

            bool camUseOcc = view && view.useOcclusionCulling;
            int occAreas = FindObjectsByType<OcclusionArea>(FindObjectsSortMode.None).Length;
            int activeTotal = FindObjectsByType<MeshRenderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None).Length;
            int visWithOcc = CountVisibleRenderers();
            int visWithoutOcc = visWithOcc;
            if (view)
            {
                view.useOcclusionCulling = false;
                yield return null;
                yield return null;
                visWithoutOcc = CountVisibleRenderers();
                view.useOcclusionCulling = camUseOcc;
                yield return null;
                yield return null;
            }
            int culledCount = visWithoutOcc - visWithOcc;
            var umbraReport = new QaSmokeUmbraReport
            {
                cameraUseOcclusionCulling = camUseOcc,
                occlusionAreaCount = occAreas,
                totalActiveRenderers = activeTotal,
                visibleWithOcclusion = visWithOcc,
                visibleWithoutOcclusion = visWithoutOcc,
                culledByUmbraCount = culledCount,
                passed = camUseOcc && occAreas >= 1,
            };

            yield return CaptureNamedShot("01-f1-winter-day.png");
            wpReports.Add(new QaSmokeWaypointReport
            {
                key = "F1",
                label = (waypoints != null && waypoints.Length > 0) ? waypoints[0].label : "F1",
                positionY = transform.position.y,
                grounded = f1Ground,
                moveDeltaM = f1MoveDelta,
                screenshotFile = "01-f1-winter-day.png",
            });

            // Step 2: F6 (North Gate, 2A & Rotunda, Winter_Day)
            GoWaypoint(5, courtyardSpawn);
            yield return new WaitForSeconds(0.4f);
            Physics.SyncTransforms();
            bool f6Ground = Physics.Raycast(transform.position + Vector3.up * 0.5f, Vector3.down, 3.5f);
            yield return CaptureNamedShot("02-f6-2a-rotunda.png");
            wpReports.Add(new QaSmokeWaypointReport
            {
                key = "F6",
                label = (waypoints != null && waypoints.Length > 5) ? waypoints[5].label : "F6",
                positionY = transform.position.y,
                grounded = f6Ground,
                moveDeltaM = 0f,
                screenshotFile = "02-f6-2a-rotunda.png",
            });

            // Step 3: F8 (Embankment, Europe Sq & Bridge, Winter_Day)
            GoWaypoint(7, riverSpawn);
            yield return new WaitForSeconds(0.4f);
            Physics.SyncTransforms();
            bool f8Ground = Physics.Raycast(transform.position + Vector3.up * 0.5f, Vector3.down, 3.5f);
            yield return CaptureNamedShot("03-f8-embankment.png");
            wpReports.Add(new QaSmokeWaypointReport
            {
                key = "F8",
                label = (waypoints != null && waypoints.Length > 7) ? waypoints[7].label : "F8",
                positionY = transform.position.y,
                grounded = f8Ground,
                moveDeltaM = 0f,
                screenshotFile = "03-f8-embankment.png",
            });

            // Step 4: F9 (Summer_Day on F1)
            GoWaypoint(0, courtyardSpawn);
            if (seasonCtrl) seasonCtrl.ApplySeason(SeasonKind.Summer);
            yield return new WaitForSeconds(0.65f);
            bool summerApplied = seasonCtrl && seasonCtrl.CurrentSeason == SeasonKind.Summer;
            float winterWeightInSummer = Shader.GetGlobalFloat("_DorogomilovoWinterWeight");
            int summerActive = seasonCtrl ? seasonCtrl.SummerNodesActiveCount : 0;
            bool winterInactive = seasonCtrl && seasonCtrl.WinterNodesActiveCount == 0;
            bool snowStopped = !seasonCtrl || !seasonCtrl.winterSnowfallParticles || !seasonCtrl.winterSnowfallParticles.isPlaying;
            yield return CaptureNamedShot("04-f1-summer-day.png");

            // Step 5: F10 (Winter_Evening on F1)
            if (seasonCtrl) seasonCtrl.ApplySeason(SeasonKind.Winter);
            if (nightCtrl) nightCtrl.ApplyEveningState(true);
            yield return new WaitForSeconds(0.65f);
            bool eveningApplied = nightCtrl && nightCtrl.IsEvening;
            float nightWeight = Shader.GetGlobalFloat(SeasonNightGlowController.NightWeightShaderId);
            bool eveningLightsActive = nightCtrl && nightCtrl.eveningLightsRoot && nightCtrl.eveningLightsRoot.activeInHierarchy;
            yield return CaptureNamedShot("05-f1-winter-evening.png");

            var seasonsReport = new QaSmokeSeasonsReport
            {
                initialSeason = initialSeason,
                initialIsEvening = initialEvening,
                summerApplied = summerApplied,
                summerNodesActive = summerActive,
                winterNodesInactiveInSummer = winterInactive,
                snowStoppedInSummer = snowStopped,
                eveningApplied = eveningApplied,
                nightShaderWeight = nightWeight,
                eveningLightsActive = eveningLightsActive,
                audioControllerPresent = audioCtrl != null,
                snowClipCount = audioCtrl ? audioCtrl.SnowClipCount : 0,
                maxSnowPeak = audioCtrl ? audioCtrl.MaxSnowPeak : 0f,
                footstepGainScale = audioCtrl ? audioCtrl.FootstepGainScale : 0f,
            };

            // Sprint 21 (QA-006 / VIS-005 / VIS-007 / VIS-008): Atmosphere & Micro-Motion telemetry
            var ppVol = FindFirstObjectByType<Volume>();
            var ppProf = ppVol ? (ppVol.profile ? ppVol.profile : ppVol.sharedProfile) : null;
            bool hasTone = ppProf && ppProf.TryGet<Tonemapping>(out _);
            bool hasLgg = ppProf && ppProf.TryGet<LiftGammaGain>(out _);
            bool hasBloom = ppProf && ppProf.TryGet<Bloom>(out _);
            float vigInt = (ppProf && ppProf.TryGet<Vignette>(out var vigComp)) ? vigComp.intensity.value : 0f;
            float grainInt = (ppProf && ppProf.TryGet<FilmGrain>(out var grainComp)) ? grainComp.intensity.value : 0f;
            var mainCamData = view ? view.GetUniversalAdditionalCameraData() : null;
            bool windActive = false;
            bool wallWeatherActive = false;
            foreach (var r in allRenderers)
            {
                if (!r || r.sharedMaterials == null) continue;
                foreach (var m in r.sharedMaterials)
                {
                    if (!m || !m.shader || !m.shader.isSupported) continue;
                    if (m.shader.name == "Dorogomilovo/WindFoliage") windActive = true;
                    if (m.shader.name == "Dorogomilovo/WallWeatheringLit") wallWeatherActive = true;
                }
                if (windActive && wallWeatherActive) break;
            }
            var urpCurrent = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            var atmosphereReport = new QaSmokeAtmosphereReport
            {
                fpsGovernorPresent = govCtrl != null,
                renderScale = urpCurrent ? urpCurrent.renderScale : 1f,
                smoothedFps = govCtrl ? Mathf.Round(govCtrl.SmoothedFps * 10f) / 10f : 0f,
                qualityTier = govCtrl ? govCtrl.CurrentTier : -1,
                fogEnabled = RenderSettings.fog,
                winterWeightWinter = winterWeightInWinter,
                winterWeightSummer = winterWeightInSummer,
                precipDomeActive = precipDomeInWinter,
                postProcessVolumePresent = ppVol != null && ppProf != null,
                mainCameraPostProcessing = mainCamData != null && mainCamData.renderPostProcessing,
                hasTonemapping = hasTone,
                hasLiftGammaGain = hasLgg,
                vignetteIntensity = vigInt,
                filmGrainIntensity = grainInt,
                hasBloom = hasBloom,
                spatialEmitterCount = audioCtrl ? audioCtrl.SpatialEmitterCount : 0,
                spatialAudioClipCount = audioCtrl ? audioCtrl.SpatialAudioClipCount : 0,
                maxSpatialAudioPeak = audioCtrl ? audioCtrl.MaxSpatialAudioPeak : 0f,
                boilerHumEmitterPresent = audioCtrl && audioCtrl.BoilerHumSourcePresent,
                steamParticleCount = (seasonCtrl && seasonCtrl.boilerSteamParticles) ? 1 : 0,
                spindriftParticlePresent = seasonCtrl && seasonCtrl.winterSpindriftParticles != null,
                windShaderActive = windActive,
                wallWeatheringActive = wallWeatherActive,
            };

            // Step 6: F2 (South Gate, Day) + InteractiveGate.Toggle() on all gates
            if (nightCtrl) nightCtrl.ApplyEveningState(false);
            GoWaypoint(1, courtyardSpawn);
            yield return new WaitForSeconds(0.35f);

            var gatesSorted = new List<InteractiveGate>();
            if (interactiveGates != null)
            {
                foreach (var g in interactiveGates) if (g) gatesSorted.Add(g);
            }
            gatesSorted.Sort((a, b) => string.Compare(a.name, b.name, StringComparison.Ordinal));

            var posBefore = new Vector3[gatesSorted.Count];
            var rotBefore = new Quaternion[gatesSorted.Count];
            float maxDur = 0.5f;
            for (int i = 0; i < gatesSorted.Count; i++)
            {
                posBefore[i] = gatesSorted[i].transform.position;
                rotBefore[i] = gatesSorted[i].transform.rotation;
                maxDur = Mathf.Max(maxDur, gatesSorted[i].durationSeconds);
                gatesSorted[i].Toggle();
            }
            yield return new WaitForSeconds(maxDur + 0.55f);

            var gateReports = new List<QaSmokeGateReport>();
            bool allGatesPassed = gatesSorted.Count >= 1;
            for (int i = 0; i < gatesSorted.Count; i++)
            {
                var g = gatesSorted[i];
                float pd = Vector3.Distance(posBefore[i], g.transform.position);
                float ad = Quaternion.Angle(rotBefore[i], g.transform.rotation);
                bool gPass = g.motionKind == GateMotionKind.SlideWorldOffset ? (pd > 1.0f) : (ad > 45.0f);
                if (!gPass) allGatesPassed = false;
                gateReports.Add(new QaSmokeGateReport
                {
                    name = g.name,
                    displayName = g.displayName,
                    motionKind = g.motionKind.ToString(),
                    durationSeconds = g.durationSeconds,
                    isOpenAfter = g.IsOpen,
                    positionDeltaM = pd,
                    angleDeltaDeg = ad,
                    passed = gPass,
                });
            }
            yield return CaptureNamedShot("06-f2-gates-open.png");

            // Step 7: Wait for async ScreenCapture.CaptureScreenshot files to flush to disk (up to 6s)
            float waitStart = Time.realtimeSinceStartup;
            while (Time.realtimeSinceStartup - waitStart < 6.0f)
            {
                bool allReady = true;
                foreach (var sp in shotPaths)
                {
                    if (!File.Exists(sp) || new FileInfo(sp).Length <= 1024)
                    {
                        allReady = false;
                        break;
                    }
                }
                if (allReady) break;
                yield return new WaitForSeconds(0.1f);
            }

            bool waypointsOk = wpReports.Count >= 3;
            foreach (var w in wpReports)
            {
                if (!w.grounded || w.positionY <= -0.5f) waypointsOk = false;
            }
            if (f1MoveDelta <= 0.1f) waypointsOk = false;

            bool seasonsOk = initialSeason == "Winter" && !initialEvening && summerApplied && summerActive > 0 &&
                winterInactive && snowStopped && eveningApplied && nightWeight > 0.99f && eveningLightsActive;

            bool logsOk = smokeLogErrors == 0 && smokeLogExceptions == 0 && smokeLogAsserts == 0;
            bool overallPass = pipeReport.urpActive && pipeReport.invalidShaderRendererCount == 0 &&
                umbraReport.passed && waypointsOk && seasonsOk && allGatesPassed && logsOk;

            var report = new QaSmokeReport
            {
                schemaVersion = "qa-smoke-v1",
                passed = overallPass,
                timestampUtc = DateTime.UtcNow.ToString("o"),
                unityVersion = Application.unityVersion,
                graphicsDeviceType = SystemInfo.graphicsDeviceType.ToString(),
                screenWidth = Screen.width,
                screenHeight = Screen.height,
                durationSeconds = Time.realtimeSinceStartup - tStart,
                pipeline = pipeReport,
                umbra = umbraReport,
                waypoints = wpReports.ToArray(),
                seasons = seasonsReport,
                atmosphere = atmosphereReport,
                gates = gateReports.ToArray(),
                runtimeLogs = new QaSmokeLogsReport
                {
                    errorCount = smokeLogErrors,
                    exceptionCount = smokeLogExceptions,
                    assertCount = smokeLogAsserts,
                    samples = smokeLogSamples.ToArray(),
                },
                screenshots = shotNames.ToArray(),
            };

            File.WriteAllText(Path.Combine(smokeDir, "smoke-result.json"), JsonUtility.ToJson(report, true));
            Debug.Log($"QA_SMOKE_FINISHED passed={overallPass} umbraCulled={umbraReport.culledByUmbraCount} gates={gateReports.Count} logsErr={smokeLogErrors + smokeLogExceptions}");
            UnhookSmokeLogs();
            Application.Quit(overallPass ? 0 : 1);
        }

        IEnumerator Smoke()
        {
            yield return new WaitForSeconds(4);
            Physics.SyncTransforms();
            bool grounded = Physics.Raycast(transform.position + Vector3.up * 0.5f, Vector3.down, out var hit, 3f);
            var start = transform.position;
            motor.Move(transform.right * 0.5f);
            bool movement = Vector3.Distance(start, transform.position) > 0.1f;
            bool groundAtRiver = Physics.Raycast(riverSpawn + Vector3.up * 2f, Vector3.down, 5f);
            bool materialPass = true;
            foreach (var r in FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
                foreach (var mat in r.sharedMaterials)
                    if (!mat || !mat.shader || !mat.shader.isSupported || mat.shader.name.Contains("InternalErrorShader"))
                        materialPass = false;
            bool pipelinePass = GraphicsSettings.currentRenderPipeline && RenderPipelineManager.currentPipeline != null && Shader.globalRenderPipeline == "UniversalPipeline";
            yield return new WaitForEndOfFrame();
            var pixels = new Texture2D(Screen.width, Screen.height, TextureFormat.RGB24, false);
            pixels.ReadPixels(new Rect(0, 0, Screen.width, Screen.height), 0, 0);
            pixels.Apply();
            var colors = pixels.GetPixels32();
            int magenta = 0, samples = 0;
            for (int i = 0; i < colors.Length; i += 16)
            {
                samples++;
                var c = colors[i];
                if (c.r > 235 && c.g < 35 && c.b > 235) magenta++;
            }
            float magentaFraction = (float)magenta / samples;
            Destroy(pixels);
            bool renderPass = magentaFraction < 0.01f;
            Directory.CreateDirectory(evidenceDirectory);
            var report = "RECONSTRUCTION_RUNTIME " + (grounded && movement && groundAtRiver && materialPass && pipelinePass && renderPass ? "PASS" : "FAIL") +
                "\nground=" + grounded + " movement=" + movement + " river_ground=" + groundAtRiver + " materials=" + materialPass +
                "\npipeline=" + pipelinePass + " active=" + (GraphicsSettings.currentRenderPipeline ? GraphicsSettings.currentRenderPipeline.name : "none") +
                " tag=" + Shader.globalRenderPipeline + " magenta_fraction=" + magentaFraction +
                "\nposition=" + transform.position + " ground_object=" + (grounded ? hit.collider.name : "none");
            Debug.Log(report);
            File.WriteAllText(Path.Combine(evidenceDirectory, "runtime-result.txt"), report);
            ScreenCapture.CaptureScreenshot(Path.Combine(evidenceDirectory, "player-courtyard.png"));
        }

        void OnDisable()
        {
            UnhookSmokeLogs();
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
        }

        void OnDestroy()
        {
            UnhookSmokeLogs();
        }
    }
}
