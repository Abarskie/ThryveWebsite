from pathlib import Path
from html import escape
import re

root = Path(__file__).resolve().parent
services = [
    ('Website Development', 'Website', 'Compare services', 'Choose a package', 'Request a quote'),
    ('App Development', 'App', 'Open the app', 'Pick a time', 'Request a booking'),
    ('Automation', 'Automation', 'Receive an enquiry', 'Save the details', 'Schedule a follow-up'),
    ('SEO', 'SEO', 'Search locally', 'Find a service page', 'Get directions'),
]


def read(key):
    raw = (root / 'content' / (key + '.md')).read_text(encoding='utf-8-sig')
    title, description = raw.splitlines()[:2]
    return (escape(title.removeprefix('Title: ')), escape(description.removeprefix('Description: ')),
            [escape(part.strip(), quote=False) for part in re.split(r'^## ', raw, flags=re.M)])


def filename(name):
    return name.lower().replace(' ', '-') + '.html'


def diagram(active):
    layers = ''
    for i, (_, label, *_) in enumerate(services):
        y = 345 - i * 78
        layers += f"""<g class="layer {'active' if i == active else ''}" transform="translate(215 {y})">
        <use href="#plate" y="14" fill="#122444"/>
        <use href="#plate" fill="url(#glass)"/>
        <path d="M-148 10L-12 78Q0 84 12 78L148 10" fill="none" stroke="#81baff"/>
        <path d="M135 -15h47" stroke-dasharray="3 4" stroke="#92aed5"/>
        <circle cx="135" cy="-15" r="4" fill="white"/>
        <text x="194" y="-9">{label}</text></g>"""
    return f"""<svg class="diagram" viewBox="0 0 550 460" role="img" aria-label="Website, app, automation and search working together">
    <defs>
    <linearGradient id="glass" x2="1" y2="1"><stop stop-color="#568dee" stop-opacity=".65"/><stop offset=".55" stop-color="#152b54" stop-opacity=".94"/><stop offset="1" stop-color="#347bfe"/></linearGradient>
    <path id="plate" d="M-160 -7L-14 -80Q0 -87 14 -80L160 -7Q174 0 160 7L14 80Q0 87 -14 80L-160 7Q-174 0 -160 -7Z" stroke="#75aeff"/>
    </defs>{layers}
    <g transform="translate(215 110) matrix(1 .5 -1 .5 0 -41)" fill="white"><path d="M-43 -24H38V-6H7V32H-12V-6H-43Z"/><path d="M19 5H38V32H19Z"/></g></svg>"""


def page(file, title, description, body):
    action = '#services' if file == 'index.html' else 'index.html#services'
    logo = '<a class="logo" href="index.html"><i aria-hidden="true"></i>Thryve</a>'
    links = ''.join(f'<a href="{filename(name)}">{name}</a>' for name, *_ in services)
    (root / file).write_text(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@800;900&amp;family=Instrument+Sans:wght@400;500;600;700&amp;display=swap">
<link rel="stylesheet" href="style.css">
<script src="site.js" defer></script>
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>
<header>{logo}<button class="menu" aria-expanded="false" aria-controls="navigation" aria-label="Menu">☰</button>
<nav id="navigation" aria-label="Main"><a href="index.html#services">Services</a><a href="index.html#how-it-works">How it works</a><a href="index.html#projects">Projects</a><a href="index.html#about">About</a></nav>
<a class="button" href="{action}">Explore services ↘</a></header>
<main id="main" tabindex="-1">{body}</main>
<footer>{logo}<nav aria-label="Footer">{links}</nav><a href="#top">Back to top ↑</a></footer>
</body></html>""", encoding='utf8')


title, description, blocks = read('home')
intro, projects, needs, systems, testimonials, about, contact = blocks
panels = ''
rows = ''
for i, ((name, label, *steps), part) in enumerate(zip(services, systems.split('### ')[1:], strict=True)):
    file = filename(name)
    summary = part.splitlines()[1]
    flow = '<ol>' + ''.join(f'<li>{step}</li>' for step in steps) + '</ol>'
    rows += f'<a href="{file}"><span>0{i+1}</span>{name}<b>↗</b></a>'
    panels += f"""<details name="services" {'open' if i == 0 else ''}><summary>{name}</summary>
    <p>{summary}</p>{flow}<a class="more" href="{file}">Explore {name} ↗</a></details>"""
    t, d, sections = read(file[:-5])
    lead, question, example, work, quote, prompt = sections
    h, copy, cta = lead.split('\n# ')[1].split('\n\n')
    q, answer = question.split('\n\n')
    subtitle, bullets = example.split('\n\n')
    items = ''.join(f'<li>{line[2:]}</li>' for line in bullets.splitlines())
    other = ''.join(f'<a class="more" href="{filename(n)}">{n} ↗</a>' for n, *_ in services if n != name)
    page(file, t, d, f"""
<section class="hero"><div><small>{name}</small><h1>{h}<em>.</em></h1><p>{copy}</p>
<a class="button" href="#example">See how it works ↓</a></div>{diagram(i)}</section>
<section class="split" id="example"><div><small>Example</small><h2>{subtitle}</h2>{flow}</div>
<div><h3>{q}</h3><p>{answer}</p><ul>{items}</ul></div></section>
<section><h2>More services</h2>{other}</section>""")

journey = [
    ('Search', 'Where’s a salon nearby?', 'Salon found', '⌕'),
    ('Service page', 'What does a cut cost?', 'Service chosen', '≡'),
    ('Booking', 'Is Friday available?', 'Time requested', '▦'),
    ('Follow-up', 'Will I get a reminder?', 'Reminder scheduled', '✓'),
]
states = [
    ('Salon near me', 'Studio Fern · 350 m'),
    ('Cuts &amp; colour', '✓ Signature cut · $55'),
    ('Friday · Pick a time', '✓ Friday · 10:30 AM'),
    ('Reminder pending', '✓ Thursday · 10:30 AM'),
]
cards = ''.join(f"""<li><div class="sample" aria-hidden="true"><div>{before}</div><div>{after}</div></div>
<h3>{label}</h3><p>{question}</p><strong>{result}</strong></li>"""
    for (label, question, result, _), (before, after) in zip(journey, states, strict=True))

concepts = [
    ('Studio Fern', 'A salon website where visitors can compare treatments, see prices and request a time.', 'Studio Fern', 'Cuts &amp; colour', ['Signature cut · $55', 'Gloss treatment · $40', 'Request a time ↗']),
    ('Encore', 'Returning customers can choose their usual appointment and pick a new time in a few taps.', 'Encore', 'Book again', ['Signature cut', 'Friday, 14 May', '10:30 AM   ·   2:00 PM']),
    ('Relay', 'A new enquiry creates a customer record and schedules a reminder for the salon team.', 'Relay / Activity', 'Enquiry received', ['09:10   New message', '09:11   Customer saved', 'Tomorrow   Follow up']),
    ('Local Edit', 'A local search landing page puts opening hours, location and booking details in one place.', 'Local Edit', 'Salon near me', ['Studio Fern', 'Open until 6 PM', 'Get directions ↗']),
]
slides = ''
for i, ((name, *_), (heading, copy, brand, screen, lines)) in enumerate(zip(services, concepts, strict=True)):
    if i == 0:
        preview = '<div>Signature cut <b>$55</b></div><div>Gloss treatment <b>$40</b></div><div>Request a time ↗</div>'
    elif i == 1:
        preview = '<div>Signature cut</div><div>Friday, 14 May</div><div><b>10:30 AM</b> 　2:00 PM</div><div>Request booking</div>'
    elif i == 2:
        preview = ''.join(f'<div><time>{line.split("   ")[0]}</time>{line.split("   ")[1]}</div>' for line in lines)
    else:
        preview = '<div>Studio Fern · 350 m</div><div>Open until 6 PM</div><div>14 Garden Street</div><div>Get directions ↗</div>' 
    slides += f"""<article class="project" aria-label="{heading}">
    <div><small>Concept project / {name}</small><h2>{heading}</h2><p>{copy}</p>
    <a href="{filename(name)}">Explore {name} ↗</a></div>
    <div class="stage" aria-hidden="true"><div class="screen"><b>{brand}</b><h3>{screen}</h3>{preview}</div></div></article>"""

page('index.html', title, description, f"""
<section class="hero"><div><small>Digital solutions for business owners</small>
<h1>Helping businesses <em>Thryve online.</em></h1><p>{intro.splitlines()[4]}</p>
<div class="actions"><a class="button" href="#services">Find your service ↓</a><a class="outline" href="#how-it-works">See how it works ↗</a></div></div>
{diagram(0)}</section>
<div class="strip">{rows}</div>
<div id="how-it-works" class="story"><section class="pin">
<small>How it works</small><h2>From search to booking<em>.</em></h2>
<p>Follow a salon customer from their first search to their appointment reminder.</p>
<ol class="journey">{cards}</ol>
<div class="phases" aria-hidden="true"><b>Questions</b><b>In order</b><b>Connected</b><b>Booked</b></div>
</section></div>
<div id="projects" class="showcase"><section class="pin" aria-label="Concept projects">
<div class="rail">{slides}</div>
<div class="controls" hidden><output>1 / {len(concepts)}</output><progress value="1" max="{len(concepts)}" aria-label="Project position"></progress>
<a href="#services">Skip projects ↓</a><button aria-label="Previous project">←</button><button aria-label="Next project">→</button></div>
</section></div>
<section id="services"><small>Services</small><h2>What would make your day easier?</h2>{panels}</section>
<section id="about" class="split"><div><small>About Thryve Digital Solutions</small><h2>Built for business owners<em>.</em></h2></div><p>{about.splitlines()[2]}</p></section>
<section id="contact"><h2>What would make your day easier?</h2><a class="button" href="#services">Compare services ↑</a></section>""")
