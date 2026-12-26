"""2019年の京博目録と文化遺産オンラインの指定名称を照合する。"""
from pathlib import Path
import csv, re, sys
import fitz

folder=Path(__file__).resolve().parent
def write(file, header, values):
    with file.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(header)
        writer.writerows(values)

def compare(pdf, target):
    target.mkdir(parents=True,exist_ok=True)
    with (folder/'designations.csv').open(encoding='utf-8-sig') as f:
        regs=list(csv.DictReader(f))
    lookup={'素性法師':'素性','小野小町':'小町','紀貫之':'貫之','僧正遍照':'遍昭','住吉大明神':'住吉明神',
        '柿本人麻呂':'柿本人麿','大伴家持':'家持','大中臣能宣':'能宣','大中臣頼基':'頼基','清原元輔':'元輔',
        '坂上是則':'是則','紀友則':'友則','平兼盛':'兼盛','壬生忠峯':'忠峯','壬生忠視':'忠視'}
    doc=fitz.open(pdf)
    page=''.join(doc[1].get_text().split())
    # 「模本」は詞と絵の別記がなく、作品名の直後に（模本）とある。
    rows=re.findall(r'(\d{2})(重文)?佐竹本三十六歌仙絵(.{1,7}?)詞',page)
    copies=re.findall(r'(\d{2})佐竹本三十六歌仙絵[（(]模本',page)
    assert copies==['36','73'] and len(rows)==31
    table=[]
    for num,rank,name in rows:
        alias=lookup.get(name,re.sub('^(藤原|源)','',name))
        # 「順」「兼輔」などの短い名は指定名の括弧内全体と比較する。
        candidates=[r for r in regs if '（'+alias+'）' in r['指定名称'] or
                    any(('紙本著色'+s+'像') in r['指定名称'] for s in (alias,name))]
        assert len(candidates)==int(rank=='重文'), (name,candidates)
        rec=candidates[0] if candidates else {}
        table.append([num,name,rank or '印なし',rec.get('指定名称',''),rec.get('指定年月日',''),rec.get('文化遺産オンライン','')])
    assert len({r[-1] for r in table if r[-1]})==30
    write(target/'satake-31.csv',['京博番号','題材','目録指定欄','対応する指定名称候補','指定年月日','文化遺産オンライン'],table)
    print('Kyoto: 31 originals, 2 copies, 30 distinct matches for 30 designated works.')
if __name__=='__main__':
    compare(Path(sys.argv[1]),Path(sys.argv[2]))
