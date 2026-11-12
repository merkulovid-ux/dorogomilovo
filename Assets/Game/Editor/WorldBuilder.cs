using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace Dorogomilovo.Editor
{
    public static class WorldBuilder
    {
        static Transform root;
        static Material concrete, plaster, dark, glass, rust, snow, road, green, wood, warm;
        static List<Light> lights;
        public static SessionController Build()
        {
            root = new GameObject("Дорогомилово • январь 2026").transform;
            lights = new List<Light>();
            concrete = Mat("Concrete", new Color(.39f,.43f,.43f));
            plaster = Mat("Plaster", new Color(.69f,.65f,.54f));
            dark = Mat("Dark metal", new Color(.13f,.18f,.19f));
            glass = Mat("Window glass", new Color(.14f,.26f,.28f));
            rust = Mat("Brick red", new Color(.43f,.24f,.19f));
            snow = Mat("Old snow", new Color(.72f,.78f,.77f));
            road = Mat("Asphalt", new Color(.19f,.23f,.24f));
            green = Mat("Oxide green", new Color(.24f,.36f,.31f));
            wood = Mat("Weathered wood", new Color(.38f,.30f,.20f));
            warm = Mat("Warm windows", new Color(.98f,.66f,.26f));
            var water = Mat("Moscow river", new Color(.12f,.25f,.29f));
            Cube("Ground", new Vector3(0,-.3f,0), new Vector3(76,.5f,68), concrete);
            Cube("Central street", new Vector3(0,-.02f,0), new Vector3(68,.05f,7), road);
            Cube("Courtyard path", new Vector3(-9,.01f,-14), new Vector3(7,.08f,26), road);
            Cube("North path", new Vector3(13,.01f,14), new Vector3(7,.08f,26), road);
            Cube("River", new Vector3(40,-.12f,0), new Vector3(15,.12f,70), water, false);
            Cube("Quay", new Vector3(30,-.03f,0), new Vector3(4,.15f,66), snow);
            for (int z = -29; z < 31; z += 3)
            {
                Cube("Quay pillar",new Vector3(32,.65f,z),new Vector3(.3f,1.3f,.3f),concrete);
                Cube("Quay railing",new Vector3(32,.85f,z+1.5f),new Vector3(.12f,.12f,3),dark);
            }
            Cube("Quay collision",new Vector3(32,1,0),new Vector3(.2f,2,68),dark);
            // Tall northern facades frame the view; southern buildings stay low for camera readability.
            Apartment(-20,23,17,7,4,plaster);
            Apartment(2,25,17,7,5,concrete);
            Apartment(-25,-12,11,7,2,plaster);
            Apartment(11,-26,18,5,1,plaster);
            BerezhkovskayaHouse4();
            Shop(21,18,"АПТЕКА",green);
            Shop(-25,7,"ТЕХНИЧЕСКИЙ СКЛАД",rust);
            // The sector divider has one physical gate; the west passage is a deliberate interaction.
            Cube("West barrier",new Vector3(-18,.8f,2),new Vector3(30,1.6f,.6f),concrete);
            Cube("East barrier",new Vector3(18,.8f,2),new Vector3(30,1.6f,.6f),concrete);
            var gate = Cube("Checkpoint gate",new Vector3(0,.85f,2),new Vector3(6,1.7f,.4f),rust);
            for (int x=-2;x<=2;x++) Cube("Gate stripe",new Vector3(x,.95f,1.75f),new Vector3(.35f,1.4f,.05f),snow,false).transform.SetParent(gate.transform,true);
            Sign("КОНТРОЛЬ • СЗО",new Vector3(0,3.2f,2.1f),.15f);
            Cube("Gate post",new Vector3(-3.4f,1.7f,2),new Vector3(.3f,3.4f,.3f),dark);
            Cube("Gate post",new Vector3(3.4f,1.7f,2),new Vector3(.3f,3.4f,.3f),dark);
            Cube("Gate beam",new Vector3(0,3.35f,2),new Vector3(7,.3f,.3f),dark);
            // Shelter and human-scale props.
            Cube("Shelter",new Vector3(-18,.8f,-24),new Vector3(8,1.6f,4),concrete);
            Cube("Shelter door",new Vector3(-17,.9f,-21.96f),new Vector3(1.4f,1.8f,.12f),green);
            Sign("УБЕЖИЩЕ 12",new Vector3(-17,2.2f,-21.8f),.12f);
            Bench(-13,-16); Bench(6,-13); Bench(23,-6);
            for(int i=0;i<7;i++)
            {
                Tree(-5 + (i%3)*10,-19+(i/3)*10);
                Cube("Snow drift",new Vector3(-30+i*8,.02f,-29),new Vector3(4,.12f,1.2f),snow,false);
            }
            for(int i=0;i<9;i++) Cube("Street markings",new Vector3(-28+i*7,.04f,-.1f),new Vector3(2,.025f,.12f),snow,false);
            for(int i=0;i<5;i++) Lamp(27,-23+i*11);
            Lamp(-10,-14); Lamp(8,-9); Lamp(9,12);
            Playground(-2,-14);
            Boundary(-35,0,1,68); Boundary(0,-33,70,1); Boundary(0,33,70,1);
            // CC0 Kenney industrial meshes enrich the silhouette and technical yard.
            Imported("building-a",new Vector3(-29,0,30),6);
            Imported("chimney-large",new Vector3(-30,0,21),5);
            Imported("shipping-container-a",new Vector3(-26,0,-26),4);
            Imported("detail-tank",new Vector3(27,0,26),4);
            var sergey = Person("Дядя Серёжа",new Vector3(-14,0,-19),wood);
            AddInteraction(sergey,InteractionKind.Sergey,"Дядя Серёжа");
            var guard = Person("Охранник СЗО",new Vector3(3.4f,0,-2.5f),green);
            AddInteraction(guard,InteractionKind.Guard,"Поговорить с охранником");
            var medicine=Cube("Medicine",new Vector3(18,.9f,12.5f),new Vector3(.35f,.6f,.3f),green);
            Cube("Medicine table",new Vector3(18,.35f,12.5f),new Vector3(1.6f,.7f,.8f),wood);
            AddInteraction(medicine,InteractionKind.Medicine,"Забрать корвалол");
            var fuse=Cube("Fuse case",new Vector3(-23,.65f,-4),new Vector3(.9f,.5f,.6f),warm);
            AddInteraction(fuse,InteractionKind.Fuse,"Открыть технический ящик");
            var generator=Cube("Generator",new Vector3(24,.8f,-14),new Vector3(2.8f,1.6f,1.8f),green);
            Cube("Generator exhaust",new Vector3(24.9f,1.95f,-14),new Vector3(.3f,1.2f,.3f),dark);
            AddInteraction(generator,InteractionKind.Generator,"Резервный генератор");
            Sign("РЕЗЕРВ • 220 В",new Vector3(24,1.6f,-15),.09f);
            var notice=Cube("Notice board",new Vector3(-19,1.4f,-18),new Vector3(1.2f,1.5f,.2f),wood);
            Cube("Notice paper",new Vector3(-19,1.5f,-18.12f),new Vector3(.8f,.9f,.025f),snow,false);
            AddInteraction(notice,InteractionKind.Notice,"Прочитать распоряжение № 17");
            var passage=Cube("Service passage",new Vector3(-30,1,-2.5f),new Vector3(1.5f,2,.2f),green);
            AddInteraction(passage,InteractionKind.Passage,"Служебная калитка за складом");
            var note=Cube("Letter",new Vector3(6,.7f,-13),new Vector3(.3f,.03f,.25f),snow,false);
            AddInteraction(note,InteractionKind.Memorial,"Записка на скамейке");
            var actor=new GameObject("Player"); actor.transform.position=new Vector3(-17,.1f,-19);
            var controller=actor.AddComponent<CharacterController>(); controller.height=1.8f; controller.radius=.35f; controller.center=new Vector3(0,.9f,0); controller.stepOffset=.3f;
            var motor=actor.AddComponent<PlayerMotor>();
            var cameraObject=new GameObject("Main Camera"); cameraObject.tag="MainCamera";
            var camera=cameraObject.AddComponent<Camera>(); camera.orthographic=false; camera.fieldOfView=72; camera.nearClipPlane=.08f; camera.farClipPlane=220; camera.backgroundColor=new Color(.35f,.43f,.47f); camera.clearFlags=CameraClearFlags.SolidColor;
            cameraObject.AddComponent<AudioListener>();
            var follow=cameraObject.AddComponent<FirstPersonCamera>(); follow.target=actor.transform; follow.Snap();
            var sunObject=new GameObject("Winter sun"); var sun=sunObject.AddComponent<Light>(); sun.type=LightType.Directional; sun.intensity=1.1f; sun.color=new Color(1,.87f,.7f); sun.shadows=LightShadows.Soft; sunObject.transform.rotation=Quaternion.Euler(32,-35,0);
            RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight=new Color(.48f,.57f,.63f);
            RenderSettings.fog=true; RenderSettings.fogColor=camera.backgroundColor; RenderSettings.fogMode=FogMode.Linear; RenderSettings.fogStartDistance=55; RenderSettings.fogEndDistance=125;
            var sessionObject=new GameObject("Game Session"); var session=sessionObject.AddComponent<SessionController>();
            session.player=motor; session.gate=gate; session.restoredLights=lights.ToArray();
            sessionObject.AddComponent<GameHud>();
            return session;
        }
        static Material Mat(string name,Color color)
        {
            string path="Assets/Game/Generated/Materials/"+name+".mat";
            var material=AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!material) { material=new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(material,path); }
            material.color=color; material.SetFloat("_Smoothness",.1f); material.enableInstancing=true; return material;
        }
        static void BerezhkovskayaHouse4()
        {
            // Compressed interpretation of the verified 2025 Yandex panorama; river on the east.
            House4Model.Create(root);
            Cube("House 4 grass strip",new Vector3(18,.04f,-2),new Vector3(2,.1f,32),green,false);
            Cube("Embankment roadway",new Vector3(24,-.005f,0),new Vector3(9,.05f,64),road);
            for(int lane=0;lane<2;lane++)for(int segment=0;segment<11;segment++)Cube("Embankment lane marking",new Vector3(22.5f+lane*3,.04f,-29+segment*6),new Vector3(.1f,.02f,2.5f),snow,false);
            // Covered pedestrian bridge as a distant landmark, not an exact engineering replica.
            Cube("Bridge deck",new Vector3(48,5,30),new Vector3(39,.7f,4),concrete,false);
            for(int i=0;i<14;i++)
            {
                float x=29+i*3;
                for(int side=-1;side<=1;side+=2)
                {
                    Cube("Bridge upright",new Vector3(x,6.4f,30+side*1.8f),new Vector3(.15f,3,.15f),warm,false);
                    var roof=Cube("Bridge roof rib",new Vector3(x,8.2f,30+side*.9f),new Vector3(.15f,.15f,2.5f),warm,false);roof.transform.rotation=Quaternion.Euler(side*24,0,0);
                }
            }
            for(int side=-1;side<=1;side+=2)Cube("Bridge glazing",new Vector3(48,6.5f,30+side*1.85f),new Vector3(39,2.1f,.04f),glass,false);
            Cube("Opposite bank",new Vector3(67,-.1f,0),new Vector3(15,.2f,100),concrete,false);
            for(int i=0;i<7;i++) Cube("Opposite bank skyline",new Vector3(72,5+i%3*2,-34+i*12),new Vector3(9,10+i%3*4,9),i%2==0?plaster:concrete,false);
        }
        static GameObject Cube(string name,Vector3 position,Vector3 size,Material mat,bool collide=true)
        {
            var obj=GameObject.CreatePrimitive(PrimitiveType.Cube); obj.name=name; obj.transform.SetParent(root); obj.transform.position=position; obj.transform.localScale=size;
            obj.GetComponent<Renderer>().sharedMaterial=mat;
            if (!collide) Object.DestroyImmediate(obj.GetComponent<Collider>());
            return obj;
        }
        static void Apartment(float x,float z,float width,float depth,int floors,Material facade)
        {
            float height=floors*2.5f;
            Cube("Панельный дом",new Vector3(x,height/2,z),new Vector3(width,height,depth),facade);
            Cube("Flat roof",new Vector3(x,height+.1f,z),new Vector3(width+.4f,.22f,depth+.4f),snow);
            for(int floor=0;floor<floors;floor++)
            {
                Cube("Panel seam",new Vector3(x,floor*2.5f+.2f,z-depth/2-.025f),new Vector3(width,.06f,.06f),concrete,false);
                for(float wx=-width/2+1.2f;wx<width/2-1;wx+=2.4f)
                {
                    Cube("Window frame",new Vector3(x+wx,1.5f+floor*2.5f,z-depth/2-.07f),new Vector3(1.4f,1.5f,.12f),snow,false);
                    Cube("Window",new Vector3(x+wx,1.5f+floor*2.5f,z-depth/2-.15f),new Vector3(1.15f,1.25f,.08f),glass,false);
                    Cube("Window mullion",new Vector3(x+wx,1.5f+floor*2.5f,z-depth/2-.21f),new Vector3(.06f,1.25f,.05f),concrete,false);
                }
            }
            Cube("Entrance",new Vector3(x,.95f,z-depth/2-.23f),new Vector3(1.3f,1.9f,.25f),green);
            Cube("Entrance canopy",new Vector3(x,2.2f,z-depth/2-.8f),new Vector3(2.4f,.15f,1.8f),dark);
            Sign("БЕРЕЖКОВСКАЯ",new Vector3(x+width/2-3,2.4f,z-depth/2-.3f),.07f);
        }
        static void Shop(float x,float z,string title,Material facade)
        {
            Cube(title,new Vector3(x,1.65f,z),new Vector3(10,3.3f,6),facade);
            Cube("Shop roof",new Vector3(x,3.45f,z),new Vector3(10.6f,.3f,6.5f),snow);
            Cube("Shop door",new Vector3(x,1.2f,z-3.08f),new Vector3(1.5f,2.4f,.15f),glass);
            Cube("Shop window",new Vector3(x-3,1.6f,z-3.09f),new Vector3(2.4f,1.7f,.13f),glass,false);
            Cube("Shop window",new Vector3(x+3,1.6f,z-3.09f),new Vector3(2.4f,1.7f,.13f),glass,false);
            Sign(title,new Vector3(x,3,z-3.2f),.14f);
        }
        static void Sign(string text,Vector3 pos,float size)
        {
            var obj=new GameObject(text); obj.transform.SetParent(root); obj.transform.position=pos;
            var mesh=obj.AddComponent<TextMesh>(); mesh.text=text; mesh.characterSize=size; mesh.fontSize=64; mesh.anchor=TextAnchor.MiddleCenter; mesh.color=new Color(.94f,.88f,.69f);
        }
        static GameObject Person(string name,Vector3 pos,Material coat,bool collider=true)
        {
            var obj=new GameObject(name); obj.transform.SetParent(root); obj.transform.position=pos;
            var torso=Cube("Coat",pos+new Vector3(0,.95f,0),new Vector3(.62f,1.05f,.4f),coat,false); torso.transform.SetParent(obj.transform,true);
            var skin=Mat("Skin",new Color(.7f,.51f,.36f));
            var head=Cube("Head",pos+new Vector3(0,1.68f,0),new Vector3(.38f,.4f,.37f),skin,false);head.transform.SetParent(obj.transform,true);
            var cap=Cube("Winter cap",pos+new Vector3(0,1.91f,0),new Vector3(.43f,.14f,.42f),dark,false);cap.transform.SetParent(obj.transform,true);
            for(int i=-1;i<=1;i+=2)
            {
                var leg=Cube("Boot",pos+new Vector3(i*.18f,.28f,0),new Vector3(.22f,.56f,.3f),dark,false);leg.transform.SetParent(obj.transform,true);
                var arm=Cube("Sleeve",pos+new Vector3(i*.41f,.91f,0),new Vector3(.19f,.83f,.28f),coat,false);arm.transform.SetParent(obj.transform,true);
            }
            if(collider) { var c=obj.AddComponent<CapsuleCollider>();c.center=new Vector3(0,.9f,0);c.height=1.8f;c.radius=.4f; }
            return obj;
        }
        static void AddInteraction(GameObject obj,InteractionKind kind,string title)
        { var component=obj.AddComponent<Interactable>();component.kind=kind;component.title=title; }
        static void Bench(float x,float z)
        {
            Cube("Bench seat",new Vector3(x,.6f,z),new Vector3(2,.15f,.65f),wood);
            Cube("Bench back",new Vector3(x,1,z+.3f),new Vector3(2,.7f,.12f),wood);
            for(int i=-1;i<=1;i+=2)Cube("Bench leg",new Vector3(x+i*.7f,.3f,z),new Vector3(.1f,.6f,.5f),dark);
        }
        static void Tree(float x,float z)
        {
            Cube("Tree trunk",new Vector3(x,1.5f,z),new Vector3(.24f,3,.24f),wood);
            for(int i=-1;i<=1;i+=2)
            {
                var branch=Cube("Bare branch",new Vector3(x+i*.45f,2.65f,z),new Vector3(.12f,1.7f,.12f),wood,false);branch.transform.rotation=Quaternion.Euler(0,0,i*35);
            }
        }
        static void Lamp(float x,float z)
        {
            Cube("Street lamp",new Vector3(x,2.4f,z),new Vector3(.12f,4.8f,.12f),dark);
            Cube("Lamp shade",new Vector3(x,4.6f,z),new Vector3(.55f,.15f,.55f),warm,false);
            var obj=new GameObject("Restored courtyard light");obj.transform.SetParent(root);obj.transform.position=new Vector3(x,4.2f,z);
            var light=obj.AddComponent<Light>();light.type=LightType.Point;light.range=8;light.intensity=2.3f;light.color=new Color(1,.68f,.3f);light.shadows=LightShadows.None;light.enabled=false;lights.Add(light);
        }
        static void Playground(float x,float z)
        {
            Cube("Sandbox",new Vector3(x,.1f,z),new Vector3(4,.2f,3),wood);
            Cube("Sandbox snow",new Vector3(x,.22f,z),new Vector3(3.6f,.1f,2.6f),snow,false);
            for(int i=-1;i<=1;i+=2)Cube("Swing frame",new Vector3(x+i*1.5f,1.7f,z+4),new Vector3(.15f,3.4f,.15f),green);
            Cube("Swing beam",new Vector3(x,3.4f,z+4),new Vector3(3.2f,.15f,.15f),green);
            for(int i=-1;i<=1;i+=2)Cube("Swing chain",new Vector3(x+i*.4f,2,z+4),new Vector3(.035f,2.5f,.035f),dark,false);
            Cube("Swing seat",new Vector3(x,.75f,z+4),new Vector3(1,.12f,.5f),wood);
        }
        static void Boundary(float x,float z,float width,float depth)
        { Cube("District boundary",new Vector3(x,1,z),new Vector3(width,2,depth),concrete); }
        static void Imported(string asset,Vector3 pos,float scale)
        {
            var prefab=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/ThirdParty/KenneyIndustrial/"+asset+".fbx");
            if(!prefab) { Debug.LogWarning("CC0 mesh not imported: "+asset);return; }
            var obj=(GameObject)PrefabUtility.InstantiatePrefab(prefab);obj.transform.SetParent(root);obj.transform.position=pos;obj.transform.localScale=Vector3.one*scale;
            var texture=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/ThirdParty/KenneyIndustrial/Textures/colormap.png");
            var mat=Mat("Kenney palette",Color.white);mat.mainTexture=texture;
            foreach(var renderer in obj.GetComponentsInChildren<MeshRenderer>())renderer.sharedMaterial=mat;
            // Backdrop geometry sits outside the walkable paths.
        }
    }
}
