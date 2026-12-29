using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using VRC.SDK3.Components;
#if UNITY_POST_PROCESSING_STACK_V2
using UnityEngine.Rendering.PostProcessing;
#endif

/// <summary>メニュー「ChillArcade」からワールドのシーンを組み立てる。</summary>
public static class ChillArcadeSetup
{
    // YamaPlayer 本体 prefab の GUID (YamaPlayer 自身のメニューが使っているものと同じ)
    const string YamaPlayerGuid = "0ca92d0fbf2bf3944bfeef01f4977da5";
    const string YamaPlayerName = "YamaPlayer";
    const string SlotsRoot = "MachineSlots (筐体スロット)";
    const string GuideName = "Guide (公開時は消えます)";   // 旧版が置いていた目安の箱。見つけたら消す
    const int PostLayer = 22;

    [Serializable] class Layout
    {
        public Mat[] materials; public Lamp[] lights; public Place[] seats; public Place[] slots; public Panel[] panels;
        public Vector3 roomMin, roomMax, pitMin, pitMax, arcadeMin, arcadeMax, arcadeProbe;
        public Place spawn; public ScreenInfo screen; public MirrorInfo mirror;
    }
    [Serializable] class Mat
    {
        public string name, tex, normal, mode; public Color color, emission;
        public float normalScale, tileX, tileY, metallic, smoothness, emissionStrength;
    }
    [Serializable] class Lamp { public string name; public Vector3 pos; public Color color; public float range, intensity; }
    [Serializable] class Place { public Vector3 pos; public float yaw; }
    [Serializable] class ScreenInfo { public Vector3 pos; public float yaw, scale; }
    [Serializable] class MirrorInfo { public Vector3 pos; public float yaw, width, height; }
    [Serializable] class Panel { public string id; public Vector3 pos; public float yaw; }

    static string _root;
    /// <summary>このフォルダを Assets 内のどこへ移動しても動くように、実際の位置を調べる。</summary>
    static string Root
    {
        get
        {
            if (!string.IsNullOrEmpty(_root) && AssetDatabase.IsValidFolder(_root)) return _root;
            string self = AssetDatabase.FindAssets("ChillArcadeSetup t:MonoScript").Select(AssetDatabase.GUIDToAssetPath)
                .First(p => p.EndsWith("/Editor/ChillArcadeSetup.cs"));
            return _root = self.Substring(0, self.Length - "/Editor/ChillArcadeSetup.cs".Length);
        }
    }
    static string Generated
    {
        get
        {
            if (!AssetDatabase.IsValidFolder(Root + "/Generated")) AssetDatabase.CreateFolder(Root, "Generated");
            return Root + "/Generated";
        }
    }
    static Layout LoadLayout()
    {
        return JsonUtility.FromJson<Layout>(File.ReadAllText(Root + "/Editor/layout.json"));
    }

    // ------------------------------------------------------------------ メニュー

    [MenuItem("ChillArcade/1. ワールドを作成", priority = 1)]
    static void BuildWorld()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling)
        {
            EditorUtility.DisplayDialog("ChillArcade", "再生中・コンパイル中は実行できません。止めてからもう一度押してください。", "OK");
            return;
        }
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        try
        {
            Build();
        }
        finally
        {
            EditorUtility.ClearProgressBar();
        }
    }

    static void Build()
    {
        Layout data = LoadLayout();
        Progress("ギミックを準備中", .05f);
        EnsurePrograms();
        if (PlayerSettings.colorSpace != ColorSpace.Linear) PlayerSettings.colorSpace = ColorSpace.Linear;

        Progress("テクスチャとマテリアルを作成中", .15f);
        Dictionary<string, Material> mats = CreateMaterials(data);
        Progress("部屋のモデルを読み込み中", .3f);
        GameObject modelAsset = ImportModel(mats);

        Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        Progress("部屋を配置中", .5f);
        PlaceSlots(data);
        GameObject[] dim = PlaceCommon(data, modelAsset, mats, PlaceWorldDescriptor(data));
        bool hasPlayer = PlaceYamaPlayer(data);

        // 既存のシーンは上書きしない。作り直すと ChillArcade 1.unity のように別名になる
        string path = AssetDatabase.GenerateUniqueAssetPath(Root + "/ChillArcade.unity");
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene, path);
        AssetDatabase.SaveAssets();
        EditorUtility.ClearProgressBar();

        string msg = "シーンを作成しました:\n" + path + "\n\n";
        if (!hasPlayer)
            msg += "※ YamaPlayer が見つかりませんでした。VCC で YamaPlayer を追加してから、メニュー「ChillArcade > YamaPlayer を配置」を押してください。\n\n";
        if (dim.Length == 0)
            msg += "※ Post Processing が入っていないため、光のにじみと明るさボタンは省略しました。Package Manager で Post Processing を入れて作り直すと有効になります。\n\n";
        msg += "続けてライトを焼き込みますか?(PC によって数分〜十数分)\n筐体を先に並べるなら「あとで」を選び、並べ終えてから「2. ライトを焼き込む」を押してください。";
        if (EditorUtility.DisplayDialog("ChillArcade", msg, "焼き込む", "あとで")) Bake();
    }

    [MenuItem("ChillArcade/2. ライトを焼き込む", priority = 2)]
    static void Bake()
    {
        if (string.IsNullOrEmpty(SceneManager.GetActiveScene().path))
        {
            EditorUtility.DisplayDialog("ChillArcade", "先にシーンを保存してください。", "OK");
            return;
        }
        if (!Lightmapping.isRunning && !Lightmapping.BakeAsync())
            EditorUtility.DisplayDialog("ChillArcade", "ライトの焼き込みを開始できませんでした。Console のエラーを確認してください。", "OK");
    }

    // 更新時に作り直す、このスクリプト製のまとまり(スロット・YamaPlayer・VRCWorld・スポーン・カメラは残す)
    static readonly string[] Rebuilt = { "Room", "Lights (焼き込み専用)", "Probes", "Seats", "Rain", "Mirror (最初はオフ)", "Post Processing", "Buttons" };

    [MenuItem("ChillArcade/3. 筐体を残したまま最新版に更新", priority = 3)]
    static void UpdateWorld()
    {
        Scene scene = SceneManager.GetActiveScene();
        List<GameObject> roots = scene.GetRootGameObjects().ToList();
        GameObject slots = roots.FirstOrDefault(g => g.name == SlotsRoot);
        VRCSceneDescriptor desc = roots.SelectMany(g => g.GetComponentsInChildren<VRCSceneDescriptor>(true)).FirstOrDefault();
        if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling || string.IsNullOrEmpty(scene.path)
            || slots == null || desc == null || desc.ReferenceCamera == null || desc.ReferenceCamera.GetComponent<Camera>() == null)
        {
            EditorUtility.DisplayDialog("ChillArcade", "「1. ワールドを作成」で作ったシーンを開き、再生を止めた状態で押してください。", "OK");
            return;
        }
        if (!EditorUtility.DisplayDialog("ChillArcade", "部屋・ライト・椅子・雨・鏡・ボタン・画面効果を最新版に作り直します。\n\n"
            + "残るもの: 筐体、YamaPlayer、スポーン地点、自分で置いたもの\n"
            + "消えるもの: 上の作り直すものへの手動の変更と、その中に入れたもの\n\n先に今のシーンの控えを保存します。", "更新する", "やめる")) return;

        string backup = AssetDatabase.GenerateUniqueAssetPath(Path.ChangeExtension(scene.path, null).Replace('\\', '/') + "_backup.unity");
        if (!EditorSceneManager.SaveScene(scene, backup, true))
        {
            EditorUtility.DisplayDialog("ChillArcade", "控えを保存できなかったため、何も変更していません。", "OK");
            return;
        }
        try
        {
            Layout data = LoadLayout();
            Progress("ギミックと素材を準備中", .1f);
            EnsurePrograms();
            Dictionary<string, Material> mats = CreateMaterials(data);
            Progress("部屋のモデルを読み込み中", .3f);
            GameObject modelAsset = ImportModel(mats);
            Progress("配置を更新中", .6f);
            foreach (GameObject g in roots.Where(g => Rebuilt.Contains(g.name))) UnityEngine.Object.DestroyImmediate(g);
            PlaceSlots(data);
            PlaceCommon(data, modelAsset, mats, desc.ReferenceCamera.GetComponent<Camera>());
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            AssetDatabase.SaveAssets();
        }
        finally
        {
            EditorUtility.ClearProgressBar();
        }
        if (EditorUtility.DisplayDialog("ChillArcade", "更新しました。\n控え: " + backup + "\n\nライトを焼き込み直しますか?(焼き込むまで明るさは正しく出ません)", "焼き込む", "あとで")) Bake();
    }

    /// <summary>新規作成と更新で共通の部分。画面効果の段階(暗め / おやすみ)を返す。</summary>
    static GameObject[] PlaceCommon(Layout data, GameObject modelAsset, Dictionary<string, Material> mats, Camera cam)
    {
        cam.nearClipPlane = .05f;               // 小さすぎると遠くの面がちらつく
        PlaceRoom(modelAsset, data);
        PlaceLights(data);
        PlaceProbes(data);
        PlaceSeats(data);
        GameObject rain = PlaceRain(data);
        GameObject mirror = PlaceMirror(data);
        GameObject[] dim = PlacePostProcessing(cam);
        PlacePanels(data, mats, mirror, rain, dim);
        ConfigureLighting();
        return dim;
    }

    [MenuItem("ChillArcade/YamaPlayer を配置", priority = 20)]
    static void PlaceYamaPlayerMenu()
    {
        GameObject existing = SceneManager.GetActiveScene().GetRootGameObjects().FirstOrDefault(g => g.name == YamaPlayerName);
        if (existing != null)
        {
            Selection.activeGameObject = existing;
            EditorUtility.DisplayDialog("ChillArcade", "YamaPlayer はすでに置かれています。", "OK");
            return;
        }
        if (!PlaceYamaPlayer(LoadLayout()))
        {
            EditorUtility.DisplayDialog("ChillArcade", "YamaPlayer が見つかりません。VCC の Manage Project から YamaPlayer を追加してください。", "OK");
            return;
        }
        EditorSceneManager.MarkSceneDirty(SceneManager.GetActiveScene());
    }

    [MenuItem("ChillArcade/選択した筐体を空きスロットに並べる", priority = 21)]
    static void SnapMachines()
    {
        GameObject root = SceneManager.GetActiveScene().GetRootGameObjects().FirstOrDefault(g => g.name == SlotsRoot);
        if (root == null)
        {
            EditorUtility.DisplayDialog("ChillArcade", "このシーンに筐体スロットがありません。", "OK");
            return;
        }
        RemoveOldGuides(root.transform);
        List<Transform> free = root.transform.Cast<Transform>().Where(s => s.childCount == 0).ToList();
        int placed = 0, skipped = 0;
        foreach (GameObject picked in Selection.gameObjects)
        {
            if (picked.transform.IsChildOf(root.transform)) continue;
            if (placed >= free.Count) { skipped++; continue; }
            GameObject machine = picked;
            if (EditorUtility.IsPersistent(picked))          // Project ウィンドウの prefab なら新しく置く
            {
                machine = PrefabUtility.InstantiatePrefab(picked) as GameObject;
                if (machine == null) continue;
                Undo.RegisterCreatedObjectUndo(machine, "筐体を配置");
            }
            Transform slot = free[placed++];
            Undo.SetTransformParent(machine.transform, slot, "筐体を配置");
            Undo.RecordObject(machine.transform, "筐体を配置");
            machine.transform.localPosition = Vector3.zero;
            machine.transform.localRotation = Quaternion.identity;
            PrefabUtility.RecordPrefabInstancePropertyModifications(machine.transform);
        }
        if (placed == 0 && skipped == 0)
            EditorUtility.DisplayDialog("ChillArcade", "Hierarchy か Project で筐体(prefab)を選んでから押してください。", "OK");
        else if (skipped > 0)
            EditorUtility.DisplayDialog("ChillArcade", "空きスロットが足りず、" + skipped + " 台は置けませんでした。", "OK");
    }

    [MenuItem("ChillArcade/仮の筐体(水色の箱)を消す", priority = 22)]
    static void RemoveGuidesMenu()
    {
        GameObject root = SceneManager.GetActiveScene().GetRootGameObjects().FirstOrDefault(g => g.name == SlotsRoot);
        int n = root == null ? 0 : RemoveOldGuides(root.transform);
        if (n > 0) EditorSceneManager.MarkSceneDirty(SceneManager.GetActiveScene());
        EditorUtility.DisplayDialog("ChillArcade", n > 0 ? n + " 個消しました。シーンを保存してください。" : "消すものはありませんでした。", "OK");
    }

    static void Progress(string text, float t) { EditorUtility.DisplayProgressBar("ChillArcade", text, t); }

    // ------------------------------------------------------------------ アセット

    /// <summary>UdonSharp のスクリプトに対応するプログラムアセットを用意してコンパイルする。</summary>
    static void EnsurePrograms()
    {
        bool created = false;
        foreach (string n in new[] { "ChillToggle", "ChillDimmer", "ChillSeat" })
        {
            string asset = Root + "/Scripts/" + n + ".asset";
            if (AssetDatabase.LoadAssetAtPath<UdonSharpProgramAsset>(asset) != null) continue;
            UdonSharpProgramAsset program = ScriptableObject.CreateInstance<UdonSharpProgramAsset>();
            program.sourceCsScript = AssetDatabase.LoadAssetAtPath<MonoScript>(Root + "/Scripts/" + n + ".cs");
            AssetDatabase.CreateAsset(program, asset);
            created = true;
        }
        if (!created) return;
        AssetDatabase.SaveAssets();
        AssetDatabase.Refresh();
        UdonSharp.Compiler.UdonSharpCompilerV1.CompileSync();
    }

    static Texture2D Tex(string name, bool normal)
    {
        string path = Root + "/Textures/" + name + ".png";
        TextureImporter imp = AssetImporter.GetAtPath(path) as TextureImporter;
        if (imp == null) { Debug.LogError("[ChillArcade] テクスチャがありません: " + path); return null; }
        TextureImporterType type = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
        bool alpha = name == "RainGlass";
        if (imp.textureType != type || imp.anisoLevel != 4 || imp.alphaIsTransparency != alpha)
        {
            imp.textureType = type; imp.anisoLevel = 4; imp.alphaIsTransparency = alpha;
            imp.SaveAndReimport();
        }
        return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
    }

    static Material SaveMaterial(string name, Shader shader)
    {
        string path = Generated + "/" + name + ".mat";
        Material m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (m == null) { m = new Material(shader); AssetDatabase.CreateAsset(m, path); }
        else m.shader = shader;
        return m;
    }

    static Dictionary<string, Material> CreateMaterials(Layout data)
    {
        Dictionary<string, Material> result = new Dictionary<string, Material>();
        foreach (Mat d in data.materials)
        {
            bool unlit = d.mode == "unlit";
            Material m = SaveMaterial(d.name, Shader.Find(unlit ? "Unlit/Texture" : "Standard"));
            result[d.name] = m;
            if (!string.IsNullOrEmpty(d.tex)) m.SetTexture("_MainTex", Tex(d.tex, false));   // 繰り返しは UV 側で済ませてある
            if (!unlit)
            {
                m.SetColor("_Color", d.color);
                m.SetFloat("_Metallic", d.metallic);
                m.SetFloat("_Glossiness", d.smoothness);
                if (!string.IsNullOrEmpty(d.normal))
                {
                    m.SetTexture("_BumpMap", Tex(d.normal, true));
                    m.SetFloat("_BumpScale", d.normalScale);
                    m.EnableKeyword("_NORMALMAP");
                }
                if (d.emissionStrength > 0)
                {
                    m.SetColor("_EmissionColor", (d.emission.linear * d.emissionStrength).gamma);
                    m.EnableKeyword("_EMISSION");
                    m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmissive;
                }
                if (d.mode == "fade") MakeFade(m);
            }
            EditorUtility.SetDirty(m);
        }
        return result;
    }

    static void MakeFade(Material m)
    {
        m.SetOverrideTag("RenderType", "Transparent");
        m.SetFloat("_Mode", 2);
        m.SetInt("_SrcBlend", (int)BlendMode.SrcAlpha);
        m.SetInt("_DstBlend", (int)BlendMode.OneMinusSrcAlpha);
        m.SetInt("_ZWrite", 0);
        m.EnableKeyword("_ALPHABLEND_ON");
        m.renderQueue = (int)RenderQueue.Transparent;
    }

    /// <summary>パッケージの上書きインポートでモデルとマテリアルの対応が外れていたら、付け直す。</summary>
    [InitializeOnLoadMethod]
    static void RelinkOnLoad() { EditorApplication.delayCall += RelinkMaterials; }

    class RelinkOnImport : AssetPostprocessor
    {
        static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] moved, string[] movedFrom)
        {
            if (imported.Any(p => p.EndsWith("/ChillArcadeRoom.fbx"))) EditorApplication.delayCall += RelinkMaterials;
        }
    }

    static void RelinkMaterials()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode || !AssetDatabase.IsValidFolder(Root + "/Generated")) return;
        ModelImporter imp = AssetImporter.GetAtPath(Root + "/Models/ChillArcadeRoom.fbx") as ModelImporter;
        if (imp == null || imp.GetExternalObjectMap().Count > 0) return;
        Dictionary<string, Material> mats = new Dictionary<string, Material>();
        foreach (Mat d in LoadLayout().materials)
        {
            Material m = AssetDatabase.LoadAssetAtPath<Material>(Root + "/Generated/" + d.name + ".mat");
            if (m != null) mats[d.name] = m;
        }
        if (mats.Count > 0) ImportModel(mats);
    }

    static GameObject ImportModel(Dictionary<string, Material> mats)
    {
        string path = Root + "/Models/ChillArcadeRoom.fbx";
        ModelImporter imp = (ModelImporter)AssetImporter.GetAtPath(path);
        imp.generateSecondaryUV = true;          // ライトマップ用 UV
        imp.importAnimation = false;
        imp.importCameras = false;
        imp.importLights = false;
        foreach (KeyValuePair<string, Material> kv in mats)
            imp.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), kv.Key), kv.Value);
        imp.SaveAndReimport();
        return AssetDatabase.LoadAssetAtPath<GameObject>(path);
    }

    // ------------------------------------------------------------------ 配置

    static GameObject New(string name, Transform parent, Vector3 pos, float yaw)
    {
        GameObject g = new GameObject(name);
        if (parent != null) g.transform.SetParent(parent, false);
        g.transform.localPosition = pos;
        g.transform.localRotation = Quaternion.Euler(0, yaw, 0);
        return g;
    }

    static void PlaceRoom(GameObject asset, Layout data)
    {
        GameObject room = (GameObject)PrefabUtility.InstantiatePrefab(asset);
        room.name = "Room";
        // FBX の取り込み設定に左右されないよう、床の位置で向きと大きさを確かめて合わせる
        Renderer floor = room.GetComponentsInChildren<Renderer>().First(r => r.name == "Struct_FloorArcade");
        Vector3 want = (data.arcadeMin + data.arcadeMax) / 2;
        float fix = (data.arcadeMax.x - data.arcadeMin.x) / Mathf.Max(floor.bounds.size.x, .0001f);
        if (Mathf.Abs(fix - 1) > .05f) room.transform.localScale *= fix;
        if (floor.bounds.center.x < 0) room.transform.Rotate(0, 180, 0, Space.World);
        if (Vector3.Distance(floor.bounds.center, new Vector3(want.x, floor.bounds.center.y, want.z)) > .3f)
            Debug.LogWarning("[ChillArcade] 部屋の向きが想定と違います。中心=" + floor.bounds.center);

        StaticEditorFlags inside = StaticEditorFlags.ContributeGI | StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccludeeStatic
            | StaticEditorFlags.OccluderStatic | StaticEditorFlags.ReflectionProbeStatic;
        StaticEditorFlags outside = StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccludeeStatic | StaticEditorFlags.ReflectionProbeStatic;
        foreach (MeshRenderer r in room.GetComponentsInChildren<MeshRenderer>())
        {
            if (r.name == "Collision")
            {
                r.gameObject.AddComponent<MeshCollider>().sharedMesh = r.GetComponent<MeshFilter>().sharedMesh;
                r.enabled = false;
                continue;
            }
            bool isOutside = r.name.StartsWith("Outside_") || r.name == "Window_Glass";
            GameObjectUtility.SetStaticEditorFlags(r.gameObject, isOutside ? outside : inside);
            if (isOutside) r.shadowCastingMode = ShadowCastingMode.Off;
        }
    }

    static void PlaceLights(Layout data)
    {
        Transform root = New("Lights (焼き込み専用)", null, Vector3.zero, 0).transform;
        foreach (Lamp l in data.lights)
        {
            Light light = New(l.name, root, l.pos, 0).AddComponent<Light>();
            light.type = LightType.Point;
            light.lightmapBakeType = LightmapBakeType.Baked;
            light.shadows = LightShadows.Soft;
            light.color = l.color;
            light.range = l.range;
            // 標準設定では intensity がガンマ空間で扱われるぶんを補正
            light.intensity = GraphicsSettings.lightsUseLinearIntensity ? l.intensity : Mathf.LinearToGammaSpace(l.intensity);
        }
    }

    static void PlaceProbes(Layout data)
    {
        Transform root = New("Probes", null, Vector3.zero, 0).transform;
        Vector3 a = data.roomMin, b = data.roomMax, c = (data.pitMin + data.pitMax) / 2;
        List<Vector3> pts = new List<Vector3>();
        int nx = Mathf.CeilToInt((b.x - a.x) / 1.5f) + 1; const int nz = 8;
        for (int i = 0; i < nx; i++)
        for (int j = 0; j < nz; j++)
        {
            float x = Mathf.Lerp(a.x + .4f, b.x - .4f, i / (nx - 1f)), z = Mathf.Lerp(a.z + .6f, b.z - .6f, j / (nz - 1f));
            foreach (float y in new[] { .55f, 1.4f, 2.6f }) pts.Add(new Vector3(x, y, z));
        }
        for (int i = -1; i <= 1; i++)
        for (int j = -1; j <= 1; j++)
            pts.Add(new Vector3(c.x + i * 1.8f, .2f, c.z + .3f + j * 1.0f));
        New("Light Probes", root, Vector3.zero, 0).AddComponent<LightProbeGroup>().probePositions = pts.ToArray();

        float split = data.arcadeMin.x;          // 仕切りの位置
        AddReflection(root, "Reflection Lounge", new Vector3(a.x, a.y, a.z), new Vector3(split, b.y, b.z), new Vector3((a.x + split) / 2, 1.6f, 0));
        AddReflection(root, "Reflection Arcade", new Vector3(split, 0, a.z), new Vector3(b.x, b.y, b.z), data.arcadeProbe);
    }

    static void AddReflection(Transform root, string name, Vector3 min, Vector3 max, Vector3 at)
    {
        Vector3 mid = (min + max) / 2;
        ReflectionProbe p = New(name, root, at, 0).AddComponent<ReflectionProbe>();
        p.mode = ReflectionProbeMode.Baked;
        p.boxProjection = true;
        p.center = mid - at;
        p.size = max - min;
        p.blendDistance = .3f;
        p.resolution = 256;
        p.farClipPlane = 300;
        p.clearFlags = ReflectionProbeClearFlags.SolidColor;
        p.backgroundColor = Color.black;
    }

    static T AddUdon<T>(GameObject g, string interactText) where T : UdonSharpBehaviour
    {
        T u = g.AddUdonSharpComponent<T>();
        VRC.Udon.UdonBehaviour backing = UdonSharpEditorUtility.GetBackingUdonBehaviour(u);
        backing.interactText = interactText;
        backing.proximity = 2.5f;
        EditorUtility.SetDirty(backing);
        return u;
    }

    static void PlaceSeats(Layout data)
    {
        Transform root = New("Seats", null, Vector3.zero, 0).transform;
        for (int i = 0; i < data.seats.Length; i++)
        {
            GameObject g = New("Seat_" + (i + 1).ToString("00"), root, data.seats[i].pos, data.seats[i].yaw);
            BoxCollider box = g.AddComponent<BoxCollider>();
            box.isTrigger = true;
            box.size = new Vector3(.6f, .22f, .6f);
            box.center = new Vector3(0, .08f, 0);
            Transform exit = New("Exit", g.transform, new Vector3(0, .1f, .35f), 0).transform;
            VRCStation station = g.AddComponent<VRCStation>();
            station.PlayerMobility = VRC.SDKBase.VRCStation.Mobility.Immobilize;
            station.canUseStationFromStation = true;
            station.stationEnterPlayerLocation = g.transform;
            station.stationExitPlayerLocation = exit;
            AddUdon<ChillSeat>(g, "座る");
        }
    }

    static void PlaceSlots(Layout data)
    {
        GameObject existing = SceneManager.GetActiveScene().GetRootGameObjects().FirstOrDefault(g => g.name == SlotsRoot);
        Transform root = existing != null ? existing.transform : New(SlotsRoot, null, Vector3.zero, 0).transform;
        RemoveOldGuides(root);
        for (int i = 0; i < data.slots.Length; i++)
        {
            string name = "Slot_" + (i + 1).ToString("00");
            Transform old = root.Find(name);
            if (old != null)                    // 更新時: 中の筐体ごと新しい位置へ動かす
            {
                old.localPosition = data.slots[i].pos;
                old.localRotation = Quaternion.Euler(0, data.slots[i].yaw, 0);
                continue;
            }
            New(name, root, data.slots[i].pos, data.slots[i].yaw);     // 目印のない空のオブジェクト
        }
    }

    /// <summary>旧版の水色の箱を消す。自分で中に何か入れてある場合は触らない。</summary>
    static int RemoveOldGuides(Transform root)
    {
        List<Transform> guides = root.Cast<Transform>().Select(s => s.Find(GuideName))
            .Where(g => g != null && g.Cast<Transform>().All(c => c.name == "Box" && c.childCount == 0)).ToList();
        foreach (Transform g in guides) Undo.DestroyObjectImmediate(g.gameObject);
        return guides.Count;
    }

    static GameObject PlaceRain(Layout data)
    {
        GameObject root = New("Rain", null, Vector3.zero, 0);
        Vector3 at = new Vector3(data.roomMin.x - 5.5f, 8f, 0);

        ParticleSystem ps = New("Rain Particles", root.transform, at, 0).AddComponent<ParticleSystem>();
        ParticleSystem.MainModule main = ps.main;
        main.loop = true; main.prewarm = true;
        main.startLifetime = 1.1f; main.startSpeed = 0; main.startSize = .012f;
        main.startColor = new Color(.62f, .74f, 1f, .28f);
        main.maxParticles = 900;
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        ParticleSystem.EmissionModule emission = ps.emission; emission.rateOverTime = 700;
        ParticleSystem.ShapeModule shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Box; shape.scale = new Vector3(9f, .1f, 26f);
        ParticleSystem.VelocityOverLifetimeModule vel = ps.velocityOverLifetime;
        vel.enabled = true; vel.space = ParticleSystemSimulationSpace.World;
        vel.x = 0; vel.y = -13f; vel.z = 1.1f;
        ParticleSystemRenderer r = ps.GetComponent<ParticleSystemRenderer>();
        r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = .035f; r.lengthScale = 1;
        Material mat = SaveMaterial("RainDrop", Shader.Find("Sprites/Default"));
        r.sharedMaterial = mat;

        GameObject sound = New("Rain Sound", root.transform, new Vector3(data.roomMin.x, 1.7f, 0), 0);
        AudioSource src = sound.AddComponent<AudioSource>();
        src.clip = AssetDatabase.LoadAssetAtPath<AudioClip>(Root + "/Audio/RainLoop.ogg");
        src.loop = true; src.playOnAwake = true; src.volume = .22f;
        src.spatialBlend = .6f; src.minDistance = 4; src.maxDistance = 25; src.rolloffMode = AudioRolloffMode.Linear;
        VRCSpatialAudioSource spatial = sound.AddComponent<VRCSpatialAudioSource>();
        spatial.EnableSpatialization = false;    // VRChat の自動音量ブーストを避ける
        spatial.Gain = 0;
        return sound;
    }

    static GameObject PlaceMirror(Layout data)
    {
        GameObject g = GameObject.CreatePrimitive(PrimitiveType.Quad);
        g.name = "Mirror (最初はオフ)";
        UnityEngine.Object.DestroyImmediate(g.GetComponent<Collider>());
        g.transform.position = data.mirror.pos + new Vector3(0, 0, .005f);
        g.transform.rotation = Quaternion.Euler(0, data.mirror.yaw, 0);
        g.transform.localScale = new Vector3(data.mirror.width, data.mirror.height, 1);
        Shader shader = Shader.Find("FX/MirrorReflection");
        if (shader == null) Debug.LogError("[ChillArcade] 鏡のシェーダー FX/MirrorReflection が見つかりません。VRChat SDK を確認してください。");
        else g.GetComponent<MeshRenderer>().sharedMaterial = SaveMaterial("Mirror", shader);
        VRCMirrorReflection mirror = g.AddComponent<VRCMirrorReflection>();
        // UI・自分のローカル体・メニューは映さない
        mirror.m_ReflectLayers = ~((1 << 4) | (1 << 5) | (1 << 10) | (1 << 12) | (1 << 19));
        mirror.m_DisablePixelLights = true;
        g.SetActive(false);
        return g;
    }

    static Camera PlaceWorldDescriptor(Layout data)
    {
        string prefabPath = AssetDatabase.FindAssets("VRCWorld t:Prefab").Select(AssetDatabase.GUIDToAssetPath)
            .FirstOrDefault(p => p.StartsWith("Packages/com.vrchat.worlds/") && p.EndsWith("/VRCWorld.prefab"));
        GameObject world = prefabPath != null
            ? (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath))
            : new GameObject("VRCWorld");
        VRCSceneDescriptor desc = world.GetComponent<VRCSceneDescriptor>();
        if (desc == null) desc = world.AddComponent<VRCSceneDescriptor>();
        if (world.GetComponent<VRC.Core.PipelineManager>() == null) world.AddComponent<VRC.Core.PipelineManager>();

        GameObject spawn = New("Spawn", null, data.spawn.pos, data.spawn.yaw);
        GameObject camObj = New("Reference Camera", null, data.spawn.pos + Vector3.up * 1.6f, data.spawn.yaw);
        camObj.tag = "MainCamera";
        Camera cam = camObj.AddComponent<Camera>();
        cam.farClipPlane = 300;
        cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(.02f, .025f, .05f);
        cam.allowHDR = true;

        desc.spawns = new[] { spawn.transform };
        desc.ReferenceCamera = camObj;
        desc.RespawnHeightY = -10;
        EditorUtility.SetDirty(desc);
        if (prefabPath != null) PrefabUtility.RecordPrefabInstancePropertyModifications(desc);
        return cam;
    }

    /// <summary>光のにじみなどの画面効果と、明るさボタン用の段階(暗め / おやすみ)を返す。</summary>
    static GameObject[] PlacePostProcessing(Camera cam)
    {
#if UNITY_POST_PROCESSING_STACK_V2
        PostProcessResources res = AssetDatabase.FindAssets("PostProcessResources t:PostProcessResources").Select(AssetDatabase.GUIDToAssetPath)
            .Select(AssetDatabase.LoadAssetAtPath<PostProcessResources>).FirstOrDefault(x => x != null);
        PostProcessLayer layer = cam.GetComponent<PostProcessLayer>();
        if (layer == null) layer = cam.gameObject.AddComponent<PostProcessLayer>();
        if (res != null) layer.Init(res);
        layer.volumeTrigger = cam.transform;
        layer.volumeLayer = 1 << PostLayer;

        Transform root = New("Post Processing", null, Vector3.zero, 0).transform;
        Volume(root, "Base", 0, p =>
        {
            Bloom bloom = Setting<Bloom>(p);
            bloom.intensity.Override(1.6f); bloom.threshold.Override(1.05f); bloom.softKnee.Override(.5f);
            ColorGrading grade = Setting<ColorGrading>(p);
            grade.gradingMode.Override(GradingMode.HighDefinitionRange);
            grade.tonemapper.Override(Tonemapper.Neutral);
            grade.postExposure.Override(.25f);
            Vignette vig = Setting<Vignette>(p);
            vig.intensity.Override(.18f); vig.smoothness.Override(.5f);
        });
        GameObject dim = Volume(root, "Dim_暗め", 10, p => Setting<ColorGrading>(p).postExposure.Override(-1.0f));
        GameObject sleep = Volume(root, "Dim_おやすみ", 10, p => Setting<ColorGrading>(p).postExposure.Override(-2.4f));
        dim.SetActive(false);
        sleep.SetActive(false);
        return new[] { dim, sleep };
#else
        return new GameObject[0];
#endif
    }

#if UNITY_POST_PROCESSING_STACK_V2
    static GameObject Volume(Transform root, string name, float priority, Action<PostProcessProfile> fill)
    {
        PostProcessProfile profile = ScriptableObject.CreateInstance<PostProcessProfile>();
        AssetDatabase.CreateAsset(profile, AssetDatabase.GenerateUniqueAssetPath(Generated + "/Post_" + name + ".asset"));
        fill(profile);
        EditorUtility.SetDirty(profile);
        GameObject g = New(name, root, Vector3.zero, 0);
        g.layer = PostLayer;
        PostProcessVolume v = g.AddComponent<PostProcessVolume>();
        v.isGlobal = true; v.priority = priority; v.sharedProfile = profile;
        return g;
    }

    static T Setting<T>(PostProcessProfile profile) where T : PostProcessEffectSettings
    {
        T s = profile.AddSettings<T>();
        s.enabled.Override(true);
        s.name = typeof(T).Name;
        AssetDatabase.AddObjectToAsset(s, profile);
        return s;
    }
#endif

    static void PlacePanels(Layout data, Dictionary<string, Material> mats, GameObject mirror, GameObject rain, GameObject[] dim)
    {
        Transform root = New("Buttons", null, Vector3.zero, 0).transform;
        foreach (Panel p in data.panels)
        {
            if (p.id == "light" && dim.Length == 0) continue;
            GameObject g = GameObject.CreatePrimitive(PrimitiveType.Cube);
            g.transform.SetParent(root, false);
            g.transform.localPosition = p.pos;
            g.transform.localRotation = Quaternion.Euler(0, p.yaw, 0);
            g.transform.localScale = new Vector3(.10f, .10f, .03f);
            g.GetComponent<MeshRenderer>().sharedMaterial = mats[p.id == "mirror" ? "Ceramic" : p.id == "light" ? "Paper" : "FabTeal"];
            if (p.id == "light")
            {
                g.name = "Button_明るさ";
                ChillDimmer u = AddUdon<ChillDimmer>(g, "明るさ: 通常 / 暗め / おやすみ");
                u.dimLevels = dim;
                UdonSharpEditorUtility.CopyProxyToUdon(u);
            }
            else
            {
                bool isMirror = p.id == "mirror";
                g.name = isMirror ? "Button_鏡" : "Button_雨音";
                ChillToggle u = AddUdon<ChillToggle>(g, isMirror ? "鏡 オン / オフ" : "雨音 オン / オフ");
                u.targets = new[] { isMirror ? mirror : rain };
                UdonSharpEditorUtility.CopyProxyToUdon(u);
            }
        }
    }

    static bool PlaceYamaPlayer(Layout data)
    {
        string path = AssetDatabase.GUIDToAssetPath(YamaPlayerGuid);
        GameObject prefab = string.IsNullOrEmpty(path) ? null : AssetDatabase.LoadAssetAtPath<GameObject>(path);
        if (prefab == null)
        {
            path = AssetDatabase.FindAssets("YamaPlayer t:Prefab").Select(AssetDatabase.GUIDToAssetPath)
                .FirstOrDefault(p => p.EndsWith("/YamaPlayer.prefab"));
            prefab = path == null ? null : AssetDatabase.LoadAssetAtPath<GameObject>(path);
        }
        if (prefab == null) return false;
        GameObject g = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
        g.name = YamaPlayerName;
        g.transform.position = data.screen.pos;
        g.transform.rotation = Quaternion.Euler(0, data.screen.yaw, 0);
        g.transform.localScale = Vector3.one * data.screen.scale;
        PrefabUtility.RecordPrefabInstancePropertyModifications(g.transform);
        Undo.RegisterCreatedObjectUndo(g, "YamaPlayer を配置");
        return true;
    }

    static void ConfigureLighting()
    {
        RenderSettings.skybox = null;
        RenderSettings.sun = null;
        RenderSettings.ambientMode = AmbientMode.Flat;
        RenderSettings.ambientLight = new Color(.05f, .055f, .08f);
        RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;   // プローブ外で空が映り込まないように
        RenderSettings.fog = false;

        LightingSettings s = new LightingSettings { name = "ChillArcadeLighting" };
        s.bakedGI = true;
        s.realtimeGI = false;
        s.lightmapper = LightingSettings.Lightmapper.ProgressiveGPU;
        s.lightmapResolution = 32;
        s.lightmapPadding = 4;
        s.lightmapMaxSize = 2048;
        s.directSampleCount = 32;
        s.indirectSampleCount = 512;
        s.environmentSampleCount = 64;
        s.maxBounces = 4;
        s.ao = true;
        s.aoMaxDistance = .6f;
        s.directionalityMode = LightmapsMode.NonDirectional;
        AssetDatabase.CreateAsset(s, AssetDatabase.GenerateUniqueAssetPath(Generated + "/ChillArcadeLighting.lighting"));
        Lightmapping.lightingSettings = s;
    }
}
