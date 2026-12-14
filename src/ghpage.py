"""Wrap a generated readme.md in GitHub-like markdown-body CSS so it renders as on github.com (local check and preview)."""
import re, sys
RAW = 'https://raw.githubusercontent.com/MSreeGaneshNaik/MSreeGaneshNaik/main/assets/'

GH_WIDTHS = """<style>.page{padding:16px 0}.box{max-width:none;width:max-content;margin:0 auto;border:0}.hd{display:none}
.markdown-body{padding:0;box-sizing:border-box}
@media (min-width:1012px){.markdown-body{width:min(846px,calc(100vw - 434px))}}
@media (min-width:768px) and (max-width:1011px){.markdown-body{width:calc(100vw - 370px)}}
@media (max-width:767px){.markdown-body{width:calc(100vw - 82px)}}</style>"""  # README column widths measured on github.com


def build(md_path, out_path, prefix, gh_widths=False):
    md = re.sub(r'https://raw\.githubusercontent\.com/MSreeGaneshNaik/MSreeGaneshNaik/[^/]+/assets/', prefix, open(md_path).read())
    md = md.replace('src="assets/', f'src="{prefix}')
    md = md.replace('<a href=', '<a target="_blank" rel="noopener" href=')
    page = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>readme.md</title><style>
:root{--bg:#0d1117;--fg:#e6edf3;--bd:#30363d}
:root.light{--bg:#ffffff;--fg:#1f2328;--bd:#d1d9e0}
html,body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}
.page{padding:16px}.box{max-width:879px;margin:0 auto;border:1px solid var(--bd);border-radius:6px}
.hd{padding:8px 16px;border-bottom:1px solid var(--bd);font-size:14px}.hd b{font-weight:600}
.markdown-body{padding:24px}.markdown-body::before{display:table;content:""}.markdown-body::after{display:table;clear:both;content:""}
.markdown-body p{margin:0 0 16px}.markdown-body img{max-width:100%;box-sizing:content-box;background-color:transparent;margin:0}
.markdown-body img[align=right]{padding-left:20px}.markdown-body img[align=left]{padding-right:20px}
@media (max-width:767px){.markdown-body{padding:16px}}
</style><script>try{if(new URLSearchParams(location.search).get('theme')==='light')document.documentElement.classList.add('light')}catch(e){}</script></head>
<body><div class="page"><div class="box"><div class="hd">MSreeGaneshNaik / <b>readme.md</b></div><article class="markdown-body">
''' + md + '''
</article></div></div></body></html>'''
    if gh_widths:
        page = page.replace('</head>', GH_WIDTHS + '</head>')
    open(out_path, 'w').write(page)

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3], len(sys.argv) > 4)
