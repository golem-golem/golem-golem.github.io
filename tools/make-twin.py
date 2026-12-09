#!/usr/bin/env python3
"""Собирает сайт-близнец в папке lichno/ из страниц основного сайта.

Близнец: https://golem-golem.github.io/lichno/
- главная близнеца — страница «Индивидуальное ведение» (личная работа);
- на странице курса нет записи и оплаты: «поток уже идёт, о новом объявлю позже»;
- картинки, стили и скрипты общие с основным сайтом (../img, ../assets).

После правок основного сайта запустить из корня репозитория:  python3 tools/make-twin.py
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'lichno')
SITE = 'https://golem-golem.github.io/'


def common(s, own, canonical):
    # общие файлы — из папки основного сайта
    s = re.sub(r'((?:src|href)=")(assets|img|video)/', r'\1../\2/', s)
    # «Индивидуальное ведение» в близнеце — это его главная
    s = s.replace('href="vedenie.html"', 'href="index.html"')
    # адрес страницы для превью в мессенджерах и канонический адрес
    s = re.sub(r'<meta property="og:url" content="[^"]*">',
               '<meta property="og:url" content="%slichno/%s">' % (SITE, own), s)
    s = s.replace('<meta property="og:url"',
                  '<link rel="canonical" href="%s%s">\n<meta property="og:url"' % (SITE, canonical), 1)
    return s


def must(s, old, new):
    assert s.count(old) == 1, 'не найдено ровно один раз: ' + old[:70]
    return s.replace(old, new)


def cut(s, start, end, new):
    a = s.index(start); b = s.index(end, a) + len(end)
    return s[:a] + new + s[b:]


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


def write(name, s):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        f.write(s)


# главная близнеца = личная работа
v = common(read('vedenie.html'), '', 'vedenie.html')
write('index.html', v)

# библиотека
write('biblioteka.html', common(read('biblioteka.html'), 'biblioteka.html', 'biblioteka.html'))

# курс без записи и оплаты
k = common(read('kurs.html'), 'kurs.html', 'kurs.html')
k = re.sub(r'<div class="subtitle">[^<]*поток в Telegram · семь недель</div>',
           '<div class="subtitle">поток в Telegram · семь недель</div>', k)
# факты: вместо дат оплаты, первого урока и цены — «поток идёт»
k = re.sub(r'\s*<div><dt>Оплата</dt>.*?</div>', '', k, count=1)
k = re.sub(r'\s*<div><dt>Первый урок[^<]*</dt>.*?</div>', '', k, count=1)
k = re.sub(r'\s*<div><dt>Стоимость</dt>.*?</div>', '', k, count=1)
k = must(k, '<dl class="facts">',
         '<dl class="facts">\n        <div><dt>Сейчас</dt><dd>поток уже идёт — о новом потоке объявлю позже</dd></div>')
# кнопка записи под «Узнать про курс»
k = cut(k, '<div class="actions">\n          <a class="btn" href="#zapis">', '</div>', '')
# «Как участвовать»: без кнопки оплаты и без даты
k = re.sub(r'<li><p>Кнопка «Записаться на поток»[^<]*</p></li>',
           '<li><p>Когда открывается запись на поток, оплата проходит в Tribute.</p></li>', k, count=1)
k = re.sub(r'<li><p>[^<]*выходит первый урок:',
           '<li><p>В день старта выходит первый урок:', k, count=1)
# блок записи → сообщение о потоке
k = cut(k, '<section class="sheet-section" id="zapis"', '</section>', '''<section class="sheet-section" id="zapis" aria-labelledby="enrol-title">
        <h2 class="section-title" id="enrol-title">Новый поток</h2>
        <div class="exlibris">
          <div class="exlibris-inner">
            <div class="price price--words">Поток уже идёт</div>
            <div class="price-sub">О новом потоке я объявлю позже.</div>
            <p class="pay-note">А пока можно поработать со мной лично.</p>
            <a class="link-arrow" href="index.html" data-transition>Личная работа со мной →</a>
          </div>
        </div>
      </section>''')
assert 'tribute.tg' not in k and 'Записаться на поток</a>' not in k
write('kurs.html', k)
print('lichno/: index.html, kurs.html, biblioteka.html — готово')
