# PCの画面をVRChatの動画プレイヤーに映す
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
. (Join-Path $PSScriptRoot 'lib.ps1')

$bin = Join-Path $PSScriptRoot 'bin'
$run = Join-Path $PSScriptRoot 'run'
$mtxExe = Join-Path $bin "$MtxVersion\mediamtx.exe"
$mtx = $null

function Install-Mtx {
    if (Test-Path $mtxExe) { return }
    Write-Host "中継サーバー(MediaMTX $MtxVersion)をダウンロードしています..."
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    $zip = Join-Path $bin 'mediamtx.zip'
    Invoke-WebRequest -UseBasicParsing -OutFile $zip "https://github.com/bluenviron/mediamtx/releases/download/$MtxVersion/mediamtx_${MtxVersion}_windows_amd64.zip"
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne $MtxSha256) {
        Remove-Item $zip
        throw 'ダウンロードしたファイルが正規のものと一致しません。もう一度起動してください。'
    }
    Expand-Archive $zip (Split-Path $mtxExe) -Force
    Remove-Item $zip
}

function Find-Obs($Setting) {
    $c = @($Setting)
    $reg = Get-ItemProperty 'HKLM:\SOFTWARE\OBS Studio' -ErrorAction SilentlyContinue
    if ($reg) { $c += "$($reg.'(default)')\bin\64bit\obs64.exe" }
    $c += "$env:ProgramFiles\obs-studio\bin\64bit\obs64.exe"
    $c += "${env:ProgramFiles(x86)}\Steam\steamapps\common\OBS Studio\bin\64bit\obs64.exe"
    $found = $c | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
    if (-not $found) { throw "OBS Studio が見つかりません。https://obsproject.com/ja から入れるか、settings.ini の ObsPath に場所を書いてください。" }
    $major = (Get-Item $found).VersionInfo.FileMajorPart
    if ($major -gt 0 -and $major -lt 31) { throw 'OBS Studio が古いため、31以降に更新してください。' }
    $found
}

function Get-MonitorId($Setting) {
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Disp {
  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
  struct DD { public int cb;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string Name;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 128)] public string Str;
    public int Flags;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 128)] public string Id;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 128)] public string Key; }
  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  static extern bool EnumDisplayDevicesW(string dev, uint n, ref DD d, uint flags);
  public static string Id(string dev) {
    var d = new DD(); d.cb = Marshal.SizeOf(typeof(DD));
    return EnumDisplayDevicesW(dev, 0, ref d, 1) ? d.Id : dev; }
}
'@
    $all = @([Windows.Forms.Screen]::AllScreens | Sort-Object { $_.Bounds.X }, { $_.Bounds.Y })
    $pick = $null
    Write-Host '画面一覧(左から順):'
    for ($i = 0; $i -lt $all.Count; $i++) {
        $hit = if ($Setting -eq 'primary') { $all[$i].Primary } else { [int]$Setting -eq $i + 1 }
        if ($hit) { $pick = $all[$i] }
        $mark = if ($hit) { '→' } else { '  ' }
        $main = if ($all[$i].Primary) { ' (メイン)' } else { '' }
        Write-Host "  $mark $($i + 1): $($all[$i].Bounds.Width)x$($all[$i].Bounds.Height)$main"
    }
    if (-not $pick) { throw "settings.ini の Monitor=$Setting に当たる画面がありません。" }
    [Disp]::Id($pick.DeviceName)
}

function Start-LocalRelay {
    Install-Mtx
    # 前回の強制終了などで残った、このツール自身の中継サーバーだけを止める
    Get-Process mediamtx -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $mtxExe } | ForEach-Object { $_ | Stop-Process -Force; $_.WaitForExit() }
    foreach ($p in $RtspPort, $RtmpPort, $HlsPort, $ApiPort) {
        if (-not (Test-PortFree $p)) { throw "ポート $p を別のソフトが使っています。そのソフトを終了してください。" }
    }
    $yml = Join-Path $run 'mediamtx.yml'
    Write-Utf8 $yml (Get-MtxConfig (Join-Path $run 'mediamtx.log'))
    $script:mtx = Start-Process $mtxExe "`"$yml`"" -NoNewWindow -PassThru
    for ($i = 0; (Test-PortFree $RtmpPort) -and $i -lt 50; $i++) {
        if ($mtx.HasExited) { break }
        Start-Sleep -Milliseconds 200
    }
    if ($mtx.HasExited) { throw '中継サーバーを起動できませんでした。run\mediamtx.log を確認してください。' }
}

try {
    New-Item -ItemType Directory -Force $bin, $run | Out-Null
    $s = Read-Settings (Join-Path $PSScriptRoot 'settings.ini') (Join-Path $PSScriptRoot 'server.ini')
    $target = Get-Target $s (Get-StreamKey (Join-Path $run 'key.txt'))
    $obsExe = Find-Obs $s.ObsPath
    $obsConfig = Join-Path $env:APPDATA 'obs-studio'
    if (-not (Test-Path (Join-Path $obsConfig 'global.ini'))) { throw 'OBSを一度ふつうに起動し、初期設定の画面を閉じてから、OBSを終了してもう一度起動してください。' }
    if (Get-Process obs64 -ErrorAction SilentlyContinue) { throw 'OBSがすでに起動しています。OBSを終了してから、もう一度起動してください。' }

    if ($s.Share -eq 'local') { Start-LocalRelay }

    $encoder = Resolve-Encoder $s.Encoder @(Get-CimInstance Win32_VideoController | ForEach-Object { $_.Name })
    $monitorId = Get-MonitorId $s.Monitor
    Write-ObsProfile $obsConfig $s $encoder $target
    [void](Write-ObsScene $obsConfig $s $monitorId (Join-Path $run 'scene.txt'))

    $obs = Start-Process $obsExe "--profile $ObsName --collection $ObsName --startstreaming" -WorkingDirectory (Split-Path $obsExe) -PassThru

    try { Set-Clipboard $target.Url } catch { }
    Write-Host ''
    Write-Host 'VRChatの動画プレイヤーに入れるURL(コピー済み):'
    Write-Host "  $($target.Url)" -ForegroundColor Cyan
    if ($s.Share -eq 'local') {
        Write-Host '映らないときの予備(遅延は大きめ):'
        Write-Host "  $($target.Alt)"
        Write-Host '見えるのは自分だけです。'
    } else {
        Write-Host 'Quest単体の人向け(映らない場合もあります):'
        Write-Host "  $($target.Alt)"
        Write-Host '画面と音は外部のサーバーに送られ、URLを知っている人なら誰でも見られます。' -ForegroundColor Yellow
    }
    Write-Host "中継: $($s.Share)  /  $($s.Bitrate)kbps  /  変換: $encoder  /  終わるときはOBSを閉じてください。"
    Write-Host ''

    $last = ''
    while (-not $obs.HasExited) {
        if ($s.Share -eq 'local') {
            if ($mtx.HasExited) { throw '中継サーバーが止まりました。run\mediamtx.log を確認してください。' }
            $st = Get-StreamState
            $live = $st.Live
        } else {
            $st = @{ Viewers = 0 }
            $live = [bool](Get-NetTCPConnection -OwningProcess $obs.Id -RemotePort $RtmpPort -State Established -ErrorAction SilentlyContinue)
        }
        $now = if (-not $live) { 'OBSの配信開始を待っています' } elseif ($st.Viewers) { "再生中(プレイヤー $($st.Viewers) 個)" } else { '配信中。VRChatでURLを入れてください' }
        if ($now -ne $last) { Write-Host "[$(Get-Date -Format HH:mm:ss)] $now"; $last = $now }
        Start-Sleep -Seconds 1
    }
    Write-Host 'OBSが閉じられたので終了しました。'
} catch {
    Write-Host ''
    Write-Host "エラー: $($_.Exception.Message)" -ForegroundColor Red
} finally {
    if ($mtx -and -not $mtx.HasExited) { $mtx.Kill() }
}
