"""한글 97~2022 형식(.hwp) 파일의 본문 글자를 뽑는다. 한글 프로그램 없이 동작한다(olefile 필요).

사용법:
    python3 uijeong/scripts/hwp2txt.py <입력.hwp> > 출력.txt

표 안 글자도 문단 순서대로 나온다. 그림·글자 모양은 빠진다. 줄 앞 공백은 문단 깊이(표 안 등)다.
"""
import olefile, zlib, struct, sys
def txt(path):
    f=olefile.OleFileIO(path)
    hdr=f.openstream('FileHeader').read(); comp=hdr[36]&1
    secs=sorted([s for s in f.listdir() if s[0]=='BodyText'],key=lambda s:int(s[1][7:]))
    out=[]
    for s in secs:
        d=f.openstream(s).read()
        if comp: d=zlib.decompress(d,-15)
        i=0
        while i<len(d):
            h=struct.unpack_from('<I',d,i)[0]; tag=h&0x3ff; lvl=(h>>10)&0x3ff; sz=h>>20; i+=4
            if sz==0xfff: sz=struct.unpack_from('<I',d,i)[0]; i+=4
            if tag==67:
                b=d[i:i+sz]; t=[];j=0
                while j<len(b):
                    c=struct.unpack_from('<H',b,j)[0]
                    if c in (1,2,3,4,5,6,7,8,11,12,14,15,16,17,18,19,20,21,22,23): j+=16; 
                    elif c==9: t.append('\t'); j+=16
                    elif c==10: t.append('\n'); j+=2  # 문단 안 줄바꿈(Shift+Enter)
                    elif c==13: j+=2
                    elif c<32: j+=2
                    else: t.append(chr(c)); j+=2
                out.append(('  '*lvl)+''.join(t))
            i+=sz
    return '\n'.join(out)
if __name__ == '__main__':
    print(txt(sys.argv[1]))
