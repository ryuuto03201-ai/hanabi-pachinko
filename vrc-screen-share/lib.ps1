# share.ps1 から読み込まれる関数群
$MtxVersion = 'v1.23.0'
$MtxSha256 = '4bd2a2d5347c9644faa1479aacfb6bd7d376870f4b27a60de829ac8d3c5a1534'
$ObsName = 'VRCScreenShare'
$StreamPath = 'vrc'
$RtspPort = 8554; $RtmpPort = 1935; $HlsPort = 8888; $ApiPort = 9997

function Write-Utf8($Path, $Text) {
    # OBSはBOM付きJSONを読めないため、BOMなしで書く
    [IO.File]::WriteAllText($Path, $Text, (New-Object Text.UTF8Encoding($false)))
}

function Read-Settings($Path) {
    $s = @{ Monitor = 'primary'; AudioApps = ''; Width = '1920'; Height = '1080'; Fps = '30'; Bitrate = '6000'; Encoder = 'auto'; ObsPath = '' }
    foreach ($line in [IO.File]::ReadAllLines($Path)) {
        if ($line -match '^\s*([A-Za-z]+)\s*=\s*(.*?)\s*$') {
            if (-not $s.ContainsKey($Matches[1])) { throw "settings.ini に知らない項目があります: $($Matches[1])" }
            $s[$Matches[1]] = $Matches[2]
        }
    }
    foreach ($k in 'Width', 'Height', 'Fps', 'Bitrate') {
        if ($s[$k] -notmatch '^[1-9]\d{0,5}$') { throw "settings.ini の $k は数字で書いてください: $($s[$k])" }
        $s[$k] = [int]$s[$k]
    }
    if ($s.Encoder -notin 'auto', 'nvidia', 'amd', 'cpu') { throw "settings.ini の Encoder が正しくありません: $($s.Encoder)" }
    if ($s.Monitor -notmatch '^(primary|\d+)$') { throw "settings.ini の Monitor が正しくありません: $($s.Monitor)" }
    $s.AudioApps = @($s.AudioApps -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    if ($s.AudioApps -contains 'VRChat.exe') { throw 'AudioApps に VRChat.exe は入れられません(音が反響します)。' }
    $s
}

function Get-MtxConfig($LogFile) {
    $log = $LogFile.Replace('\', '/').Replace("'", "''")
    # 全ポートを127.0.0.1に限定し、LANやインターネットからは届かないようにする
    @"
logLevel: info
logDestinations: [file]
logFile: '$log'
api: true
apiAddress: 127.0.0.1:$ApiPort
rtsp: true
rtspTransports: [tcp]
rtspAddress: 127.0.0.1:$RtspPort
rtmp: true
rtmpAddress: 127.0.0.1:$RtmpPort
hls: true
hlsAddress: 127.0.0.1:$HlsPort
hlsVariant: mpegts
hlsAlwaysRemux: true
webrtc: false
srt: false
moq: false
paths:
  ${StreamPath}:
"@
}

function Resolve-Encoder($Setting, $GpuNames) {
    if ($Setting -ne 'auto') { return $Setting }
    if ($GpuNames -match 'NVIDIA') { return 'nvidia' }
    if ($GpuNames -match 'Radeon|AMD') { return 'amd' }
    'cpu'
}

function Write-ObsProfile($ObsConfigDir, $S, $Encoder) {
    # このツール専用のプロファイル。ふだんのOBS設定には触らない
    $dir = Join-Path $ObsConfigDir "basic/profiles/$ObsName"
    New-Item -ItemType Directory -Force $dir | Out-Null

    # Bフレームなし・キーフレーム1秒: 遅延と再生開始待ちを短くする
    $enc = [ordered]@{ rate_control = 'CBR'; bitrate = $S.Bitrate; keyint_sec = 1; bf = 0; profile = 'high' }
    switch ($Encoder) {
        'nvidia' { $id = 'obs_nvenc_h264_tex'; $enc.preset = 'p4'; $enc.tune = 'll'; $enc.multipass = 'disabled'; $enc.lookahead = $false }
        'amd' { $id = 'h264_texture_amf'; $enc.preset = 'balanced' }
        'cpu' { $id = 'obs_x264'; $enc.preset = 'veryfast'; $enc.tune = 'zerolatency' }
    }
    Write-Utf8 (Join-Path $dir 'streamEncoder.json') ($enc | ConvertTo-Json)
    Write-Utf8 (Join-Path $dir 'service.json') (@{
            type     = 'rtmp_custom'
            settings = @{ server = "rtmp://127.0.0.1:$RtmpPort"; key = $StreamPath; use_auth = $false }
        } | ConvertTo-Json)
    Write-Utf8 (Join-Path $dir 'basic.ini') @"
[General]
Name=$ObsName

[Output]
Mode=Advanced
DelayEnable=false
Reconnect=true
RetryDelay=2

[AdvOut]
ApplyServiceSettings=false
Encoder=$id
AudioEncoder=ffmpeg_aac
TrackIndex=1
Track1Bitrate=160

[Video]
BaseCX=$($S.Width)
BaseCY=$($S.Height)
OutputCX=$($S.Width)
OutputCY=$($S.Height)
FPSType=1
FPSInt=$($S.Fps)
ColorFormat=NV12
ColorSpace=709
ColorRange=Partial

[Audio]
SampleRate=48000
ChannelSetup=Stereo
"@
}

function Write-ObsScene($ObsConfigDir, $S, $MonitorId, $StampFile) {
    # 手で調整した内容を消さないよう、関係する設定が変わったときだけ作り直す
    $dir = Join-Path $ObsConfigDir 'basic/scenes'
    $file = Join-Path $dir "$ObsName.json"
    $stamp = "$($S.Monitor)|$($S.Width)x$($S.Height)|$($S.AudioApps -join ',')"
    if ((Test-Path $file) -and (Test-Path $StampFile) -and ([IO.File]::ReadAllText($StampFile) -eq $stamp)) { return $false }
    New-Item -ItemType Directory -Force $dir | Out-Null
    if (Test-Path $file) { Copy-Item $file "$file.old" -Force }

    $screenId = [guid]::NewGuid().ToString()
    $sources = @(@{
            name = '画面'; uuid = $screenId; id = 'monitor_capture'; versioned_id = 'monitor_capture'
            enabled = $true; settings = @{ monitor_id = $MonitorId; method = 0; capture_cursor = $true }
        })
    $bounds = @{ x = [double]$S.Width; y = [double]$S.Height }
    $items = @(@{
            name = '画面'; source_uuid = $screenId; id = 1; visible = $true; locked = $true
            pos = @{ x = 0.0; y = 0.0 }; scale = @{ x = 1.0; y = 1.0 }; rot = 0.0; align = 5
            bounds_type = 2; bounds_align = 0; bounds = $bounds
        })
    foreach ($app in $S.AudioApps) {
        $u = [guid]::NewGuid().ToString()
        # window は "タイトル:クラス:実行ファイル"。priority=2 で実行ファイル名だけを照合する
        $sources += @{
            name = "音声: $app"; uuid = $u; id = 'wasapi_process_output_capture'; versioned_id = 'wasapi_process_output_capture'
            enabled = $true; mixers = 255; volume = 1.0; settings = @{ window = "::$app"; priority = 2 }
        }
        $items += @{ name = "音声: $app"; source_uuid = $u; id = $items.Count + 1; visible = $true }
    }
    $sources += @{
        name = 'VRC'; uuid = [guid]::NewGuid().ToString(); id = 'scene'; versioned_id = 'scene'; enabled = $true
        settings = @{ id_counter = $items.Count; custom_size = $false; items = $items }
    }
    # DesktopAudioDevice / AuxAudioDevice を書かないので、PC全体の音とマイクは入らない
    Write-Utf8 $file (@{
            name = $ObsName; current_scene = 'VRC'; current_program_scene = 'VRC'
            scene_order = @(@{ name = 'VRC' }); sources = $sources; groups = @(); transitions = @()
        } | ConvertTo-Json -Depth 20)
    Write-Utf8 $StampFile $stamp
    $true
}

function Get-StreamState {
    # 戻り値: Live(OBSから受信中) と Viewers(再生中のプレイヤー数)
    $wc = New-Object Net.WebClient
    $wc.Proxy = $null
    try {
        $p = $wc.DownloadString("http://127.0.0.1:$ApiPort/v3/paths/get/$StreamPath") | ConvertFrom-Json
        @{ Live = [bool]$p.ready; Viewers = @($p.readers | Where-Object { $_.type -like 'rtsp*' }).Count }
    } catch { @{ Live = $false; Viewers = 0 } } finally { $wc.Dispose() }
}

function Test-PortFree($Port) {
    $l = New-Object Net.Sockets.TcpListener([Net.IPAddress]::Loopback, $Port)
    try { $l.Start(); $true } catch { $false } finally { $l.Stop() }
}
