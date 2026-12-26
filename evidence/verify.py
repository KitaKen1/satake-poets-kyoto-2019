"""Check included data offline. Pass a local sources directory to rerun the analysis."""
import csv
from decimal import Decimal
from hashlib import sha256, sha1
from base64 import b32encode
from datetime import datetime
from html import unescape
import re
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent

def rows(name):
    with (HERE / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def check(ok, name):
    if not ok:
        raise ValueError(name)

def included():
    entries = rows('satake-31.csv')
    titles = {r['文化遺産オンライン']: r for r in rows('designations.csv')}
    marked = [r for r in entries if r['目録指定欄']=='重文']
    ids = {r['文化遺産オンライン'] for r in marked}
    check(len(entries)==len({r['京博番号'] for r in entries})==31, 'entries')
    check(len(titles)==32 and len(marked)==len(ids)==30, 'distinct candidates')
    check([(r['京博番号'],r['題材']) for r in entries if not r['文化遺産オンライン']]==[('53','山辺赤人')], 'blank mark')
    for r in marked:
        hit=titles[r['文化遺産オンライン']]
        check(hit['指定名称']==r['対応する指定名称候補'] and hit['指定年月日']==r['指定年月日'],r['題材'])
    extra = {titles[k]['指定名称'].split('（')[1].split('）')[0] for k in titles.keys()-ids}
    check(extra=={'伊勢','中務'},'remainder')
    match = {'12':('00793','40','素性法師','190116'), '9':('00304','59','藤原朝忠','149218')}
    works=rows('works.csv')
    check(len(works)==2 and {r['agency'] for r in works}==set(match),'works')
    for work in works:
        n=work['agency']
        designation,number,name,detail=match[n]
        rec=next(r for r in marked if r['京博番号']==number)
        check((work['designation'],work['kyoto'],work['name'])==(designation,number,name),n)
        check(rec['題材']==name and rec['指定年月日']==work['designation_date'] and
              rec['文化遺産オンライン'].endswith('/'+detail),name)
        pos=[r for r in rows('positions.csv') if r['文化庁番号']==n]
        check([int(r['左からの列']) for r in pos]==list(range(1,int(work['columns'])+1)),name)
        diffs=[]
        for r in pos:
            check(r['比較先']==work['other_photo'],name)
            diffs.append(abs(Decimal(r['文化庁 (%)'])-Decimal(r['比較先 (%)'])))
            check(diffs[-1]==Decimal(r['表示値の差（ポイント）']),name)
        check(max(diffs)==Decimal(work['max_diff_pp']),name)
        if n=='9':
            check(Decimal(work['agency_width_cm'])-Decimal(work['other_width_cm'])==Decimal('1.8'),'width')
    check(all(r['source_key'] in {s['key'] for s in rows('sources.csv')} for r in rows('numbers.csv')), 'source keys')
    print('OK: 31 Kyoto entries, 30 distinct candidates, Sosei/Asatada links, 10 column positions and width difference.')

def wayback(src):
    captures=rows('wayback.csv')
    lookup={r['key']:r for r in captures}
    check(len(captures)==8 and set(lookup)=={'y15','ishi','y19','kweb','a9','a12','klist','ktayori'},'capture set')
    manifest={r['name']:r for r in rows('files.csv') if r['location']=='archive'}
    for key,r in lookup.items():
        t=datetime.strptime(r['capture_utc'],'%Y-%m-%dT%H:%M:%SZ')
        url='https://web.archive.org/web/'+t.strftime('%Y%m%d%H%M%S')+'id_/'+r['original']
        check(url==r['capture'],key+' timestamp and original URL')
        local=r['local_file']
        check(all(manifest[local][k]==r[k] for k in ('sha256','bytes')),key+' capture metadata')
        if src is None:
            continue
        content=(src/local).read_bytes()
        check(sha256(content).hexdigest()==r['sha256'],key+' stored copy')
        check(b32encode(sha1(content).digest()).decode()==r['cdx_digest'],key+' Wayback digest')
        if key in ('a9','a12','kweb','ishi'):
            text=unescape(content.decode('utf8'))
            flat=''.join(re.sub('<[^>]*>','',text).split())
            if key=='a9':
                check('（朝忠）' in flat and '縦36.0センチ横59.4センチ' in flat,key)
            if key=='a12':
                check('（素性）' in flat and '縦36.3センチ横60.6センチ' in flat,key)
            if key=='ishi':
                first=flat.split('（忠視）')[0]
                check('（朝忠）' in first and '縦36.0センチ横57.6センチ' in first,key)
            if key=='kweb':
                check('素性法師＜通期展示＞' in flat and 'kasen_3-2_2F_20191012.jpg' in text,key)
    check(lookup['y19']['capture_utc'][:10]<'2019-10-12','pre-exhibition list')
    print('OK: 8 Wayback records and manifest entries'+(' including archived content.' if src else '.'))

def archive(src):
    import fitz
    # Match the two Japan Search responses to the 32 comparable titles.
    records={}
    for q,filename in zip(rows('satake-query.csv'),['jps-satake-family.json','jps-satake-version.json']):
        content=(src/filename).read_bytes()
        check(sha256(content).hexdigest()==q['SHA256'],filename)
        obj=json.loads(content)
        check(len(obj['list'])==obj['hit']==int(q['件数']),filename)
        for item in obj['list']:
            title=item['common']['title']
            if '佐竹本三十六歌仙' in title or ('三十六歌仙切' in title and '佐竹家伝来' in title):
                records[item['id'].split('-')[1]]=(title,item['bunka-15-s'][8:16])
    check(records=={r['文化遺産オンライン'].split('/')[-1]:(r['指定名称'],r['指定年月日']) for r in rows('designations.csv')},'query extraction')
    for year in [2015,2016,2017]:
        with fitz.open(src/('aca-%s.pdf'%year)) as doc:
            text=''.join(doc[5 if year==2015 else 0].get_text().split())
            row=next(x for x in rows('numbers.csv') if x['date'].startswith(str(year)))
            for field,era,who in [('Sosei','11','素性'),('Asatada','10','朝忠')]:
                check(row[field]+'重要文化財絵画昭和'+era+'年紙本著色三十六歌仙切〈（'+who+'）' in text,year)
    for year in [2018,2019]:
        with fitz.open(src/('aca-%s.pdf'%year)) as doc:
            for page,num,height in [(5,'9',201),(6,'12',203)]:
                image=fitz.Pixmap(str(HERE/('aca-'+num+'.png')))
                refs=[i[0] for i in doc[page].get_images() if i[2:4]==(300,height)]
                check(len(refs)==1 and fitz.Pixmap(doc,refs[0]).samples==image.samples,(year,num))
    with fitz.open(src/'nich-2019.pdf') as doc:
        check('31件が集結' in ''.join(doc[52].get_text().split()),'annual report')
    with TemporaryDirectory() as t:
        out=Path(t)
        def run(script,*args):
            subprocess.run([sys.executable,str(HERE/script),*map(str,args)],check=True)
        run('satake.py',src/'kyoto-list.pdf',out)
        run('measure.py',src/'ishikawa-screen.png',src/'kyoto-screen.png',out/'positions.csv')
        run('extract.py',src,out)
        for file in ['positions.csv','satake-31.csv']:
            check((out/file).read_bytes()==(HERE/file).read_bytes(),file)
        for r in rows('regions.csv'):
            file=r['image']
            check(fitz.Pixmap(str(out/file)).samples==fitz.Pixmap(str(HERE/file)).samples,file)
    print('OK: archived searches, historical lists, annual report, photographs, eight PDF excerpts and two regenerated tables.')

if __name__=='__main__':
    src=Path(sys.argv[1]) if len(sys.argv)>1 else None
    included()
    wayback(src)
    for item in rows('files.csv'):
        folder=HERE if item['location']=='evidence' else src
        if folder is not None:
            buf=(folder/item['name']).read_bytes()
            check(len(buf)==int(item['bytes']) and sha256(buf).hexdigest()==item['sha256'],item['name'])
    print('OK: file checksums ('+('including local archive' if src else 'bundled data only')+').')
    if src is not None:
        archive(src)
