"""Build-time import only. The application never extracts user archives."""
from pathlib import Path
import sys,zipfile,json,re,xml.etree.ElementTree as ET
dest=Path(__file__).resolve().parents[1]/'lab62'
items={}
with zipfile.ZipFile(sys.argv[1]) as z:
    assert len(z.namelist())==len(set(z.namelist())) and all(i.file_size<1000000 for i in z.infolist())
    m=json.loads(z.read('manifest.json'))
    assert (m['version'],m['pack'],len(m['items']))==(1,'physicstart-ui-6.2',16)
    for row in m['items']:
        key=row['id']
        assert re.fullmatch('(auth|margin|topic)-[a-z]+',key) and key.startswith(row['role']+'-')
        for theme in ['light','dark']:
            name=row[theme]
            assert name==f'ui62/{key}-{theme}.svg' and name not in items
            raw=z.read(name)
            assert b'<!' not in raw and b'<?' not in raw and b'url(' not in raw.lower()
            root=ET.fromstring(raw)
            assert list(map(int,root.attrib['viewBox'].split()))==row['viewBox']
            geo=[]
            for e in root.iter():
                assert e.tag.startswith('{http://www.w3.org/2000/svg}') and e.tag.split('}')[-1] in ('svg','g','path','rect','circle')
                assert set(e.attrib)<=set('rx height stroke-linecap cy stroke-dasharray opacity stroke-linejoin y r fill width viewBox cx stroke x d stroke-width transform'.split())
                geo.append((e.tag,{k:v for k,v in e.attrib.items() if k not in ('fill','stroke','opacity')}))
            if theme=='light':first=geo
            else:assert first==geo
            items[name]=raw
assert len(items)==32
(dest/'ui62').mkdir(exist_ok=True)
for k,v in items.items():(dest/k).write_bytes(v)
(dest/'manifest.json').write_text(json.dumps(m,ensure_ascii=False),encoding='utf8')
print('Checked',len(items))
