"""Build static, local SVG art for the README (Python standard library only)."""
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)
THEMES = {
    'dark':  dict(bg='#0D1720', panel='#111F2A', border='#2A3F4A', text='#EAF4F6', muted='#A4B8C2', accent='#65DDB4', secondary='#79BDEC', quiet='#1A2C37', hot='#CBFCE8'),
    'light': dict(bg='#F4F9FA', panel='#FFFFFF', border='#C6D9DE', text='#152D37', muted='#456573', accent='#067C5E', secondary='#246A9D', quiet='#E3ECEF', hot='#16AA7F'),
}

def svg(w,h,inner):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{inner}</svg>\n'

def write(name,content):
    (ASSETS / name).write_text(content, encoding='utf-8')

def banner(theme,c,ru=False):
    # Deliberately minimal editorial brand system; all text kept selectable in README alt text.
    dots=''.join(f'<circle cx="{x}" cy="{y}" r="1.7" fill="{c["secondary"]}" opacity=".20"/>' for x in range(650,817,15) for y in range(24,181,15))
    eyebrow='7 ЛЕТ ОПЫТА  /  SENIOR-РАЗРАБОТЧИК' if ru else '7 YEARS OF EXPERIENCE  /  SENIOR DEVELOPER'
    role='Разработка ПО · Информационная безопасность · Системы и сети' if ru else 'Software development · Cybersecurity · Systems &amp; networks'
    art=f'''<title>Unnamed Rachel — Senior Developer, 7 years of experience</title>
    <defs><linearGradient id="g"><stop stop-color="{c['panel']}"/><stop offset="1" stop-color="{c['bg']}"/></linearGradient>
    <clipPath id="clip"><rect x="1" y="1" width="818" height="202" rx="17"/></clipPath></defs>
    <rect x="1" y="1" width="818" height="202" rx="17" fill="url(#g)" stroke="{c['border']}" stroke-width="2"/>
    <g clip-path="url(#clip)">{dots}
      <path d="M630 204L816 18M662 204L820 46M698 204L820 82" stroke="{c['accent']}" stroke-width="1.2" opacity=".20"/>
      <path d="M636 169h45l17-17h49l25-25h48" fill="none" stroke="{c['accent']}" stroke-width="2" opacity=".8"/>
      <circle cx="636" cy="169" r="3" fill="{c['accent']}"/>
      <circle cx="747" cy="152" r="3" fill="{c['accent']}"/>
    </g>
    <rect x="29" y="32" width="4" height="112" rx="2" fill="{c['accent']}"/>
    <g font-family="Arial, Helvetica, sans-serif">
    <text x="45" y="47" font-size="13" font-weight="700" letter-spacing="2" fill="{c['accent']}">{eyebrow}</text>
    <text x="43" y="104" font-size="48" font-weight="800" letter-spacing="-1.6" fill="{c['text']}">Unnamed Rachel</text>
    <text x="46" y="137" font-size="18" fill="{c['muted']}">{role}</text>
    <text x="46" y="173" font-family="monospace" font-size="14" fill="{c['accent']}">learn(); build(); improve();</text>
    </g>'''
    write('banner-'+('ru-' if ru else '')+theme+'.svg',svg(820,204,art))

FONT={
'U':['10001','10001','10001','10001','10001','10001','01110'],
'N':['10001','11001','11001','10101','10011','10011','10001'],
'A':['01110','10001','10001','11111','10001','10001','10001'],
'M':['10001','11011','10101','10101','10001','10001','10001'],
'E':['11111','10000','10000','11110','10000','10000','11111'],
'D':['11110','10001','10001','10001','10001','10001','11110'],
'_':['00000','00000','00000','00000','00000','00000','11111'],
'R':['11110','10001','10001','11110','10100','10010','10001'],
'C':['01111','10000','10000','10000','10000','10000','01111'],
'H':['10001','10001','10001','11111','10001','10001','10001'],
'L':['10000','10000','10000','10000','10000','10000','11111'],
}

def nickname(theme,c):
    label='UNNAMED_RACHEL'
    columns=len(label)*6+1
    pitch=9; box=7.1; x0=(820-columns*pitch)/2; y0=22
    grid=[]; pixels=[]
    for y in range(9):
        for x in range(columns):
            grid.append(f'<rect x="{x0+x*pitch:.1f}" y="{y0+y*pitch}" width="{box}" height="{box}" rx="1.8" fill="{c["quiet"]}"/>')
    for i,letter in enumerate(label):
        for y,line in enumerate(FONT[letter]):
            for x,v in enumerate(line):
                if v=='1':
                    col=1+i*6+x
                    delay=col*0.055
                    pixels.append(f'<rect class="pixel" style="animation-delay:{delay:.2f}s" x="{x0+col*pitch:.1f}" y="{y0+(1+y)*pitch}" width="{box}" height="{box}" rx="1.8" fill="{c["accent"]}"/>')
    body=f'''<title>UNNAMED_RACHEL — animated pixel nickname</title>
    <style>@keyframes sweep{{0%,100%{{fill:{c['accent']};opacity:.87;}}9%{{fill:{c['hot']};opacity:1;}}18%,96%{{fill:{c['accent']};opacity:.87;}}}} .pixel{{animation:sweep 8s ease-in-out infinite;}} @media(prefers-reduced-motion:reduce){{.pixel{{animation:none;opacity:1}}}}</style>
    <rect x="1" y="1" width="818" height="123" rx="14" fill="{c['bg']}" stroke="{c['border']}" stroke-width="2"/>
    {''.join(grid)}{''.join(pixels)}'''
    write('nickname-'+theme+'.svg',svg(820,125,body))

BADGES=[('python','Py','Python','#7CB8ED'),('cpp','C++','C++','#84B9F8'),('csharp','C#','C#','#C4A7FF'),('javascript','JS','JavaScript','#F1D86F'),('kotlin','Kt','Kotlin','#DBA3F8'),('assembly','ASM','x86/x64 ASM','#78E0B8'),('java','J','Java','#F0A479'),('sourcepawn','SP','SourcePawn','#F0B785')]

def badges():
    for name,mark,label,accent in BADGES:
        w=44+int(len(label)*7.4)
        art=f'''<title>{escape(label)}</title><rect x=".5" y=".5" width="{w-1}" height="29" rx="6" fill="#15242D" stroke="#3D515C"/>
        <rect x="5" y="5" width="30" height="20" rx="4" fill="{accent}"/>
        <text x="20" y="19" text-anchor="middle" font-family="Arial,sans-serif" font-size="10" font-weight="700" fill="#10202A">{escape(mark)}</text>
        <text x="41" y="20" font-family="Arial,sans-serif" font-size="12" font-weight="600" fill="#EFF7F9">{escape(label)}</text>'''
        write(name+'.svg',svg(w,30,art))

if __name__=='__main__':
    for theme,c in THEMES.items(): banner(theme,c);banner(theme,c,ru=True);nickname(theme,c)
    badges()
