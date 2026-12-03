import sys, re, subprocess, urllib.parse, html, time
UA = "CollageResearchBot/0.1 (one-off personal video project; low volume)"
def get(url):
    time.sleep(4)
    return subprocess.run(['curl','-s','-L','-m','60','-A',UA,url],capture_output=True).stdout
def search(q, n=12):
    h = get("https://commons.wikimedia.org/w/index.php?" + urllib.parse.urlencode({'search': q, 'ns6': 1, 'fulltext': 1})).decode('utf8','ignore')
    out = []
    for m in re.findall(r'title="(File:[^"]+\.(?:jpg|jpeg|png|tif|tiff))"', h, re.I):
        m = html.unescape(m)
        if m not in out: out.append(m)
    return out[:n]
def license(name):
    h = get("https://commons.wikimedia.org/wiki/" + urllib.parse.quote(name.replace(' ','_'))).decode('utf8','ignore')
    lic = re.findall(r'class="licensetpl_short[^"]*"[^>]*>([^<]+)<', h)
    pd = 'Public domain' in h or 'public domain' in h
    return sorted(set(lic)), pd
def download(name, out, width=1600):
    data = get("https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(name.replace('File:','').replace(' ','_')) + f"?width={width}")
    open(out,'wb').write(data); return len(data)
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'search':
        for f in search(sys.argv[2]): print(f)
    elif cmd == 'lic':
        print(license(sys.argv[2]))
    elif cmd == 'dl':
        print(download(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1600))
