"""Local v6.1 → 6.2 upgrade. Extract the update outside the repository."""
from pathlib import Path
import argparse
import hashlib
import re
import ast
import os
import tempfile

HERE = Path(__file__).resolve().parent
OLD_DRAW = 'b4d572afee4d4a65a9f71b709dbf6e5bc38ad4e585c5aeb8da42c05e79107004'
# Paths are fixed at build time. Check the v6.1 input and the v6.2 output.
FILES = {
    'PROGRESS.md': ('cc9e249daf3c5949d113438bfc157897fb05a0faec421b6d1b2d1061b79b54dc', '180fa2ea0d1cb1b89b67f903281b0e56b1bc429ee003ebadfa39fa2e1591e9c6'),
    'admin.py': ('f827933a8898e0eb6e694d458cc452d2432c0d549d504163854df5214287a434', 'f4af0efc654eace76d282326c7a3d88520099be8ac6223d22214766a67150073'),
    'command57.js': ('4adcda153076b04a5982db7733dbbd851607f051c2566bb74afae142db5baf13', '676f5a58f1b2427701044c433e097f11e0038056cae9acc9ad70a8d1e51345b3'),
    'five.js': ('d9b939b67a46064868d47b0e21d597b7ffd11f1232c0f4a5cc18f9a3c43f2e0e', '71a152a261dfd5ec3d73f5a7cbc7613e235ac06d9701fc6a54e47222740687d3'),
    'health.py': ('822e05c0dd46060893110dfe61142ad043e4e97d3d52524e27b6e3c40ede76f0', '19b9e5aa104d38cab360951538796eaba5d0e8cc2fd36fddfc47f1affcafbd4a'),
    'hub.py': ('aa0fab2c38284a651f4e237fd1fa584039f78439313d194b7e3cb594976d8db7', '3c5b48790cbfc00cf2b7819650d6448e247cd83266df05fae63e0dc93823a4b7'),
    'lab60/app.mjs': ('583d4720da3aa0044e3464dd43236418774c77516706aab647bc6d949eafe8c1', '2131cf6d3aed2a84a2d9b4f3208652c640f07ffe135d0bf7136298b4d1f0ef20'),
    'lab60/files.mjs': ('f2e887d3e4d4e4dd73c71a87ff744ef0054e8266d8f07a0e577107bd4bff4169', '769a6f7f6aefef72c5c9f33c14d3df22ad7479da34a155815cc960d350738573'),
    'lab60/geometry.mjs': ('f9018f37a6ecaf82fc581ef1fde0a6724d94fee9db883560737a74f754ce56c2', 'e65487b55b22cec50ffaeddf80dd76646e49e416201623dc722a8765a33db2bd'),
    'lab60/meters.mjs': ('9fe181f71c44cd9ecce0eaec87d1c7697dc3885afafda91f3aae1f1bf7e90f4f', 'f4f94bd0bf86c8f681c8b028df3bb299d6e5f9e5609db1c15407f4acf5e81b4c'),
    'lab60/render.mjs': ('9cab7188c3616992e2eba0b3453d4ccb18d241cd045da25981460782ad8d60ed', 'cc5e9b63391f5eb5d6cbba484f23a91acb879b922c943a7b78763dbf87d15aaf'),
    'lab60/sprites.mjs': ('1f3a7c49754d3395e6d6da4d50963c92e3a343d4d709aae135df8e261a0e8c1f', '2ee3e6e54b34e9fe3582da2d76599b7fc7858ae17791a256307cc3c8139d5994'),
    'lab62/__init__.py': (None, '0deeab8759fe58fe9051e62e90119ff4628f4af7d1d4a52c4cf9832778e23921'),
    'lab62/admin.mjs': (None, '425a6e43ea508a2d3fa53f79e19a951fa945d3e05c14a4144aa7b5d2373b7cce'),
    'lab62/cloud.py': (None, '5f6d99fac4b7b9bd56b853cac8efb22e527657ad20e1f9cce90ad302d9f68f4e'),
    'lab62/common.mjs': (None, 'cea846506e99d9d649a0812405bde705e162bacc04a4ba690c6b3030bda85b24'),
    'lab62/covers/10-01.png': (None, '2bddeda370254cb2ab210921fe714de5a1b6001bdb8e842a71c08372873961ef'),
    'lab62/covers/10-02.png': (None, '077fa059c91f65c557666d28c1ebbf97acd1962d86fcb055557bda7105f11e66'),
    'lab62/covers/10-03.png': (None, 'e6af795ece09baf59f19953cc581483f1e84bc3e89acbbfb4a177a27fe2da1b0'),
    'lab62/covers/10-04.png': (None, 'af60e130b0021b8b6465fefb7139e041029000a41c3210fd0cf6d23acbf4a6b1'),
    'lab62/covers/10-05.png': (None, '386d6a0ed47a86d3811ab22556e220046f0e3d7b5ec08683aa27d83b20e7902b'),
    'lab62/covers/11-01.png': (None, 'bf70ab6a494dc1076b514503a2e6663d43aa62b3c1abce651917f72b8e67085a'),
    'lab62/covers/11-02.png': (None, 'eb252ddde2d45a4d71e421794d4fd9f064ba0b1168272f97d9c6304edf3fa114'),
    'lab62/covers/11-03.png': (None, 'f8beac6933333034f00199c1c02dd8c9730af1e627ac7e2104a39efe676a604d'),
    'lab62/covers/11-04.png': (None, '233703309483742662e4060bf7e1ff3f85a87ed56915d291e4de392735511799'),
    'lab62/covers/11-05.png': (None, '928c71ea8862536bcc00c694e2276e871a2dba1e7a6bd27004170e3901ca9973'),
    'lab62/covers/12-01.png': (None, '46bb93647fe0eebd23bd347651627c67c4b32b7fef0875936b52a6d8244dda78'),
    'lab62/covers/12-02.png': (None, 'a592ebde78df6c4e3e5606a6e3297da2e59ab83a88af84d7cc77979a43e7ae63'),
    'lab62/covers/12-03.png': (None, '1c2f7ab2ea58d752807ed82374bb67cf41856ebb601982d871b42b7713457ae5'),
    'lab62/covers/12-04.png': (None, 'ee124d8b8b9f74a7f2bb032bda81b7c3dac2f92e43a64d368183c9308676e1a9'),
    'lab62/covers/12-05.png': (None, 'ff6e74069318bd4ef7c8b279aeda5d594d7ecb54cb900c47bfba23a6ee07d0f1'),
    'lab62/guide.mjs': (None, '6acb8127f4ee96aebdfb8b2a9d2d5b7e31d301b46dd9c5423e5b8dfc4539c8d4'),
    'lab62/library.mjs': (None, '3463bce502ddbc549d049f97c6433a42b1ff5167e450971ebfbeb4d05c8ea5a9'),
    'lab62/manifest.json': (None, '35077de837e1e8410e07acf10a3bd5ca2d7fd4a2dfd40d9fd1943af3d1f07728'),
    'lab62/model.mjs': (None, '2372eb611d0fdf92a196d7c883dc5c8ecbd8ee62c7f78073b2a30f85150b28a2'),
    'lab62/online.mjs': (None, 'a715033754147a36ff9716eb1b3e9d7bfe847d66b53e32a0d162c67a3dc74c10'),
    'lab62/pages.py': (None, '39d65e778ebe2b02dca2699b008d81b55fa8704ef557c8605186be71c640f8a6'),
    'lab62/paint.mjs': (None, 'f955cbd84b5926e7a78d18c44d18a4b40926007117110a2608ae878a157d87d1'),
    'lab62/personal.mjs': (None, 'b4133a7b03380c36448f8b2921aa6b7b5e79bf96ae2cbfe7f0f5b7ddd9971e98'),
    'lab62/report.mjs': (None, 'd5d967b2467801a994d742c6dba1567698bfe8cd557d2da3dfebd402c01e56e7'),
    'lab62/rules.json': (None, 'b5de86dd940b540f4bd9ffb1ab59c5a0996948ef979f9609a91510a5474bbed6'),
    'lab62/seeds.json': (None, '0d359435eef977e60c474b909d09e6ee4943d86214aa48382d9eda94f1df5dac'),
    'lab62/shell.mjs': (None, 'dfbac9eb2c87761453a355c83fc32d8aed319f611a33bc4c375dfdacae4f3977'),
    'lab62/split.mjs': (None, 'a4912ae852e072e661a2585efad974659c8403c650b95366af904fd8e8b7202a'),
    'lab62/style.css': (None, '52f71a5ad1bd4e45fc4fe5a6c9ef3447a174d883a74360511a298d5cd9cf7cd3'),
    'lab62/ui62/auth-left-dark.svg': (None, '1cbd7299050392aad17068e1900567c56df966ab65195e8b156f47e780b24b85'),
    'lab62/ui62/auth-left-light.svg': (None, 'f32074bfe5c6533c0b7f878663e1945932c207bb5d8801eba8b39fab5c0c8281'),
    'lab62/ui62/auth-right-dark.svg': (None, 'eca184575d52d140f846150b79967c488a388bcc1ebb9dc79a8f2b59bbe581d7'),
    'lab62/ui62/auth-right-light.svg': (None, '4c63b8e2ea30b84f48112015d39372d343ba0780a9f0fcecb792829653956824'),
    'lab62/ui62/margin-field-dark.svg': (None, 'd0610582e124aaf9117f5aa51fbb88f7366328fcf6597824b03484a2a2ebeba8'),
    'lab62/ui62/margin-field-light.svg': (None, '2fd6e0a7ed4dac294380badba6ad30d2b43d3ab6d8b176e8f28264894772d720'),
    'lab62/ui62/margin-motion-dark.svg': (None, '839af62def841d61b437fdefcc5bdec1a5f544e7f656030c5676c632b0ce5c16'),
    'lab62/ui62/margin-motion-light.svg': (None, '3f3451cc2dbe628bdebf011927ba4e12c5c8ee37e23fdbd3a108c8114e2378ec'),
    'lab62/ui62/margin-wave-dark.svg': (None, '105d9af4823dd4b5491f95a1698abfa8e41e3e69eb0922ca91c46e071b80681b'),
    'lab62/ui62/margin-wave-light.svg': (None, 'cb208db34c6857016df68a9ff810b89c62d5fafd95625aea11fc407325d6f262'),
    'lab62/ui62/topic-electricity-dark.svg': (None, '464f62f32c05f3613a467533590e7099fd0bff046a1f50e56935484c5195abb1'),
    'lab62/ui62/topic-electricity-light.svg': (None, 'e845c22a1bdbe89f5880ea3ce77ab5ad9c83ce0971b0b5f87a085a6f92eacc91'),
    'lab62/ui62/topic-energy-dark.svg': (None, 'af7db60d460386917d55ecd286d1d380424b2899cb7e500b0b3a4c949b162822'),
    'lab62/ui62/topic-energy-light.svg': (None, 'aee05025eccf452f9c05c89d6618e8213c475208e9206e618ca0b94fe56293cb'),
    'lab62/ui62/topic-force-dark.svg': (None, 'cbb1431134aa0d79b6de3b4b150c62708f5065254719f2079184f2cdb18bfbf2'),
    'lab62/ui62/topic-force-light.svg': (None, 'd668a8456a6cbf93110332f7d447ceadb6991cbaadc0a9452ce6cf7635237e8e'),
    'lab62/ui62/topic-gas-dark.svg': (None, '996eb8bc5e0e8e0d80c68b4f7fb0291d63afb75cfb757e70a208db172bcb4f4e'),
    'lab62/ui62/topic-gas-light.svg': (None, 'd7fdcdc7240d945e4b9263a9cc9789d090a63c1097a8a6a6fd8a1a18d80a8ba8'),
    'lab62/ui62/topic-heat-dark.svg': (None, '3bbbbaed7390d67eab1ff7670e1018bac7e4e5db2141a2d8135c83d5262874ea'),
    'lab62/ui62/topic-heat-light.svg': (None, '49753b52e2d1ab5a3e08d91a258a98aa54c2bb5e30e959f0e53d5e2b6db599c0'),
    'lab62/ui62/topic-magnetism-dark.svg': (None, 'b2b48c1231421c54ae81db263af9675eace73e62c3bdbe2b68c05f8a8ccc1f41'),
    'lab62/ui62/topic-magnetism-light.svg': (None, '4cf6d4bdc0ab3dd24383e96a8d3a95ca5b320e23a724a15c383ae1f894f50639'),
    'lab62/ui62/topic-momentum-dark.svg': (None, '690eba67b9f5fa1ae0ecd4c961278db2f392605333ac3e255038e0807b3a6bb9'),
    'lab62/ui62/topic-momentum-light.svg': (None, '64f6e406eb648c386bdc74c1d30c375d49928332f55439b275bb4c7ca3764c46'),
    'lab62/ui62/topic-motion-dark.svg': (None, 'f90e742911fb7927f6e92f86791bdd5bcb222a7c41df893151cd30175b1a2a0c'),
    'lab62/ui62/topic-motion-light.svg': (None, 'e46e40a083c2f07c7b91014a008b0957aa0bbf0488c89106a3e963ec45dadda0'),
    'lab62/ui62/topic-nuclear-dark.svg': (None, '683115f0386d166ba0f8a634f9c06980980ef0e000aead2691b51bd5d8fd9cbf'),
    'lab62/ui62/topic-nuclear-light.svg': (None, '69d8bb88c24272e421db47ba3bb89dd9b4f5e3aeb7c1bc89cadc83afc4cde772'),
    'lab62/ui62/topic-oscillation-dark.svg': (None, '920a23c14b968e2f298855ae9748e03876e021463afab8fd23c5f089c5dab643'),
    'lab62/ui62/topic-oscillation-light.svg': (None, '24d9929d6203ec4493ea0717c052ae97183261134cd322ca8493353c95dba8bc'),
    'lab62/ui62/topic-waves-dark.svg': (None, '21ebe5823dc6a6b8c9ccc3917a576dc1417d0ae27b07952a1c06b7f8e1bb9546'),
    'lab62/ui62/topic-waves-light.svg': (None, '5a4691403e493374a253b5ef31c6a6b86ce3f6f53d62473ebc79ffe562ea39d7'),
    'lessons.py': ('1a6f8c2b142dde4a603511be193d9ac4a0124b110667783ff7a26bc4b873dfc2', '50439a2752bf0337b0e4ddf8bbb432bd2ecbc73ce6fde599fb3a32e792afcdbc'),
    'lookup.py': ('24164a441c698010e9e609ff4f1041d926d59768f3b42437fcd4b187fd6ab0cd', 'ce333ba39b0c8e02360f761ba17557a1b9691d785a95dec35ecc9b5320ca3313'),
    'offline.js': ('6032414e0c75f9200f1aaf43d89915b6ee0b6f873368c67ec05e10fa6ceb11ab', '6a87e958c854d8837df79e3c068d426cf023739ce1af5e7d074b06be1e8594c7'),
    'personal57.js': ('4c284a3f0c399e8fa62e5566975fbadec3431e0f38ef72c56afd8226417cc610', '50111a7af43195845f81b8a12647dfe3f98007604019f2264d4e51a83f778514'),
    'platform57/workspace.py': ('49e52d76a7d0018dc4b85b4dddd40493c7e8132a7fcebab7fdcfb3c5559a0ae2', '07ccd8444e6c95ad399fea4621a37e7603c76291a96054b6a2d70effdd9fd2e0'),
    'release62.py': (None, '4fa4f5b8f949e5f0421a6ec280c43a2771ec823066297ac8a6e7cbbdb0043e19'),
    'storage.py': ('c2ffa2dbaa09652cf11de10175cae9436bae4b51068efd337a62826bb491469e', 'fdc874fe19296649a7055132bd896e845c935ce276d1ca5f2a5469816f85a6bb'),
    'support.py': ('e257ad5c19bce08561f88791fd119fe6dcb8261b0371797c3911104c81eafd3d', '49faf9c52c4af5bb4fa3af8cb6ad667c5da116355a1eb11899904dc52b0a9465'),
    'sw.js': ('58132b0d71f88a4c2d17ea4a93b11ccfaf99370d31f9d4475720c25ee4508753', '223fb431743a26c093acdc74a74433b7395649aa6e240c377ce8a1af0df15c1b'),
    'tests/build62.mjs': (None, 'd70363ab7ed223f30b9b3e72f204d43819ad8d1d979760c76c98a50bc4789335'),
    'tests/import_ui62.py': (None, '80b62b5e5966a10eb736a781c9ea763f509446431c92801b39fa6aea390c7c4e'),
    'tests/lab62.mjs': (None, '4508f0628fc783ef35dd373459cbf7d316dbf8e05d111f93ed16a494a5584c4b'),
    'tests/test_lab60.py': ('07a2b77846698351c030a406c6ec0213477a92f7dab7311dca7a3f36993c23ca', 'bf6773e62b13fda9d73e9276275586e105c548777c34baa2125a07c7b35afd27'),
    'tests/test_lab62.py': (None, '81cf6efd42742d2ea379f8c9d818695169ad9d97d510a066ba744295ec2620fe'),
    'webapp.py': ('3a1f14c3ac59ab65bcd186d81876e6839b623d79a5bf7863d054dbbb9e7c0374', 'd5e2ac173878211edb50fc12aa5db21d0c8b11780e2ffe88f8437488de4fe16a'),
}

def check(ok, reason):
    if not ok:
        raise SystemExit(reason)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def normalize(name, data):
    return data if name.endswith('.png') else data.replace(b'\r\n', b'\n')

def verified(data):
    for head in re.findall(rb'<head\b[^>]*>(.*?)</head>', data, re.S|re.I):
        for tag in re.findall(rb'<meta\b[^>]*>', head, re.I):
            # Match plain or backslash-escaped HTML attributes in Python source.
            tag = tag.replace(b'\\"', b'"').replace(b"\\'", b"'")
            if re.search(rb"""\bname\s*=\s*["']google-site-verification["']""", tag, re.I) and re.search(rb"""\bcontent\s*=\s*["'][a-zA-Z0-9_-]{10,}["']""",tag,re.I):
                return True
    return False

def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as out:
        out.write(data)
        tmp=Path(out.name)
    try:
        tmp.chmod(path.stat().st_mode & 0o777 if path.exists() else 0o644)
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)

def upgrade(root, apply, clean):
    root=root.resolve()
    check(HERE!=root and root not in HERE.parents,'Giải nén bộ cập nhật riêng, bên ngoài kho Git.')
    protect=root/'drawings.py'
    check(protect.is_file() and not protect.is_symlink(),'Thiếu drawings.py hoặc đường dẫn không an toàn.')
    saved=protect.read_bytes()
    if clean:
        check(not (root/'.git').exists() and digest(normalize('drawings.py',saved)) in (OLD_DRAW,'83c5d0e8f45845f2e7193e89c5a4eec2c26114e1ca1846c165c7e45808196688'),'--clean-zip chỉ dành cho bản ZIP sạch ở thư mục thử.')
    else:
        check(verified(saved),'Dừng trước khi ghi. Không tìm thấy thẻ xác minh thật trong head của drawings.py. Hãy kiểm tra nhánh đã triển khai.')
    pending=[]
    candidate=saved
    linebreak=b'\r\n' if b'\r\n' in saved else b'\n'
    for old,new in [(b'    from hub import ui_links', b'    from hub import ui_links\n    from release62 import VERSION'), (b'PhysicStart v5.7', b'PhysicStart v{VERSION}'), (b'/five.js?v=57', b'/five.js?v=62'), (b'/command57.js?v=57', b'/command57.js?v=62'), (b'/personal57.js?v=57', b'/personal57.js?v=62'), (b'</head><body class="{page}">', b'<link rel="stylesheet" href="/lab62/style.css?v=62"><script type="module" src="/lab62/shell.mjs?v=62"></script></head><body class="{page}">')]:
        new=new.replace(b'\n',linebreak)
        if candidate.count(new)==1 and old not in candidate.replace(new,b''):
            continue
        check(candidate.count(old)==1 and new not in candidate,'Xung đột ngữ cảnh drawings.py. Dừng trước khi ghi.')
        candidate=candidate.replace(old,new,1)
    def tag_lines(data):
        return tuple(line for line in data.splitlines(keepends=True) if b'google-site-verification' in line.lower())
    check(tag_lines(saved)==tag_lines(candidate) and (clean or verified(candidate)), 'Dòng xác minh Google có thể bị thay đổi. Dừng trước khi ghi.')
    ast.parse(candidate)
    if candidate!=saved:pending.append((protect,saved,candidate))
    for name,(before,after) in FILES.items():
        path=root/name
        check(path.resolve()==path and not path.is_symlink() and path!=protect,'Đường dẫn không hợp lệ '+name)
        src=HERE/name
        check(src.is_file() and not src.is_symlink(),'Thiếu '+name)
        data=normalize(name,src.read_bytes())
        check(digest(data)==after,'Nội dung gói khác bản đã kiểm tra '+name)
        if name.endswith('.py'):
            ast.parse(data)
        old=path.read_bytes() if path.exists() else None
        if old is not None and normalize(name,old)==data:
            continue
        if before is None:
            check(old is None,'Tệp riêng đã tồn tại '+name)
        elif old is None:
            check(name=='PROGRESS.md','Không thấy tệp nền '+name)
        elif digest(normalize(name,old))!=before:
            if name=='PROGRESS.md':
                if normalize(name,old).endswith(data):
                    continue
                data=normalize(name,old)+b'\n\n'+data
            else:
                check(False,'Dừng trước khi ghi. Mã hiện hành có thay đổi riêng ở '+name+'. Đối chiếu diff với v6.1.')
        if old and not name.endswith('.png') and b'\r\n' in old:
            data=data.replace(b'\n',b'\r\n')
        pending.append((path,old,data))
    installer = root / 'apply_lab62.py'
    check(not installer.is_symlink(),'Đường dẫn không hợp lệ')
    if installer.exists():
        check(installer.read_bytes()==Path(__file__).read_bytes(),'Có sẵn trình cập nhật khác.')
    else:
        pending.append((installer,None,Path(__file__).read_bytes()))
    print('Đã kiểm tra. Số tệp cần cập nhật',len(pending))
    if not apply:
        return
    done=[]
    try:
        for path,old,data in pending:
            check((path.read_bytes() if path.exists() else None)==old,'Tệp vừa thay đổi. Dừng để tránh ghi đè.')
            write(path,data)
            done.append((path,old))
            check(path.read_bytes()==data,'Sai nội dung sau ghi')
        check(protect.read_bytes()==candidate,'drawings.py bị thay đổi bên ngoài trong lúc ghép.')
    except BaseException:
        for path,old in reversed(done):
            if old is None:
                path.unlink(missing_ok=True)
            else:
                write(path,old)
        raise
    print('Đã ghép cục bộ và đối chiếu nguyên văn dòng xác minh trong drawings.py. Chưa đẩy GitHub.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('repository',type=Path)
    cli.add_argument('--apply',action='store_true')
    cli.add_argument('--clean-zip',action='store_true',help='Kiểm thử ZIP 6.1 gốc, không dùng cho Git hoặc production.')
    a=cli.parse_args()
    upgrade(a.repository,a.apply,a.clean_zip)
