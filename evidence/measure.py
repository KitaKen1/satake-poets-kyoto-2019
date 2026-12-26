"""公開画像の右側にある縦書きの列の横位置を測る。画像ファイルの変更は行わない。"""
from pathlib import Path
import csv,sys
import numpy as np
from PIL import Image
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d, gaussian_filter

def positions(file, rect, text_start):
    x,y,w,h=rect
    values=np.asarray(Image.open(file).convert('L'),float)[y:y+h,x:x+w]
    if values.shape!=(h,w): raise ValueError('画像の大きさと範囲が一致しません')
    ink=np.maximum(gaussian_filter(values,w/45)-values,0.)
    profile=gaussian_filter1d(ink[round(.07*h):round(.94*h)].mean(axis=0),w/210)
    peaks=find_peaks(profile,distance=round(w*.045))[0]
    return [round(100*int(j)/w,1) for j in peaks if j/w>text_start]

if __name__=='__main__':
    # 引数は石川県の掲載図と京博の拡大図を画面に原寸表示したときのページ全体のスクリーンショット。
    root=Path(__file__).resolve().parent
    with open(sys.argv[3],'w',encoding='utf-8-sig',newline='') as f:
        output=csv.writer(f)
        output.writerow(['文化庁番号','歌人','比較先','対象図の範囲 x y 幅 高さ','左からの列','文化庁 (%)','比較先 (%)','表示値の差（ポイント）'])
        for n,name,other,file,r1,r2,left in [(9,'藤原朝忠','石川県',sys.argv[1],(10,14,279,175),(10,256,500,307),.65),
                                           (12,'素性法師','京都国立博物館',sys.argv[2],(3,7,293,182),(325,85,600,360),.77)]:
            a=positions(root/('aca-%s.png'%n),r1,left)
            b=positions(file,r2,left)
            assert len(a)==len(b)
            for i,(p,q) in enumerate(zip(a,b),1):
                output.writerow([n,name,other,str(r1)+' / '+str(r2),i,p,q,round(abs(p-q),1)])
