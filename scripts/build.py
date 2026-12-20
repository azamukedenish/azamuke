#!/usr/bin/env python3
"""Render the academic website using only the Python standard library."""

from html import escape
import argparse
import json
import os
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT / "data/site.json").read_text())
LAB = SITE["lab"]
PUBLICATIONS = sorted(SITE["publications"], key=lambda publication: publication["year"], reverse=True)
SCHOLAR = SITE["scholar"]
EMAIL = SITE["email"]
BASE = os.environ.get("SITE_URL", "https://www.azamuke.com").rstrip("/")
BASE_PARTS = urlsplit(BASE)
if BASE_PARTS.scheme not in {"http", "https"} or not BASE_PARTS.netloc or BASE_PARTS.query or BASE_PARTS.fragment:
    raise ValueError("SITE_URL must be an absolute HTTP(S) website URL without a query or fragment")
BASE_PATH = BASE_PARTS.path.rstrip("/")


def e(value):
    return escape(str(value), quote=True)


def local_url(path):
    return BASE_PATH + path if path.startswith("/") and not path.startswith("//") else path


def icon(name, size=20):
    paths = {
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
        "moon": '<path d="M20.5 13A8.5 8.5 0 0 1 11 3.5 8.5 8.5 0 1 0 20.5 13Z"/>',
        "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 6 9 7 9-7"/>',
        "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
        "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
        "close": '<path d="m6 6 12 12M6 18 18 6"/>',
        "play": '<path d="m9 5 11 7-11 7Z"/>',
        "book": '<path d="M12 5c-3-2-7-2-10-1v15c3-1 7-1 10 1 3-2 7-2 10-1V4c-3-1-7-1-10 1Zm0 0v15"/>',
        "location": '<path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0Z"/><circle cx="12" cy="10" r="2.5"/>',
        "chevron": '<path d="m8 10 4 4 4-4"/>',
        "check": '<path d="m5 12 4 4L19 6"/>',
        "network": '<circle cx="5" cy="5" r="2.5"/><circle cx="19" cy="7" r="2.5"/><circle cx="8" cy="19" r="2.5"/><path d="m7.5 5.5 9 1M6 7.5l1.5 9m3-1 7-7"/>',
        "lock": '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V6a4 4 0 0 1 8 0v4"/><path d="M12 14v3"/>',
        "spark": '<path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5Z"/>',
    }
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>'


def external(url, label, cls="text-link"):
    return f'<a class="{cls}" href="{e(url)}" target="_blank" rel="noopener noreferrer">{label}<span class="sr-only"> (opens in a new tab)</span></a>'


def video_button(video_id, label, title=None, cls="text-link", content=None):
    if title is None:
        title = next(video['title'] for video in SITE['videos'] if video['id'] == video_id)
    return f'''<button type="button" class="{cls}" data-video-id="{e(video_id)}" data-video-title="{e(title)}"
      aria-label="{e(label)}: {e(title)}" aria-haspopup="dialog" aria-controls="video-player">{content if content is not None else e(label)}</button>'''


def video_dialog():
    return f'''<dialog id="video-player" class="video-dialog" aria-labelledby="video-player-title">
      <div class="video-dialog-header"><div><p class="eyebrow">NOW PLAYING</p><h2 id="video-player-title"></h2></div>
        <button type="button" class="icon-button video-close" aria-label="Close video" autofocus>{icon('close',24)}</button></div>
      <div class="video-player-frame"></div>
    </dialog>'''


def header(active):
    links = [("bio", "About"), ("research", "Research"), ("publications", "Publications"),
             ("teaching", "Teaching"), ("artifacts", "Projects"), ("media", "Media")]
    nav = "".join(f'<a href="{("/#research" if key == "research" else "/" + key + "/")}"'
                  f'{" aria-current=\"page\"" if key == active else ""}>{label}</a>'
                  for key, label in links)
    nav += external(LAB["url"], "Lab", "nav-lab")
    return f'''<a class="skip-link" href="#main">Skip to content</a>
    <header class="site-header"><div class="container header-inner">
      <a class="wordmark" href="/" aria-label="Denish Azamuke home">Denish Azamuke<span>.</span></a>
      <nav id="site-nav" class="site-nav" aria-label="Main navigation">{nav}<a class="mobile-contact" href="#contact">Contact</a></nav>
      <div class="header-actions">
        <button class="icon-button theme-toggle" aria-label="Switch to dark theme" title="Switch theme">{icon("moon")}</button>
        <a class="contact-link" href="#contact">Let’s connect</a>
        <button class="icon-button menu-toggle" aria-label="Open navigation" aria-expanded="false" aria-controls="site-nav">{icon("menu")}</button>
      </div>
    </div></header>'''


def footer():
    return f'''<section id="contact" class="contact-section"><div class="container contact-inner">
      <div><p class="eyebrow">LET’S CONNECT</p><h2>Good research starts<br>with a <em>conversation.</em></h2>
      <p>For research collaborations, speaking invitations,<br class="desktop-break"> and questions about my work, get in touch.</p></div>
      <div class="contact-details"><a class="email-link" href="mailto:{EMAIL}">{icon("mail", 23)}<span>{EMAIL}</span></a>
      <div class="social-links">{external(SCHOLAR, "Google Scholar")}{external(SITE["linkedin"], "LinkedIn")}{external(SITE["x"], "X / Twitter")}{external(LAB["url"], "MakSIL")}</div>
      <p class="location">{icon("location", 18)} Makerere University · Kampala, Uganda</p></div>
    </div></section>
    <footer class="site-footer"><div class="container footer-inner"><span>© 2026 Denish Azamuke</span><span>Computer science. Human purpose.</span><a href="#top">Back to top</a></div></footer>'''


def page(title, description, body, active="", path="/"):
    person = {"@context": "https://schema.org", "@type": "Person", "name": SITE["name"],
              "url": BASE, "image": BASE + "/assets/images/portrait-source.jpg",
              "jobTitle": [SITE["role"], LAB["role"]],
              "affiliation": [{"@type": "Organization", "name": SITE["institution"]},
                              {"@type": "Organization", "name": LAB["name"], "alternateName": LAB["short_name"], "url": LAB["url"]}],
              "sameAs": [SCHOLAR, SITE["linkedin"], SITE["x"]]}
    html = f'''<!doctype html>
<html lang="en" id="top" data-base-path="{e(BASE_PATH)}">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title><meta name="description" content="{e(description)}">
  <meta name="theme-color" content="#f8f7f2"><meta property="og:type" content="website">
  <meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}/assets/images/portrait-source.jpg">
  <link rel="canonical" href="{BASE}{path}"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="/assets/fonts/instrument-serif-regular.ttf" as="font" type="font/ttf" crossorigin>
  <link rel="stylesheet" href="/assets/style.css"><script src="/assets/theme.js"></script>
  <script src="/assets/site.js" defer></script>
  <script type="application/ld+json">{json.dumps(person)}</script>
</head>
<body>{header(active)}<main id="main">{body}</main>{footer()}{video_dialog()}
<div class="toast" role="status" aria-live="polite"></div>
</body></html>'''
    # Rewrite only local URL attributes, leaving external links and fragments intact.
    return re.sub(r'''\b(href|src|poster)=(['"])(/[^'"]*)\2''',
                  lambda match: f'{match[1]}={match[2]}{local_url(match[3])}{match[2]}', html)


def section_heading(kicker, title, link="", label=""):
    return f'<div class="section-heading"><div><p class="eyebrow">{kicker}</p><h2>{title}</h2></div>' + (f'<a class="text-link" href="{link}">{label}</a>' if link else "") + '</div>'


def pub_row(pub, compact=False):
    authors = e(pub["authors"]).replace("Denish Azamuke", "<strong>Denish Azamuke</strong>")
    links = external(pub["url"], "Read paper")
    if pub.get("video"):
        links += video_button(pub["video"], "Watch demo")
    if pub.get("dataset_url"):
        links += external(pub["dataset_url"], "Access dataset")
    links += f'<button class="text-link citation-copy" data-citation="{pub["id"]}" aria-label="Copy citation for {e(pub["title"])}">Copy citation</button>'
    tags = ' · '.join(e(t) for t in pub["topics"])
    content = f'''<div class="publication-copy"><div class="publication-meta"><span>{pub["year"]}</span><span>{e(pub["venue"])}</span></div>
      <h3>{external(pub["url"], e(pub["title"]), "publication-title")}</h3><p class="authors">{authors}</p>
      <p class="publication-summary">{e(pub["summary"])}</p><div class="publication-links">{links}</div></div>'''
    return f'''<article class="publication-row" data-publication data-year="{pub["year"]}" data-topics="{e(' '.join(pub['topics']))}">
      <div class="publication-art"><img src="/assets/illustrations/{pub["art"]}.svg" alt="" width="260" height="190" loading="lazy"><span>{e(tags)}</span></div>{content}</article>'''


def research():
    areas = [
        ("network", "Synthetic data", "Making research possible", "Building realistic transaction data and simulation tools that make sensitive domains accessible to AI and machine learning research."),
        ("lock", "Privacy-enhancing technologies", "Protecting the people in the data", "Exploring differential privacy and privacy-preserving machine learning to balance the usefulness of data with the protection of individuals."),
        ("spark", "AI for societal benefit", "Connecting methods to real needs", "Applying machine learning to financial fraud detection, financial security, and problems grounded in people’s everyday lives."),
    ]
    rows = ''.join(f'<article class="research-area"><div class="research-icon">{icon(i, 29)}</div><p class="eyebrow">{e(sub)}</p><h3>{e(title)}</h3><p>{e(desc)}</p></article>' for i, title, sub, desc in areas)
    return f'<section id="research" class="section research-section"><div class="container">{section_heading("RESEARCH FOCUS", "Useful AI. <em>Human purpose.</em>") }<div class="research-grid">{rows}</div></div></section>'


def lab_feature():
    areas = ''.join(f'<li>{e(area)}</li>' for area in LAB['focus_areas'])
    return f'''<section id="lab" class="section lab-section"><div class="container lab-feature-grid">
      <div class="lab-intro"><p class="eyebrow">MY LAB · {e(LAB['role'])}</p>
        <h2>Makerere Safe<br><em>Intelligence Lab.</em></h2>
        <p>I lead {e(LAB['short_name'])}, where we study how AI can be made safer, more reliable, and more accountable, with African contexts at the centre.</p>
        <p>The lab brings together research on technical safety and the communities, languages, and environments in which AI is used.</p>
        <div class="inline-links">{external(LAB['url'], 'Visit MakSIL', 'button')}{external(LAB['people_url'], 'Meet the lab')}</div>
      </div>
      <div class="lab-focus"><p class="eyebrow">OUR SHARED RESEARCH DIRECTION</p>
        <h3>Safe intelligence.<br>Shared responsibility.</h3><ul>{areas}</ul>
        {external(LAB['research_url'], 'Explore lab research')}
      </div>
    </div></section>'''


def lab_resources():
    resources = ''.join(f'''<article class="lab-resource"><p class="eyebrow">{e(resource['type'])}</p>
      <h3>{e(resource['name'])}</h3><p>{e(resource['summary'])}</p>{external(resource['url'], e(resource['label']))}</article>'''
      for resource in LAB['resources'])
    return f'''<section id="resources" class="section lab-resources"><div class="container">
      {section_heading('DATASETS & SOFTWARE', 'Resources to <em>build on.</em>')}
      <p class="section-description">Datasets and tools shared through {external(LAB['resources_url'], 'MakSIL’s research resources')}.</p>
      <div class="lab-resource-grid">{resources}</div>
    </div></section>'''


def homepage():
    pubs = ''.join(pub_row(p) for p in PUBLICATIONS if p['selected'])
    return f'''<section class="hero container">
      <div class="hero-copy"><p class="eyebrow">RESEARCHER · MAKERERE UNIVERSITY</p>
        <h1>Denish<br> <em>Azamuke.</em></h1>
        <p class="hero-statement">Building useful AI.<br>Protecting the people behind the data.</p>
        <p class="hero-description">I’m a computer scientist working at the intersection of synthetic data, privacy, and machine learning—with a focus on AI for societal benefit.</p>
        <p class="hero-lab">{e(LAB['role'])} at {external(LAB['url'], 'MakSIL')}</p>
        <div class="hero-actions"><a class="button" href="#research">Explore my research</a>{external(SCHOLAR, "Google Scholar", "button button-quiet")}</div>
      </div>
      <div class="hero-portrait"><div class="portrait-frame"><img src="/assets/images/portrait-source.jpg" alt="Denish Azamuke" width="1280" height="595" fetchpriority="high"></div>
        <div class="portrait-caption"><span class="caption-rule"></span><div>Computer scientist. Researcher. Educator.<small>Based in Kampala, Uganda</small></div></div>
        <span class="portrait-note">Research, with people in mind.</span>
      </div>
    </section>
    <div class="affiliation-strip"><div class="container affiliations"><span class="affiliation-label">RESEARCH & EDUCATION</span><span>Makerere University</span><span>AIMS Rwanda</span><span>Google PhD Fellow <small>2023</small></span></div></div>
    {research()}
    {lab_feature()}
    <section class="section publications-section"><div class="container">{section_heading("SELECTED WORK", "Ideas into <em>evidence.</em>", "/publications/", "All publications")}
      <div class="publication-list">{pubs}</div>
    </div></section>
    <section class="section teaching-feature"><div class="container teaching-feature-grid"><div><p class="eyebrow">TEACHING & MENTORSHIP</p><h2>Knowledge grows<br>when it’s <em>shared.</em></h2><p>I teach computer science at Makerere University and supervise graduate and undergraduate research, connecting core methods to practical problems.</p><div class="inline-links"><a class="text-link" href="/teaching/">Explore my teaching</a><a class="text-link" href="/supervision/">Research supervision</a></div></div>
      <div class="teaching-course-preview"><span class="eyebrow">IN THE CLASSROOM</span><a href="/teaching/#mcs-7208"><span>Data Mining<small>MCS 7208 · Graduate</small></span>{icon("book")}</a><a href="/teaching/#csc-1204"><span>Data Structures & Algorithms<small>CSC 1204 · Undergraduate</small></span>{icon("book")}</a><a href="/teaching/#csc-3207"><span>Computer Security<small>CSC 3207 · Undergraduate</small></span>{icon("book")}</a></div>
    </div></section>
    <section class="section about-preview container"><div><p class="eyebrow">A LITTLE BACKGROUND</p><h2>Rooted in Uganda.<br><em>Connected to the world.</em></h2></div><div><p>I hold a PhD in Computer Science from Makerere University and an MSc in Mathematical Sciences from AIMS Rwanda. My work brings privacy-preserving methods to financial data and other settings where access to information matters.</p><a class="text-link" href="/bio/">More about me</a></div></section>'''


def intro(kicker, title, description):
    return f'<section class="page-intro container"><p class="eyebrow">{kicker}</p><h1>{title}</h1><p>{description}</p></section>'


def thesis():
    return '''<section id="thesis" class="thesis-section"><div class="container thesis-grid"><div><p class="eyebrow">DOCTORAL RESEARCH · 2026</p><h2>Privacy without<br>losing <em>possibility.</em></h2></div><div><h3>Differentially Private Synthetic Data Generation for Mobile Money Fraud Detection</h3><p>My PhD research addresses a central challenge in financial machine learning: how can researchers study fraud when real transaction data is sensitive, difficult to access, and highly imbalanced?</p><p>The work develops MoMTSim, a multi-agent-based simulator calibrated using real transaction aggregates, and MoMTSimDP, its differentially private extension. It connects synthetic data generation with fraud detection and visual analysis of transaction patterns.</p><details><summary>Read the thesis overview</summary><div class="details-content"><p>The research evaluates how well synthetic transaction datasets preserve the structure and relationships needed for financial modeling. MoMTSim models interactions among clients, merchants, and banks; its private extension applies the Gaussian mechanism.</p><p>Evaluation includes distributional comparisons and the behavior of machine learning models trained on synthetic data. The work also explores graph-based visual analysis through MoMTLab.</p></div></details></div></div></section>'''


def publications_page():
    years = ''.join(f'<option>{year}</option>' for year in sorted({p['year'] for p in PUBLICATIONS}, reverse=True))
    filters = '''<form class="publication-filters" role="search" aria-label="Search publications"><label class="search-field"><span class="sr-only">Search publications</span>''' + icon("search") + '''<input type="search" name="q" placeholder="Search papers, topics, or authors…" autocomplete="off"></label><label class="year-filter"><span class="sr-only">Publication year</span><select name="year"><option value="all">All years</option>''' + years + '''</select>''' + icon("chevron") + '''</label><fieldset class="topic-filters"><legend class="sr-only">Filter by research topic</legend>''' + ''.join(f'<button type="button" data-topic="{v}" aria-pressed="{str(v=="all").lower()}">{v if v != "all" else "All research"}</button>' for v in ["all", "Synthetic data", "Privacy", "Applied AI"]) + '''</fieldset></form><p class="result-count" role="status" aria-live="polite">''' + f'{len(PUBLICATIONS)} publications' + '''</p>'''
    return intro("PUBLICATIONS", "Ideas, methods, <em>and evidence.</em>", "Research on synthetic data, privacy-preserving machine learning, and financial security.") + f'''<section class="publication-catalog container"><div class="catalog-top"><span>PEER-REVIEWED WORK · {min(p["year"] for p in PUBLICATIONS)}–{max(p["year"] for p in PUBLICATIONS)}</span><div class="catalog-links">{external(SCHOLAR, "Google Scholar")}<a class="text-link" href="/assets/publications.bib" download="denish-azamuke-publications.bib">Download BibTeX</a></div></div>{filters}<div class="publication-list">{''.join(pub_row(p) for p in PUBLICATIONS)}</div><div class="empty-state" hidden><h2>No matching papers.</h2><p>Try a different search or clear the filters.</p><button class="button button-small reset-filters">Clear filters</button></div></section>''' + thesis()


def bio_page():
    return intro("ABOUT ME", "Curiosity, with <em>purpose.</em>", "A computer scientist, researcher, and educator at Makerere University in Uganda.") + f'''<section class="container biography-grid"><div class="bio-photo"><img src="/assets/images/portrait-source.jpg" alt="Denish Azamuke" width="1280" height="595"><p>{icon("location",18)} Kampala, Uganda</p></div><div class="prose"><h2>Hello, I’m Denish.</h2><p>I am a Researcher in the Department of Computer Science at Makerere University. My research interests include synthetic data generation for AI and machine learning, privacy-enhancing technologies, and artificial intelligence for societal benefit.</p><p>I am also the {e(LAB["role"])} of {external(LAB["url"], e(LAB["name"]) + " (MakSIL)")}. Our lab studies AI safety, evaluation, security, and responsible AI, with African languages, communities, and deployment contexts at the centre.</p><p>My work explores how we can make data useful for research while protecting the people it represents. Much of this research is grounded in mobile money: developing simulation tools, privacy-preserving synthetic datasets, and methods for financial fraud detection.</p><p>I received my PhD in Computer Science from Makerere University at its 76th Graduation Ceremony on February 24, 2026. Before that, I completed an MSc in Mathematical Sciences at the African Institute for Mathematical Sciences in Rwanda and a BSc in Computer Science at Makerere.</p><p>Alongside research, I teach graduate and undergraduate computer science courses and supervise student research projects.</p><div class="inline-links">{external(SCHOLAR, "Google Scholar")}{external(SITE["linkedin"], "LinkedIn")}{external(LAB["people_url"], "Meet the MakSIL team")}</div></div></section>
    <section class="section container"><div class="background-grid"><div><p class="eyebrow">EDUCATION</p><h2>The path <em>here.</em></h2><ol class="timeline"><li><span>2026</span><div><h3>PhD, Computer Science</h3><p>Makerere University · Uganda</p></div></li><li><span>2021</span><div><h3>MSc, Mathematical Sciences</h3><p>African Institute for Mathematical Sciences · Rwanda</p></div></li><li><span>2020</span><div><h3>BSc, Computer Science</h3><p>Makerere University · Uganda</p></div></li></ol></div><div><p class="eyebrow">FELLOWSHIPS & SCHOLARSHIPS</p><h2>Support along <em>the way.</em></h2><ol class="timeline"><li><span>2023</span><div><h3>Google PhD Fellowship</h3><p>Three-year fellowship in computer science and related fields</p></div></li><li><span>2020</span><div><h3>AIMS Master’s Scholarship</h3><p>Mathematical Sciences</p></div></li><li><span>2016</span><div><h3>Government of Uganda National Merit Scholarship</h3><p>Three-year undergraduate scholarship</p></div></li></ol></div></div></section>
    <section class="funding-section"><div class="container narrow"><p class="eyebrow">RESEARCH SUPPORT</p><h2>Made possible by <em>collaboration.</em></h2><p>My PhD research was funded by JPMorgan Chase & Company; the Digital Credit Observatory under the Center for Effective Global Action, with support from the Bill & Melinda Gates Foundation; the Google PhD Fellowship Program; and Makerere University.</p></div></section>'''


def teaching_page():
    courses = ''.join(f'''<article id="{c["code"].lower().replace(" ", "-")}" class="course-row"><div><span class="eyebrow">{c["code"]}</span><span class="course-level">{c["level"]}</span></div><div><h2>{e(c["title"])}</h2><p>{e(c["summary"])}</p><span class="course-term">{e(c["term"])}</span></div></article>''' for c in SITE["courses"])
    return intro("TEACHING", "Understanding.<br>Building. <em>Discovering.</em>", "Teaching computer science at Makerere University, from foundational ideas to applied methods.") + f'''<section class="container course-list">{courses}</section><section class="section container teaching-notes"><div><p class="eyebrow">FOR STUDENTS</p><h2>Bring your <em>questions.</em></h2><p>Course registration and materials are provided through Makerere University’s e-learning platform. For questions about course topics, send me an email.</p><a class="text-link" href="mailto:{EMAIL}">Email about a course</a></div><div><p class="eyebrow">BEYOND THE CLASSROOM</p><h2>Research & <em>mentorship.</em></h2><p>Explore the topics I supervise, spanning financial fraud detection, privacy-preserving machine learning, and applied AI.</p><a class="text-link" href="/supervision/">Explore research supervision</a></div></section>'''


def supervision_page():
    projects = ''.join(f'<li><span>{e(s["student"])}</span><p>{e(s["topic"])}</p></li>' for s in SITE["supervision"])
    return intro("RESEARCH SUPERVISION", "Helping ideas<br>become <em>research.</em>", "Graduate and undergraduate research across machine learning, financial security, and privacy.") + f'''<section class="container supervision-section"><div class="section-heading"><div><p class="eyebrow">MSc IN COMPUTER SCIENCE</p><h2>Student research <em>topics.</em></h2></div></div><p class="section-description">A selection of supervised projects, including work on mobile money fraud, language models, and privacy-preserving machine learning.</p><ul class="supervision-list">{projects}</ul></section><section class="section container teaching-notes"><div><p class="eyebrow">UNDERGRADUATE PROJECTS</p><h2>Learning through <em>practice.</em></h2><p>I have supervised five groups of four undergraduate students on topics including credit scoring and machine learning and deep learning approaches to financial fraud detection.</p></div><div><p class="eyebrow">A RESOURCE FOR RESEARCHERS</p><h2>A clearer start<br>to your <em>thesis.</em></h2><p>I developed a customizable LaTeX thesis template to help Makerere University graduate students prepare professional, well-structured theses.</p>{external(SITE["thesis_template"], "Open the Overleaf template")}</div></section>'''


def artifacts_page():
    projects = []
    for p in SITE["projects"]:
        image = f'/assets/images/{p["image"]}' if p.get("image") else f'/assets/illustrations/{p["art"]}.svg'
        alt = p.get("alt", "Conceptual illustration of privacy-preserving data generation")
        links = ''
        if p.get('publication'):
            pub = next(x for x in PUBLICATIONS if x['id'] == p['publication'])
            links += external(pub['url'], 'Read the paper')
        if p.get('video'):
            links += video_button(p['video'], 'Watch demonstration')
        if p['id'] in LAB['project_urls']:
            links += external(LAB['project_urls'][p['id']], 'Project at MakSIL')
        if not links:
            links = f'<a class="text-link" href="mailto:{EMAIL}?subject=MoMTSimAI%20research%20inquiry">Ask about this project</a>'
        projects.append(f'''<article id="{p["id"]}" class="project"><div class="project-image"><a href="{image}" target="_blank" rel="noopener noreferrer" aria-label="View full-size {e(p["name"])} image (opens in a new tab)"><img src="{image}" alt="{e(alt)}" width="1280" height="800" loading="lazy"><span class="project-image-caption">View full image</span></a></div><div class="project-copy"><p class="eyebrow">{e(p["category"])}</p><h2>{e(p["name"])}</h2><p>{e(p["summary"])}</p><div class="inline-links">{links}</div></div></article>''')
    return intro("RESEARCH PROJECTS", "From an idea<br>to something <em>useful.</em>", "Simulation tools, research prototypes, and applied AI grounded in financial services.") + '<section class="container project-list">' + ''.join(projects) + '</section>' + lab_resources()


def media_page():
    cards = []
    for video in SITE['videos']:
        thumbnail = f'''<img src="/assets/images/video-{video['id']}.jpg" alt="" width="480" height="360" loading="lazy"><span class="play-button">{icon('play',27)}</span>'''
        cards.append(f'''<article class="video-card">
          {video_button(video['id'], 'Play', video['title'], 'video-image', thumbnail)}
          <p class="eyebrow">{e(video['type'])} · {e(video['context'])}</p>
          <h2>{e(video['title'])}</h2>{video_button(video['id'], 'Play video', video['title'])}</article>''')
    return intro("TALKS & MEDIA", "Research,<br><em>in conversation.</em>", "Talks, discussions, and demonstrations sharing the ideas behind my work.") + '<section class="container video-grid">' + ''.join(cards) + '</section>'


def bibtex(pub):
    kind = "article" if pub["type"] == "Journal article" else "inproceedings"
    venue_key = "journal" if kind == "article" else "booktitle"
    authors = pub['authors'].replace(' et al.', ' and others').replace(', and ', ' and ').replace(', ', ' and ')
    lines = [f'@{kind}{{azamuke{pub["year"]}{pub["id"].replace("-", "")},',
             f'  title = {{{pub["title"]}}},', f'  author = {{{authors}}},',
             f'  year = {{{pub["year"]}}},', f'  {venue_key} = {{{pub["venue"]}}},',
             f'  url = {{{pub["url"]}}}']
    if pub.get('doi'):
        lines[-1] += ','
        lines.append(f'  doi = {{{pub["doi"]}}}')
    return '\n'.join(lines) + '\n}\n'


def build(output_dir=None, write_root=True):
    output = Path(output_dir) if output_dir is not None else ROOT / 'dist'
    output.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / 'assets', output / 'assets', dirs_exist_ok=True)
    pages = {
        "": ("Denish Azamuke · Computer Scientist & Researcher", "Researcher at Makerere University and Principal Investigator of MakSIL, working on synthetic data, privacy, and AI for societal benefit.", homepage()),
        "bio": ("About · Denish Azamuke", "About Denish Azamuke, Researcher at Makerere University and Principal Investigator of Makerere Safe Intelligence Lab (MakSIL).", bio_page()),
        "publications": ("Publications · Denish Azamuke", "Peer-reviewed publications on synthetic data, differential privacy, and financial fraud detection.", publications_page()),
        "teaching": ("Teaching · Denish Azamuke", "Graduate and undergraduate computer science courses at Makerere University.", teaching_page()),
        "supervision": ("Research Supervision · Denish Azamuke", "Student research projects in machine learning, financial security, and privacy at Makerere University.", supervision_page()),
        "artifacts": ("Research Projects · Denish Azamuke", "MoMTSim, MoMTSimDP, DeepFakesUG, MoMTVisualizer, and MoMTSimAI research projects.", artifacts_page()),
        "media": ("Talks & Media · Denish Azamuke", "Talks, discussions, and research demonstrations by Denish Azamuke.", media_page()),
    }
    for route, (title, description, content) in pages.items():
        directory = output / route
        directory.mkdir(exist_ok=True)
        (directory / "index.html").write_text(page(title, description, content, route, f'/{route}/' if route else '/'))
    citations = {p['id']: f'{p["authors"]} ({p["year"]}). {p["title"]}. {p["venue"]}. {p["url"]}' for p in PUBLICATIONS}
    (output / 'assets/citations.json').write_text(json.dumps(citations, indent=2))
    (output / 'assets/publications.bib').write_text('\n'.join(bibtex(p) for p in PUBLICATIONS))
    not_found = intro('PAGE NOT FOUND', 'A small <em>detour.</em>', 'The page you’re looking for isn’t here. Explore my research or return to the homepage.') + '<div class="container not-found"><a class="button" href="/">Return home</a></div>'
    (output / '404.html').write_text(page('Page not found · Denish Azamuke', 'Return to Denish Azamuke’s academic website.', not_found))
    (output / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: ' + BASE + '/sitemap.xml\n')
    (output / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join('<url><loc>' + BASE + ('/' + route + '/' if route else '/') + '</loc></url>' for route in pages) + '</urlset>\n')
    (output / '.nojekyll').touch()
    stylesheet = output / 'assets/style.css'
    stylesheet.write_text(re.sub(r'''url\((['"])(/[^'"]*)\1\)''',
                                lambda match: f'url({match[1]}{local_url(match[2])}{match[1]})', stylesheet.read_text()))
    if write_root:
        for route in pages:
            directory = ROOT / route
            directory.mkdir(exist_ok=True)
            shutil.copy2(output / route / 'index.html', directory / 'index.html')
        for name in ['404.html', 'robots.txt', 'sitemap.xml']:
            shutil.copy2(output / name, ROOT / name)
        for name in ['citations.json', 'publications.bib']:
            shutil.copy2(output / 'assets' / name, ROOT / 'assets' / name)
    print(f'Built {len(pages)} pages and 404.html in {output} (site URL: {BASE})')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Deployment output directory (default: dist)')
    parser.add_argument('--no-root', action='store_true', help='Write only deployment output, leaving the root HTML untouched')
    args = parser.parse_args()
    build(args.output, write_root=not args.no_root)
