"""Extraction ponctuelle : copie le contenu (<main>) des pages existantes dans src/pages/,
pour que le gabarit commun (en-tête, navigation, pied de page) soit appliqué par build.py.
Aucun contenu n'est supprimé : l'ancienne page d'accueil est conservée dans src/fragments/."""
import re, json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
pages = sorted(p for p in R.glob('*.html'))
for p in pages:
    s = p.read_text(encoding='utf-8')
    title = re.search(r'<title>(.*?)</title>', s, re.S).group(1).strip()
    desc = re.search(r'<meta name="description" content="(.*?)">', s, re.S)
    main = re.search(r'<main[^>]*>(.*)</main>', s, re.S).group(1)
    extra = re.findall(r'(<div class="(?:modal|lb)[^"]*" id="[^"]+".*?</div>\s*</div>)', s[s.find('</main>'):], re.S)
    meta = {"title": title, "description": desc.group(1) if desc else ""}
    if p.name == 'index.html':
        (R/'src/fragments/ancienne-accueil.html').write_text(main, encoding='utf-8')
        for sid, name in [('hommage', 'hommage-tanella-boni'), ('federer', 'federer'), ]:
            m = re.search(r'(<section id="%s".*?</section>)' % sid, main, re.S)
            (R/f'src/fragments/{name}.html').write_text(m.group(1), encoding='utf-8')
        m = re.search(r'(<section class="eth-sec">.*?</section>)', main, re.S)
        (R/'src/fragments/ethiopie-2032.html').write_text(m.group(1), encoding='utf-8')
        m = re.search(r'(<section class="rvx">.*?</section>)', main, re.S)
        (R/'src/fragments/revue-accueil.html').write_text(m.group(1), encoding='utf-8')
        continue
    after = s[s.find('</footer>'):]
    tail = re.sub(r'<script.*?</script>|<div id="gt"></div>|</body>|</html>', '', after[len('</footer>'):], flags=re.S).strip()
    (R/f'src/pages/{p.stem}.html').write_text(
        '<!--META ' + json.dumps(meta, ensure_ascii=False) + ' -->\n' + main.strip() + ('\n<!--APRES-->\n' + tail if tail else '') + '\n',
        encoding='utf-8')
    print(p.name, len(main), 'après:', len(tail))
