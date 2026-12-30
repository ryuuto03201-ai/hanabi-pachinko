#!/bin/bash
# 借りたサーバー(Ubuntu / Debian)を、VRC画面共有の中継サーバーにする。 使い方: sudo bash server-setup.sh
set -euo pipefail
VER=v1.23.0
case "$(uname -m)" in
  x86_64)  ARCH=amd64; SHA=cd82c51ba450f2a495a54e3a2780c63cfe06fc2686ef453171b71759f1c30bbc ;;
  aarch64) ARCH=arm64; SHA=012019f4a4b63f3b6a0fded157ec849b0731e16a650e074ce0111f6769dbb8ef ;;
  *) echo "対応していないCPUです: $(uname -m)"; exit 1 ;;
esac
[ "$(id -u)" = 0 ] || { echo "sudo を付けて実行してください"; exit 1; }

DIR=/opt/vrc-relay
mkdir -p "$DIR"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
curl -fsSL -o "$TMP/m.tgz" "https://github.com/bluenviron/mediamtx/releases/download/$VER/mediamtx_${VER}_linux_$ARCH.tar.gz"
echo "$SHA  $TMP/m.tgz" | sha256sum -c --quiet
tar xzf "$TMP/m.tgz" -C "$TMP" mediamtx
install -m 755 "$TMP/mediamtx" "$DIR/mediamtx"

# 送信できるのはパスワードを知る自分だけ。視聴は推測できないURLを知っている人だけ
[ -s "$DIR/password" ] || (umask 077; od -An -N16 -tx1 /dev/urandom | tr -d ' \n' > "$DIR/password")
PASS=$(cat "$DIR/password")
id vrcrelay >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin vrcrelay
cat > "$DIR/mediamtx.yml" <<YML
logLevel: info
api: false
authMethod: internal
authInternalUsers:
  - user: obs
    pass: "$PASS"
    permissions:
      - action: publish
  - user: any
    permissions:
      - action: read
rtsp: true
rtspTransports: [tcp]
rtspAddress: :8554
rtmp: true
rtmpAddress: :1935
hls: false
webrtc: false
srt: false
moq: false
paths:
  all_others:
YML
chown root:vrcrelay "$DIR/mediamtx.yml"; chmod 640 "$DIR/mediamtx.yml"

cat > /etc/systemd/system/vrc-relay.service <<UNIT
[Unit]
Description=VRC screen share relay
After=network-online.target
Wants=network-online.target
[Service]
User=vrcrelay
ExecStart=$DIR/mediamtx $DIR/mediamtx.yml
Restart=always
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable vrc-relay
systemctl restart vrc-relay
if command -v ufw >/dev/null && ufw status | grep -q '^Status: active'; then ufw allow 1935/tcp; ufw allow 8554/tcp; fi

echo
echo "完了しました。PCの vrc-screen-share フォルダに server.ini を作り、次の2行を書いてください:"
echo
echo "Server=このサーバーのIPアドレス"
echo "PublishPassword=$PASS"
echo
echo "サーバー会社の管理画面で、TCPの 1935 と 8554 番ポートも開けてください。"
