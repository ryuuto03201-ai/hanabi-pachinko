# ChillArcade(VRChat ワールド)

雨の夜、高層階の一室。サンクンリビングの大画面と、筐体を並べるゲームコーナーがある、チルなワールドです。

![入口から](preview/spawn.jpg)
![リビング](preview/lounge.jpg)

「3. 更新」メニューと拡張後の間取りは、Unity 上では未検証です(コンパイル確認のみ)。エラーが出たら Console の赤い文字を確認してください。

画像は Blender でのレンダリングです。Unity / VRChat 上の明るさや色味は多少変わります。筐体は含まれないので、好きなものを置いてください。

## 作り方

1. VCC(VRChat Creator Companion)で **World プロジェクト**(Unity 2022.3)を新規作成
2. VCC に <https://vpm.kwxxw.net/index.json> をリポジトリとして追加し、Manage Project で **YamaPlayer** を追加
3. プロジェクトを開き、Package Manager(Unity Registry)に **Post Processing** がなければインストール
4. `ChillArcade.unitypackage` をダブルクリックして Import
   - 開けない・反応しないときは、Unity の Assets > Import Package > Custom Package… から選ぶ
   - それでもだめなら `ChillArcade_manual.zip` を展開し、中の `ChillArcade` フォルダと `ChillArcade.meta` を、プロジェクトの `Assets` フォルダへエクスプローラーでコピーする(中身は同じ)
5. Unity 上部メニュー **ChillArcade > 1. ワールドを作成**
   - 部屋・ライト・YamaPlayer・鏡・椅子・雨・スポーン地点まで自動で配置されます
6. 筐体を並べる(下記)
7. **ChillArcade > 2. ライトを焼き込む**。終わるまでは真っ暗に近い見た目です
8. VRChat SDK の Control Panel からアップロード(レイヤー設定の警告が出たら Setup Layers などのボタンで直す)

「1. ワールドを作成」をやり直しても、既存のシーンは上書きせず別名で保存します。

## 前の版から更新する

1. 筐体を並べたシーンを開いたまま、新しい `ChillArcade.unitypackage` をインポート
2. **ChillArcade > 3. 筐体を残したまま最新版に更新** を押す(先に `_backup` 付きの控えが保存されます)
3. ライトを焼き込み直す

スロットに入れた筐体は、同じ番号のスロットごと新しい位置へ移ります。スロットの外に自分で置いたものは動きません。

![ゲームコーナー](preview/arcade.jpg)

## 筐体の置き方

ゲームコーナーに **31 台ぶんのスロット**があります(東の壁 5、北の壁 10、南の壁 6、中央の島 10)。使わないスロットは空のままで構いません。1 台ぶんは幅 1.2m × 奥行 1.1m × 高さ 2.1m です。

- 筐体を選んで **ChillArcade > 選択した筐体を空きスロットに並べる** を押すと、空いているスロットに順に入ります(複数選択可)
- スロットは見た目のない空のオブジェクトです。Hierarchy の `MachineSlots` の中にあり、青い矢印(Z)の向きが正面です
- 旧版の水色の箱が残っているシーンでは、**ChillArcade > 仮の筐体(水色の箱)を消す** を押してください(焼き込み直しは不要)
- 逆向きに置かれたら、筐体の Rotation Y を 180 に
- 動かない筐体は Static にしてから焼き込むと影がなじみます。ギミックで動く部分は Static にしないでください
- スロットは自由に動かして構いません

## ワールドの中身

| 場所 | 内容 |
|---|---|
| リビング | YamaPlayer(約 4.5m × 2.6m)、座れるソファ 8 席 |
| ゲームコーナー | 筐体スロット 31、スツール 3 とベンチ 2 席、自動販売機(飾り)2 |
| 窓辺 | ビーズソファ 2、窓際ベンチ 1、夜景と雨 |
| 南側 | 鏡(最初はオフ)、カウンター、本棚 |
| ボタン | 鏡 / 明るさ 3 段階 / 雨音。どれも押した本人にだけ反映 |

当たり判定は床・壁・仕切りと、ソファ・ベンチ・テーブル・カウンター・自動販売機などの大きな家具だけに付けています。植木鉢・画面・小物はすり抜けます。

PC 向けです。Quest 対応には、マテリアルをモバイル用シェーダーに変えるなどの作業が別途必要です。

## モデルを変更したいとき

`source/build.py` が部屋の形・色・ライトの元データです(`pip install bpy numpy scipy pillow` と ffmpeg が必要)。

```
python3 source/textures.py   # テクスチャと雨音
python3 source/build.py      # FBX と layout.json
python3 ../.claude/skills/unity-package/zfight_check.py Assets/ChillArcade/Models/ChillArcadeRoom.fbx --ignore Collision
python3 ../.claude/skills/unity-package/unitypackage.py pack Assets/ChillArcade -o ChillArcade.unitypackage --zip ChillArcade_manual.zip
```

モデル・テクスチャ・雨音はすべてこのスクリプトで生成したもので、外部素材は含みません。YamaPlayer は同梱していません。
