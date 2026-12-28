#!/usr/bin/env python3
"""Unity なしで .unitypackage を作り、Unity 本体の書き出しと同じ構造かを検査する。標準ライブラリのみ。

  python3 unitypackage.py pack  <…/Assets/フォルダ> [-o 出力.unitypackage] [--zip 予備.zip]
  python3 unitypackage.py check <ファイル.unitypackage>

pack は最後に必ず check を行い、問題があればファイルを残さず終了コード 1 で終わる。
.meta がない、または中身が空同然の素材には設定を補う。完成している .meta には触らない。
GUID は .meta に書き込むので、.meta もコミットすること(作り直しても参照が切れない)。"""
import argparse, collections, gzip, io, os, re, sys, tarfile, time, uuid, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TAIL = '  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
EXT = '  externalObjects: {}\n'
TEXT = {'.txt', '.json', '.md', '.xml', '.csv', '.html', '.bytes', '.yaml'}
IMAGE = {'.png', '.jpg', '.jpeg', '.tga', '.psd', '.tif', '.tiff', '.bmp', '.exr', '.hdr'}
AUDIO = {'.ogg', '.wav', '.mp3', '.aif', '.aiff'}
NATIVE = {'.mat': 2100000, '.anim': 7400000, '.controller': 9100000, '.asset': 11400000, '.lighting': 4890085278179872738}
YAML_ASSET = set(NATIVE) | {'.prefab', '.unity', '.overrideController', '.mask'}


def template(name):
    with open(os.path.join(HERE, 'meta', name + '.txt'), encoding='utf-8') as f:
        return f.read()


def png_has_alpha(path):
    with open(path, 'rb') as f:
        head = f.read(26)
    return head[:8] == b'\x89PNG\r\n\x1a\n' and head[25] in (4, 6)


def importer(path):
    """素材の種類に合ったインポート設定。知らない種類は推測せず止める。"""
    if os.path.isdir(path):
        return 'folderAsset: yes\nDefaultImporter:\n' + EXT + TAIL
    stem, ext = os.path.splitext(os.path.basename(path))
    e = ext.lower()
    if e == '.cs':
        return 'MonoImporter:\n' + EXT + '  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {instanceID: 0}\n' + TAIL
    if e in TEXT:
        return 'TextScriptImporter:\n' + EXT + TAIL
    if e == '.asmdef':
        return 'AssemblyDefinitionImporter:\n' + EXT + TAIL
    if e == '.shader':
        return 'ShaderImporter:\n' + EXT + '  defaultTextures: []\n  nonModifiableTextures: []\n  preprocessorOverride: 0\n' + TAIL
    if e in ('.cginc', '.hlsl'):
        return 'ShaderIncludeImporter:\n' + EXT + TAIL
    if e == '.prefab':
        return 'PrefabImporter:\n' + EXT + TAIL
    if e == '.unity':
        return 'DefaultImporter:\n' + EXT + TAIL
    if e in NATIVE:
        return 'NativeFormatImporter:\n' + EXT + '  mainObjectFileID: %d\n' % NATIVE[e] + TAIL
    if e in AUDIO:
        return ('AudioImporter:\n' + EXT + '  serializedVersion: 7\n  defaultSettings:\n    serializedVersion: 2\n    loadType: 1\n'
                '    sampleRateSetting: 0\n    sampleRateOverride: 44100\n    compressionFormat: 1\n    quality: 0.7\n    conversionMode: 0\n'
                '    preloadAudioData: 1\n  platformSettingOverrides: {}\n  forceToMono: 0\n  normalize: 1\n  loadInBackground: 0\n'
                '  ambisonic: 0\n  3D: 1\n' + TAIL)
    if e in ('.fbx', '.obj'):
        return template('model')
    if e in IMAGE:
        normal = re.search(r'(_n|_nrm|_normal|_normalmap)$', stem.lower()) is not None
        return (template('texture').replace('@ALPHA@', '1' if png_has_alpha(path) else '0')
                .replace('@TYPE@', '1' if normal else '0').replace('@SRGB@', '0' if normal else '1'))
    sys.exit('エラー: %s の設定を作れません。Unity が作った .meta を隣に置いてください。' % path)


def parse_meta(text):
    guid = re.search(r'(?m)^guid: ([0-9a-f]{32})\s*$', text)
    kind = re.search(r'(?m)^(\w+Importer):\s*$', text)
    return guid and guid[1], kind and kind[1]


def ensure_meta(path):
    meta, guid = path + '.meta', None
    if os.path.exists(meta):
        with open(meta, encoding='utf-8') as f:
            text = f.read()
        guid, kind = parse_meta(text)
        if guid and kind:
            return guid, text
    text = 'fileFormatVersion: 2\nguid: %s\n' % (guid or uuid.uuid4().hex) + importer(path)
    with open(meta, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('設定を補完:', meta)
    return parse_meta(text)[0], text


def collect(folder):
    """(GUID, Assets/… のパス, .meta の内容, 実ファイル) の一覧。"""
    folder = os.path.abspath(folder)
    parts = folder.split(os.sep)
    if not os.path.isdir(folder) or 'Assets' not in parts[:-1]:
        sys.exit('エラー: 「…/Assets/フォルダ名」の形で、存在するフォルダを指定してください: ' + folder)
    base = os.sep.join(parts[:len(parts) - 1 - parts[::-1].index('Assets')]) or os.sep
    out = []
    for d, dirs, files in os.walk(folder):
        dirs[:] = sorted(x for x in dirs if not x.startswith('.') and not x.endswith('~'))
        for p in [d] + [os.path.join(d, f) for f in sorted(files) if not f.startswith('.') and not f.endswith(('.meta', '~', '.tmp'))]:
            guid, text = ensure_meta(p)
            out.append((guid, os.path.relpath(p, base).replace(os.sep, '/'), text, None if os.path.isdir(p) else p))
    return out


def pack(folder, output, zip_path):
    entries, now, buf = collect(folder), int(time.time()), io.BytesIO()
    # 並びは Unity 本体の書き出しに合わせる: GUID のフォルダ → asset → asset.meta → pathname
    with tarfile.open(fileobj=buf, mode='w', format=tarfile.USTAR_FORMAT) as tar:
        def put(name, data=None):
            info = tarfile.TarInfo(name)
            info.mtime, info.mode = now, 0o777
            if data is None:
                info.type = tarfile.DIRTYPE
                tar.addfile(info)
            else:
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))
        for guid, rel, meta, src in sorted(entries, key=lambda x: x[0]):
            put(guid)
            if src:
                with open(src, 'rb') as f:
                    put(guid + '/asset', f.read())
            put(guid + '/asset.meta', meta.encode('utf-8'))
            put(guid + '/pathname', rel.encode('utf-8'))
    tmp = output + '.tmp'
    with open(tmp, 'wb') as f, gzip.GzipFile('archtemp.tar', 'wb', 9, f, now) as z:
        z.write(buf.getvalue())
    if not check(tmp):
        os.remove(tmp)
        return False
    os.replace(tmp, output)
    print('作成:', output)
    if zip_path:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:   # Assets に直接コピーする予備
            for _, rel, meta, src in entries:
                rel = rel[len('Assets/'):]
                if src:
                    z.write(src, rel)
                z.writestr(rel + '.meta', meta)
        print('作成:', zip_path)
    return True


def check(path):
    errors, warnings = [], []
    try:
        with open(path, 'rb') as f:
            raw = f.read()
        data = gzip.decompress(raw)
        tar = tarfile.open(fileobj=io.BytesIO(data))
        members = tar.getmembers()
    except (OSError, EOFError, tarfile.TarError) as e:
        print('NG 開けません:', e)
        return False
    if not raw[10:].startswith(b'archtemp.tar\0'):
        warnings.append('gzip の内部名が archtemp.tar ではない(読み込みに影響しない場合もある)')
    if data[257:262] != b'ustar':
        errors.append('tar が ustar 形式ではない')
    groups, folders, names_in_tar = collections.OrderedDict(), set(), {}
    for m in members:
        name = m.name[2:] if m.name.startswith('./') else m.name    # 「./」付きで書き出された公式パッケージもある
        if name in ('', '.'):
            continue
        names_in_tar[name] = m
        top, _, rest = name.partition('/')
        if not re.fullmatch('[0-9a-f]{32}', top):
            errors.append('GUID 以外の項目がある: ' + m.name)
            continue
        if m.isdir():
            if top in folders:
                errors.append('GUID が重複している: ' + top)
            folders.add(top)
            groups.setdefault(top, [])
        else:
            groups.setdefault(top, []).append(rest)
    for top in groups:      # 並び順は公式パッケージでもまちまちなので問わない
        if top not in folders:
            errors.append('フォルダ項目がない: ' + top)
    read = lambda n: tar.extractfile(names_in_tar[n]).read()
    paths, refs = {}, {}
    for guid, names in groups.items():
        body = sorted(n for n in names if n not in ('preview.png', '.icon.png'))
        if body not in (['asset', 'asset.meta', 'pathname'], ['asset.meta', 'pathname']):
            errors.append('%s の構成が違う: %s' % (guid, names))
        if 'pathname' not in names or 'asset.meta' not in names:
            continue
        p = read(guid + '/pathname').decode('utf-8').split('\n')[0]
        if not p.startswith(('Assets/', 'Packages/')) or '\\' in p or '..' in p.split('/') or re.search(r'[<>:"|?*]', p):
            errors.append('パスが不正: ' + p)
        if p.lower() in paths:
            errors.append('同じパスが2つある: ' + p)
        paths[p.lower()] = guid
        meta = read(guid + '/asset.meta').decode('utf-8')
        mg, kind = parse_meta(meta)
        if mg != guid:
            errors.append('.meta の GUID が一致しない: ' + p)
        if not kind:
            errors.append('.meta にインポート設定がない: ' + p)
        if '@' in ''.join(re.findall(r'(?m)^\s*\w+: (@\w+@)', meta)):
            errors.append('.meta の雛形が埋まっていない: ' + p)
        if ('asset' not in names) != ('folderAsset: yes' in meta):
            errors.append('フォルダなのかファイルなのかが .meta と合わない: ' + p)
        if 'asset' in names and os.path.splitext(p)[1] in YAML_ASSET:
            text = read(guid + '/asset').decode('utf-8', 'ignore')
            refs[p] = set(re.findall(r'guid: ([0-9a-f]{32})', text))
    if not groups:
        errors.append('中身が空')
    for p, used in refs.items():
        for g in sorted(used - set(groups)):
            if not g.startswith('0000000000000000'):
                warnings.append('%s が参照する %s は同梱されていない(SDK や別パッケージのものなら問題なし)' % (p, g))
    for w in warnings:
        print('注意', w)
    for e in errors[:20]:
        print('NG', e)
    if len(errors) > 20:
        print('NG ほか %d 件' % (len(errors) - 20))
    if not errors:
        print('OK 構造は正常です(%d 項目)' % len(groups))
    return not errors


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('pack'); a.add_argument('folder'); a.add_argument('-o', '--output'); a.add_argument('--zip')
    a = sub.add_parser('check'); a.add_argument('file')
    o = ap.parse_args()
    if o.cmd == 'check':
        sys.exit(0 if check(o.file) else 1)
    sys.exit(0 if pack(o.folder, o.output or os.path.basename(os.path.normpath(o.folder)) + '.unitypackage', o.zip) else 1)
