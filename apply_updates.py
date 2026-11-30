"""Apply editable additions after restoring the original site export."""
from pathlib import Path
import shutil
import re
from xml.sax.saxutils import escape


def apply(target, origin):
    root = Path(__file__).resolve().parent
    for name in ('tawhid.html', 'tawhid.css', 'tawhid.js'):
        shutil.copy2(root / name, target / name)
    audio = target / 'audio' / 'tawhid'
    audio.mkdir(parents=True, exist_ok=True)
    for item in root.glob('*_tauhida.mp3'):
        shutil.copy2(item, audio / item.name)
    link = '<a href="/tawhid.html">Единобожие</a>'
    for file in target.glob('*.html'):
        text = file.read_text()
        def add_link(match):
            nav = match.group(0)
            if '/tawhid.html' not in nav:
                nav = nav.replace('</nav>', link + '</nav>')
            if file.name == 'tawhid.html' and 'Разделы библиотеки' in nav:
                nav = nav.replace(link, link.replace('href=', 'aria-current="page" href='))
            return nav
        text = re.sub(r'<nav\b[^>]*>.*?</nav>', add_link, text, flags=re.S)
        if file.name == 'index.html' and 'href="/tawhid.html"><strong>' not in text:
            start = text.index('<div class="home-library-links">')
            end = text.index('</div>', start)
            text = text[:end] + '<a href="/tawhid.html"><strong>Единобожие</strong><span>Шесть аудиолекций о таухиде</span></a>' + text[end:]
            text = text.replace('</head>', '<style>.home-library-links{grid-template-columns:repeat(3,minmax(0,1fr))}@media(max-width:760px){.home-library-links{grid-template-columns:1fr 1fr}}@media(max-width:370px){.home-library-links{grid-template-columns:1fr}}</style></head>')
        if file.name == 'library.html' and 'class="library-tile" href="/tawhid.html"' not in text:
            tile = '<a class="library-tile" href="/tawhid.html"><span class="tile-label">Аудиолекции</span><h2>Единобожие</h2><p>Цикл «Достоинства единобожия (таухида)». Ринат Абу Мухаммад.</p><span class="tile-action">Слушать лекции</span></a>'
            text = text.replace('<div class="library-grid">', '<div class="library-grid">' + tile)
        if file.name == 'credits.html' and 'id="tawhid"' not in text:
            section = '<section id="tawhid"><h2>Единобожие — аудиолекции</h2><p>Цикл «Достоинства единобожия (таухида)», лектор — Ринат Абу Мухаммад. Источник: <a href="https://toislam.ws/aqidah/dostoinstva_edinobozhiya_tauhida" target="_blank" rel="noopener noreferrer">проект «К Исламу»</a>. Аудиофайлы получены из опубликованной источником папки Dropbox и размещены без изменений. Авторство принадлежит правообладателям.</p></section>'
            text = text.replace('<div class="credits-content">', '<div class="credits-content">' + section)
        file.write_text(text)
    sitemap = target / 'sitemap.xml'
    if sitemap.exists():
        text = sitemap.read_text()
        if '/tawhid.html' not in text:
            text = text.replace('</urlset>', f'<url><loc>{escape(origin)}/tawhid.html</loc></url></urlset>')
            sitemap.write_text(text)


if __name__ == '__main__':
    apply(Path(__file__).resolve().parent / '_site', 'https://tskl160oedfwtl-oss.github.io')
