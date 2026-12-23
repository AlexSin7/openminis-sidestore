import hashlib,json,plistlib,re,subprocess,zipfile,tempfile,sys
from pathlib import Path
repo='OpenMinis/OpenMinis'
releases=json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/releases?per_page=100']))
r=max((r for r in releases if not r['draft'] and any(a['name'].endswith('.ipa') for a in r['assets'])),key=lambda r:r['published_at'])
assets={a['name']:a for a in r['assets']}
def fetch(a):
    url=a['browser_download_url']
    if not url.startswith(f'https://github.com/{repo}/releases/download/'): raise ValueError(url)
    p=Path(a['name'])
    if p.name!=a['name']: raise ValueError(p)
    if '--local' not in sys.argv:
        p=Path(tmp)/p
        subprocess.run(['curl','-fsSL','--retry','3','--max-time','240','-o',str(p),url],check=True)
    if p.stat().st_size!=a['size'] or 'sha256:'+hashlib.sha256(p.read_bytes()).hexdigest()!=a['digest']: raise ValueError(p)
    return p
with tempfile.TemporaryDirectory() as tmp:
    for kind,filename,desc in [('group','apps.json','含小组件、分享和文件扩展，占 4 个 App ID。'),('basic','basic.json','仅主程序，占 1 个 App ID。')]:
        a,=[a for n,a in assets.items() if re.fullmatch(r'Minis-[\d.]+-\d+-'+kind+r'-jit\.ipa',n)]
        path=Path(filename)
        old=json.loads(path.read_text())['apps'][0]['versions'] if path.exists() else []
        if old and old[0]['downloadURL']==a['browser_download_url'] and old[0]['sha256']==a['digest'][7:] and '--verify' not in sys.argv: continue
        if old and old[0]['date']>r['published_at']: raise ValueError('Older release')
        checks=fetch(assets['SHA256SUMS.txt']).read_text().splitlines()
        if [a['digest'][7:],a['name']] not in [s.split() for s in checks]: raise ValueError('Checksum mismatch')
        with zipfile.ZipFile(fetch(a)) as z:
            info=plistlib.loads(z.read('Payload/Minis.app/Info.plist'))
            extensions=[n for n in z.namelist() if n.endswith('.appex/Info.plist')]
            if len(extensions)!={'group':3,'basic':0}[kind] or info['CFBundleIdentifier']!='com.openminis.app': raise ValueError(info['CFBundleIdentifier'])
        v=dict(version=info['CFBundleShortVersionString'],buildVersion=str(info['CFBundleVersion']),date=r['published_at'],downloadURL=a['browser_download_url'],size=a['size'],sha256=a['digest'][7:],minOSVersion=info['MinimumOSVersion'],localizedDescription=r['name']+' · '+desc+'\n'+r['html_url'])
        title='OpenMinis · '+kind.title()
        app=dict(name=title,bundleIdentifier=info['CFBundleIdentifier'],developerName='OpenMinis',localizedDescription=desc+'使用官方自签 IPA，包含测试版。切换签名方式前请先导出备份。',iconURL='https://avatars.githubusercontent.com/OpenMinis',versions=[v]+[x for x in old if x['version']!=v['version']][:4])
        source=dict(name=title,identifier='io.github.alexsin7.openminis.'+kind,apps=[app],news=[])
        path.write_text(json.dumps(source,indent=2,ensure_ascii=False)+'\n')
        print(filename,v)
