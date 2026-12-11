import json,re,sys
def clean(s):
    s=re.sub(r'<!--.*?-->','',s,flags=re.S)
    s=re.sub(r"\[\[(?:File|Image):[^\]]+\]\]",'',s,flags=re.I)
    s=re.sub(r'\{\{[^{}]*\}\}','',s)
    s=re.sub(r'\[\[[^|\]]+\|([^\]]+)\]\]',r'\1',s); s=re.sub(r'\[\[([^\]]+)\]\]',r'\1',s)
    s=re.sub(r'\[https?://\S+ ([^\]]+)\]',r'\1',s)
    s=re.sub(r'<br\s*/?>',' / ',s,flags=re.I); s=re.sub(r'<[^>]+>','',s); s=s.replace("'''",'').replace("''",'')
    return re.sub(r'\s+',' ',s).strip(' /')
import urllib.parse
def files(s): return [urllib.parse.unquote(f).strip() for f in re.findall(r'\[\[(?:File|Image):([^|\]]+)',s,re.I)]
def link(s):
    m=re.search(r'\[\[(?!File:|Image:|Category:)([^|\]#]+)',s,re.I); return m.group(1).strip() if m else None
def split_cell(c):
    # strip attributes "style=..|content"
    m=re.match(r'^\s*((?:rowspan|colspan|style|align|class|width|bgcolor)[^|\[]*?)\|(?!\|)(.*)$',c,re.S|re.I)
    attrs,body=(m.group(1),m.group(2)) if m else ('',c)
    rs=re.search(r'rowspan\s*=\s*"?(\d+)',attrs); cs=re.search(r'colspan\s*=\s*"?(\d+)',attrs)
    return body,int(rs.group(1)) if rs else 1,int(cs.group(1)) if cs else 1
def tables(w):
    # yield (section_path, header, rows[list of raw cell strings])
    secs={};out=[]
    pos=0
    for m in re.finditer(r'^(=+)\s*(.*?)\s*\1\s*$|^\{\|(.*?)^\|\}',w,re.M|re.S):
        if m.group(1):
            lvl=len(m.group(1)); secs={k:v for k,v in secs.items() if k<lvl}; secs[lvl]=clean(m.group(2)); continue
        t=m.group(3)
        hdr=[]
        for h in re.findall(r'^!(.*)$',t,re.M):
            for x in h.split('!!'):
                b,_,cs=split_cell(x); hdr+= [clean(b)]*cs
        rows=[];pend={}
        for r in re.split(r'\n\|-[^\n]*',t)[1:]:
            cells=[]
            for l in re.split(r'\n(?=[|!])',r.strip('\n')):
                if l.startswith('|') and not l.startswith('|}') and not l.startswith('|+'): cells+=l[1:].split('||')
            if not cells: continue
            row=[];ci=0;i=0
            while ci<len(hdr) and (i<len(cells) or ci in pend):
                if ci in pend:
                    v,n=pend[ci]; row.append(v)
                    if n>1: pend[ci]=(v,n-1)
                    else: del pend[ci]
                    ci+=1; continue
                b,rs,cs=split_cell(cells[i]); i+=1
                for _ in range(cs):
                    row.append(b)
                    if rs>1: pend[ci]=(b,rs-1)
                    ci+=1
            if len(row)==len(hdr): rows.append(dict(zip(hdr,row)))
        out.append((' › '.join(secs[k] for k in sorted(secs)),hdr,rows))
    return out
