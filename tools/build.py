#!/usr/bin/env python3
"""SOLUTIONS BY MIL — static site generator.   Run:  python3 tools/build.py

Writes the 8 HTML pages into the site root from shared templates, so the header, footer and
navigation can never drift between pages. Output is plain static HTML (no build step is needed to host it).

Conventions
- Write copy as plain HTML. Use &amp; for ampersands inside body copy.
- Titles, descriptions and nav labels are passed as RAW text (a plain "&") and escaped once, in head()/nav code.
- After writing, lint() fails the build on double-escaped text, leftover review flags, stray prices,
  and internal links or #anchors that do not resolve.
"""
import os, re, sys, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

# ---------- owner-approved facts (single source of truth) ----------
BRAND = "SOLUTIONS BY MIL"
MIL_URL = "https://ft-arpiit.github.io/MIL/"
LINKEDIN = "https://www.linkedin.com/in/arpitgupta-tech/"      # founder's PERSONAL profile, not a company page
EMAIL, PHONE_TEL, PHONE_TXT = "mil.buildss@gmail.com", "+918853792880", "+91 88537 92880"
WA = "https://wa.me/918853792880"
YEAR = datetime.date.today().year
CHECKED = "4 December 2026"                                      # date the research figures were checked against sources

PRICING = ("Every project is different. Pricing is determined through a project-specific quotation "
           "based on your requirements, scope and deliverables.")
GEM_DISCLAIMER = ("SOLUTIONS BY MIL is an independent consultancy service. It is not affiliated with, endorsed by "
                  "or acting on behalf of the Government of India or GeM. No procurement, tender, bid or order outcome is guaranteed.")

NAV = [("index.html", "Home", "home"), ("digital-solutions.html", "Digital Solutions", "digital"),
       ("business-solutions.html", "Business Solutions", "business"), ("graphics-design.html", "Graphics & Design", "design"),
       ("gem-consultancy.html", "GeM Consultancy", "gem"), ("research.html", "Research & Reports", "research"),
       ("about.html", "About MIL", "about"), ("contact.html", "Contact", "contact")]
SERVICES = [n for n in NAV if n[2] in ("digital", "business", "design", "gem")]
SECONDARY = [n for n in NAV if n[2] in ("research", "about")]
SVC_OPTIONS = [("digital", "Digital Solutions"), ("business", "Business Solutions"), ("design", "Graphics & Design"),
               ("gem", "GeM Consultancy"), ("multiple", "More than one service"), ("other", "Something else / not sure yet")]

# ---------- small helpers ----------
def ext(url, label, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="{url}" target="_blank" rel="noopener noreferrer">{label}<span class="sr"> (opens in a new tab)</span></a>'

def btn(label, href, kind="", external=False):
    t = ' target="_blank" rel="noopener noreferrer"' if external else ""
    sr = '<span class="sr"> (opens in a new tab)</span>' if external else ""
    return f'<a class="btn {kind}" href="{href}"{t}>{label}{sr}<span class="arr" aria-hidden="true">→</span></a>'

def ul(items, cls="list"):
    return f'<ul class="{cls}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

def sec(inner, kicker="", h2="", lead="", cls="", sid="", narrow=False):
    hd = ""
    if kicker or h2:
        hd = ('<div class="head rv">' + (f'<p class="kicker">{kicker}</p>' if kicker else "") + (f"<h2>{h2}</h2>" if h2 else "")
              + (f'<p class="lead">{lead}</p>' if lead else "") + "</div>")
    return f'<section class="sec {cls}"{f" id={chr(34)}{sid}{chr(34)}" if sid else ""}><div class="wrap{" narrow" if narrow else ""}">{hd}{inner}</div></section>\n'

def sub_hero(kicker, h1, lead, actions=""):
    return (f'<section class="hero sub"><div class="wrap"><p class="kicker rv">{kicker}</p><h1 class="rv">{h1}</h1>'
            f'<p class="lead rv">{lead}</p>' + (f'<div class="row rv">{actions}</div>' if actions else "") + "</div></section>\n")

def note(inner, cls=""):
    return f'<div class="note rv {cls}">{inner}</div>'

def cta_band(h2="Let’s Discuss Your Project.", lead=None, svc=None):
    lead = lead or "Tell us what you are building or need help with. We talk through your requirements first, then prepare a quotation."
    href = "contact.html" + (f"?s={svc}" if svc else "")
    return (f'<section class="sec dark cta"><div class="wrap"><div class="rv"><h2>{h2}</h2><p class="lead">{lead}</p>'
            f'<div class="row">{btn("Let’s Discuss Your Project", href, "primary")}{btn("Email us", f"mailto:{EMAIL}")}</div>'
            f'<p class="small fine">{PRICING}</p></div></div></section>\n')

# ---------- page shell ----------
def head(title, desc, page):
    nav_main = "".join(
        f'<a href="{h}"{" aria-current=page" if k == page else ""}>{E(l)}</a>' for h, l, k in SERVICES + SECONDARY
    ) + f'<a class="cta" href="contact.html"{" aria-current=page" if page == "contact" else ""}>Contact</a>'
    drawer = ('<p class="dh">Services</p>' + "".join(f'<a href="{h}"{" aria-current=page" if k == page else ""}>{E(l)}</a>' for h, l, k in [NAV[0]] + SERVICES)
              + '<p class="dh">Company</p>' + "".join(f'<a href="{h}"{" aria-current=page" if k == page else ""}>{E(l)}</a>' for h, l, k in SECONDARY + [NAV[7]]))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0b0b0b"><title>{E(title)}</title><meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:site_name" content="{E(BRAND)}">
<link rel="icon" type="image/png" sizes="64x64" href="assets/img/favicon-64.png"><link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css">
<script>document.documentElement.classList.add('js');setTimeout(function(){{if(!window.__milOk)document.documentElement.classList.remove('js')}},1500);</script>
</head>
<body data-page="{page}">
<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="nav-in">
<a class="brand" href="index.html"{" aria-current=page" if page == "home" else ""} aria-label="{E(BRAND)} — home"><img class="logo-plate" src="assets/img/logo-mil-plate.png" width="762" height="260" alt="MIL logo"><span class="brand-t">{E(BRAND)}</span></a>
<nav class="links" aria-label="Main navigation">{nav_main}</nav>
<button class="burger" type="button" aria-expanded="false" aria-controls="drawer" aria-label="Open menu"><i></i></button>
</div></header>
<nav class="drawer" id="drawer" aria-label="Mobile navigation">{drawer}</nav>
'''

def foot():
    pages = "".join(f'<li><a href="{h}">{E(l)}</a></li>' for h, l, k in NAV)
    return f'''<footer><div class="wrap"><div class="fgrid">
<div><img class="logo-plate" src="assets/img/logo-mil-plate.png" width="762" height="260" alt="MIL logo" loading="lazy"><p class="fbrand"><strong>{E(BRAND)}</strong><br>Digital, business, design and GeM support for startups and growing businesses.</p></div>
<div><p class="fh">Pages</p><ul>{pages}</ul></div>
<div><p class="fh">Contact</p><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="tel:{PHONE_TEL}">{PHONE_TXT}</a></li><li>{ext(WA, "WhatsApp")}</li><li>{ext(MIL_URL, "MIL website")}</li><li>{ext(LINKEDIN, "Arpit Gupta on LinkedIn")} <span class="fine">(founder’s personal profile)</span></li></ul></div>
</div>
<div class="disc"><p><strong>GeM consultancy.</strong> {GEM_DISCLAIMER}</p>
<p><strong>No guaranteed outcomes.</strong> Digital, business and design work can support how you present and run your business, but results depend on your market, offering and execution. We do not guarantee growth, customers, contracts or funding. {PRICING}</p>
<p><strong>Privacy.</strong> This website does not run accounts, analytics or tracking scripts, and its enquiry form does not send your details to a server: it opens your own email app with the details filled in. Anything you choose to email us is used to respond to your enquiry. Fonts are loaded from Google Fonts.</p>
<p>© {YEAR} {E(BRAND)}. All rights reserved.</p></div></div></footer>
<script src="assets/js/site.js" defer></script>
</body></html>'''

def page(title, desc, key, body):
    return head(title, desc, key) + '<main id="main">' + body + "</main>" + foot()

def faqs(items):
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items)

FAQ = {
 "general": [
  ("What is SOLUTIONS BY MIL?", "A digital and business solutions provider with a particular focus on helping emerging businesses. We offer four things: digital solutions, business solutions, graphics &amp; design and independent GeM consultancy."),
  ("Who do you work with?", "Early-stage startups and small businesses are our main focus. We also work with local shops and businesses, SMEs, manufacturers, sellers and vendors using GeM, students and aspiring entrepreneurs, established businesses, and NGOs and social organisations."),
  ("Do I need technical knowledge?", "No. We explain options in plain language and work through your requirements with you."),
  ("How do I get started?", "Send an enquiry through the form, or contact us by email, phone or WhatsApp, with a short description of your business and what you need. We start with a conversation about your requirements."),
  ("How is pricing decided?", PRICING + " We do not publish fixed prices."),
  ("Can I combine services?", "Yes. You can enquire about more than one service, and we will discuss how they fit together in one scope."),
  ("Can I request something custom?", "Yes. If your need does not fit neatly into one category, describe it and we will tell you honestly whether and how we can help."),
  ("Do you guarantee results?", "No. We do not guarantee growth, customers, contracts, funding or any other business outcome. We commit to doing the agreed work carefully and communicating clearly.")],
 "digital": [
  ("Why does my business need a website?", "A website gives customers one reliable place to learn what you do, see your offering and contact you. It can support visibility and credibility; it does not guarantee sales."),
  ("What type of website is right for me?", "It depends on what you need: a business website, portfolio, landing page, product showcase, digital catalogue or online store. We help you choose a scope that fits."),
  ("Can you build an online store?", "Yes, we can discuss e-commerce websites and online stores, product presentation and catalogue structure according to your requirements."),
  ("Can you build custom software or internal tools?", "Yes. Web applications, business dashboards, internal tools and workflow automation can be scoped around how your business works."),
  ("Can you improve my existing website?", "Yes. We can review it and discuss redesign or improvements to structure, content, design, responsiveness or functionality."),
  ("Do you provide hosting?", "We help you set up deployment and hosting on third-party platforms. We do not operate our own hosting infrastructure and cannot guarantee a hosting provider’s availability or uptime."),
  ("Do you offer maintenance and support?", "Yes. Website maintenance, updates and ongoing technical support can be agreed as part of your project."),
  ("How long does a project take?", "It depends on scope, how ready your content is, feedback cycles and the features required. A timeline is discussed in your proposal.")],
 "business": [
  ("What business documents can you help with?", "Business profiles, company introductions, proposals, business plans, startup documentation, process documentation, quotation and invoice templates, and general administrative documentation."),
  ("Can you write my business plan?", "We offer business plans and planning assistance: helping you structure, draft and refine. You remain responsible for your business decisions and for the facts, figures and projections in the document."),
  ("Can you prepare a pitch deck?", "Yes. Business presentations and pitch decks are part of this service, and design support is available under Graphics &amp; Design."),
  ("Do you guarantee funding, contracts or growth?", "No. We do not guarantee growth, customers, contracts or investment, and a well-prepared document does not guarantee any of them."),
  ("Do you do lead generation, outreach or manage operations?", "No. Our business support is limited to the documentation, planning, presentation and consultation services listed on this page. We do not run lead generation, contact prospects on your behalf or manage business operations.")],
 "design": [
  ("What design work can I request?", "Brand identity and stationery, marketing and promotional design, business and product collateral, and presentations. The full list is on this page."),
  ("Do you design presentations and pitch decks?", "Yes. Business presentations, PPT design, presentation templates and pitch decks are all included."),
  ("Can you create a consistent brand identity?", "Yes. We can discuss logo and identity needs, where the brand will be used, and the materials you need so everything looks consistent."),
  ("Will I get files I can use?", "Final deliverables, formats and the number of revision rounds are agreed in your scope before work begins, including print-ready design files where needed.")],
 "gem": [
  ("What is GeM?", "Government e-Marketplace (GeM) is India’s public procurement platform. Check the official platform for current rules and requirements."),
  ("Are you connected to GeM or the government?", "No. " + GEM_DISCLAIMER),
  ("Who can register as a seller?", "Eligibility depends on current official rules, your seller type and the categories involved. Check the official GeM requirements for your situation."),
  ("How can you help?", "We provide independent guidance on seller registration, profile set-up, listings and catalogues, documentation, platform navigation and the bid and order processes."),
  ("Who controls my GeM account?", "You do. We explain, organise and guide; official declarations and submissions remain your responsibility."),
  ("Do you guarantee tenders, bids or orders?", "No. No procurement, tender, bid or order outcome is guaranteed. Results depend on eligibility, competition, pricing, compliance and the buyer’s decision.")],
 "research": [
  ("Does SOLUTIONS BY MIL publish its own research?", "Not yet. Every figure on this page comes from the third-party source named beside it. MIL-authored publications will be listed only once they exist."),
  ("Why do some figures carry caveats?", "Because the source itself has limits: estimates, subscription counts that are not unique people, or a survey sample that is not statistically representative. We state those limits next to each figure.")],
}

# ---------- service page factory ----------
def service(key, fname, num, title, desc, lead, cats, good_title, good, faqkey, extra_top="", extra_mid="", cat_cols="g2"):
    b = sub_hero(f"Pillar {num} of 04", E(title), lead,
                 btn("Discuss this service", f"contact.html?s={key}", "primary") + btn("See how we work", "index.html#how-we-work"))
    b += extra_top
    cards = "".join(f'<article class="card rv"><span class="idx">{i+1:02d}</span><h3>{c[0]}</h3>' + (f"<p>{c[2]}</p>" if len(c) > 2 and c[2] else "") + ul(c[1]) + "</article>" for i, c in enumerate(cats))
    b += sec(f'<div class="grid {cat_cols}">{cards}</div>', "What’s included", f"{E(title)}, by category.", "Scope, deliverables and timeline are agreed with you before work begins.", cls="alt")
    b += extra_mid
    b += sec(note(good), "Good to know", good_title)
    b += sec(f'<div id="faq-list" class="faq">{faqs(FAQ[faqkey])}</div>', "Questions", "Common questions", cls="alt")
    b += cta_band(svc=key)
    return fname, page(f"{title} — {BRAND}", desc, key, b)

PAGES = {}

# ---------- visual samples for the capability-preview strip (illustrative only) ----------
def preview(label, title, text, visual):
    return (f'<article class="card prev rv"><div class="pv" aria-hidden="true">{visual}<span class="pv-tag">{label}</span></div>'
            f'<h3>{title}</h3><p>{text}</p></article>')

V_WEB = ('<div class="m-web"><div class="m-bar"><i></i><i></i><i></i></div><div class="m-body"><div class="m-nav"><b></b><s></s><s></s><s></s></div>'
         '<div class="m-h"></div><div class="m-h short"></div><div class="m-p"></div><div class="m-btn"></div>'
         '<div class="m-tiles"><u></u><u></u><u></u></div></div></div>')
V_DOC = ('<div class="m-slide"><div class="m-title">Business proposal</div><div class="m-rule"></div><div class="m-cols"><div><i></i><i></i><i></i><i class="s"></i></div>'
         '<div class="m-blocks"><u></u><u></u><u></u></div></div></div>')
V_CARD = ('<div class="m-cards"><div class="m-card dk"><b>YOUR BUSINESS</b><span>Tagline goes here</span></div>'
          '<div class="m-card lt"><b>Name Surname</b><span>Role · Business name</span><span>email · phone</span></div></div>')
V_GEM = ('<div class="m-sheet"><div class="m-img"></div><div class="m-lines"><b>Product name</b><i></i><i></i><i class="s"></i>'
         '<div class="m-row"><span>Specification</span><span>—</span></div><div class="m-row"><span>Unit</span><span>—</span></div><div class="m-row"><span>Category</span><span>—</span></div></div></div>')

# ================= HOME =================
def home():
    b = f'''<section class="hero"><div class="wrap hero-grid"><div>
<p class="kicker rv">{E(BRAND)}</p>
<h1 class="rv">Helping startups and businesses turn <em>ideas into solutions.</em></h1>
<p class="lead rv">A complete digital and business solutions provider, with a particular focus on emerging businesses: websites and software, business documents, design, and independent GeM consultancy in one place.</p>
<div class="row rv">{btn("Let’s Discuss Your Project", "contact.html", "primary")}{btn("Explore our services", "#pillars")}</div></div>
<nav class="index rv" aria-label="The four service pillars"><p class="kicker">Four pillars</p><ol>
<li><a href="digital-solutions.html"><span>01</span><b>Digital Solutions</b><i aria-hidden="true">→</i></a></li>
<li><a href="business-solutions.html"><span>02</span><b>Business Solutions</b><i aria-hidden="true">→</i></a></li>
<li><a href="graphics-design.html"><span>03</span><b>Graphics &amp; Design</b><i aria-hidden="true">→</i></a></li>
<li><a href="gem-consultancy.html"><span>04</span><b>GeM Consultancy</b><i aria-hidden="true">→</i></a></li></ol></nav></div></section>
'''
    pill = [("01", "Digital Solutions", "Websites, online stores, web applications and business software, built around how your business actually works.", "digital-solutions.html", ["Websites", "Online stores", "Web apps", "Workflow automation"]),
            ("02", "Business Solutions", "Business profiles, proposals, plans, pitch decks and documentation: clear, professional material that presents your business well.", "business-solutions.html", ["Business plans", "Proposals", "Pitch decks", "Consultation"]),
            ("03", "Graphics &amp; Design", "Brand identity, marketing creatives, product collateral and presentation design that keep your business looking consistent.", "graphics-design.html", ["Logos &amp; identity", "Marketing design", "Packaging &amp; labels", "Presentations"]),
            ("04", "GeM Consultancy", "Independent guidance on seller registration, catalogues, documentation and bidding on the Government e-Marketplace.", "gem-consultancy.html", ["Registration help", "Catalogues", "Documentation", "Bid guidance"])]
    cards = "".join(f'<a class="card pillar rv" href="{u}"><span class="idx">{n}</span><h3>{t}</h3><p>{d}</p><div class="tags">{"".join(f"<span class=tag>{x}</span>" for x in tg)}</div><span class="more">Explore <span aria-hidden="true">→</span></span></a>' for n, t, d, u, tg in pill)
    b += sec(f'<div class="grid g2">{cards}</div>', "What we do", "Four service pillars, equally important.", "Pick one, or combine them. Each has its own page, scope and limits.", sid="pillars", cls="alt")

    aud = ["Early-stage startups", "Small businesses", "Local shops and businesses", "SMEs", "Manufacturers, sellers and vendors using GeM", "Students and aspiring entrepreneurs", "Established businesses", "NGOs and social organisations"]
    b += sec('<div class="split"><div class="rv"><p class="lead flush">Our main focus is <strong>early-stage startups and small businesses</strong>: people who have the idea, the product or the skill, and need practical help presenting, building and navigating.</p>'
             '<p class="muted">We also work with the organisations listed here. If you are not sure whether you fit, ask.</p></div>'
             + '<ul class="list cols rv">' + "".join(f"<li>{a}</li>" for a in aud) + "</ul></div>", "Who we help", "Built for businesses that are just getting going.")

    prob = [("Limited digital visibility", "Potential customers may not find you when they search. Word of mouth is valuable, but it does not reach everyone looking for what you offer."),
            ("No central, professional identity", "Scattered details, outdated listings or no official website make it hard for customers to understand what you do and how to reach you."),
            ("Documents that don’t do you justice", "A proposal, profile or pitch that is unclear or inconsistent can cost you trust before the conversation even starts."),
            ("Technology without a clear plan", "Too many tools, unclear choices and manual work can make routine processes slower and harder to manage."),
            ("Unfamiliar procurement processes", "Government marketplace opportunities can feel hard to approach when registration, catalogues and bid conditions are new."),
            ("Customer friction", "If customers cannot quickly find your information, see your offering or make an enquiry, they may move on.")]
    b += sec('<div class="grid g3">' + "".join(f'<article class="card rv"><span class="idx">{i+1:02d}</span><h3>{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(prob)) + "</div>"
             + note("<strong>No guarantees.</strong> A clearer presence and better material support visibility and communication. Results depend on your market, offering and execution; no growth, customers or revenue are guaranteed."),
             "Why it matters", "Good businesses can still be hard to find.", "The challenge is not always the quality of what you offer. Sometimes it is how easily people can find it, understand it and reach you.", cls="alt")

    prev = (preview("Concept Demonstration", "A business website", "A concept layout showing how a clean business landing page can be structured.", V_WEB)
            + preview("Capability Preview", "A business proposal", "A preview of how a proposal or pitch deck can be laid out for clarity.", V_DOC)
            + preview("Sample Design", "Visiting cards", "A sample stationery design using placeholder names, to show style and layout.", V_CARD)
            + preview("Capability Preview", "A GeM catalogue sheet", "A preview of how product information can be organised for a catalogue listing.", V_GEM))
    b += sec(f'<div class="grid g4 previews">{prev}</div>' + note("<strong>Illustrative samples only.</strong> These were created to show what SOLUTIONS BY MIL can make. They use placeholder text, are not client projects, and imply no client, result or endorsement."),
             "Capability previews", "A look at what we can create.", "Samples and concepts, clearly labelled, so you can judge style and approach before you get in touch.")

    stats = [("6.3 billion", "people estimated to use the Internet worldwide in 2026", "ITU, Facts and Figures 2026"),
             ("1,114.17 million", "internet subscriptions in India at the end of June 2026", "TRAI, via PIB"),
             ("24,161.69 crore", "UPI transactions in India in FY 2025–26", "PIB"),
             ("53.8%", "of 7,835 surveyed Indian MSMEs had adopted at least one digital tool", "India SME Forum / Meta (survey sample, not all MSMEs)")]
    b += sec('<div class="stats">' + "".join(f'<div class="stat rv"><b>{v}</b><p>{l}</p><span class="src">{s}</span></div>' for v, l, s in stats) + "</div>"
             + f'<div class="row rv">{btn("See sources and context", "research.html")}</div>'
             + '<p class="src rv">Third-party published figures, checked against their sources. They are not MIL research and not a promise of results.</p>',
             "Research highlights", "The context businesses are working in.", "A few verified figures on digital adoption, each linked to its source on the Research &amp; Reports page.", cls="alt")

    steps = [("First conversation", "We start by talking about your business, your idea and what you want to achieve."),
             ("Understanding requirements", "We ask questions, review any material you already have and note what is needed."),
             ("Defining scope and direction", "We agree what will be done, what you will receive and the approach that fits your business."),
             ("Project proposal and quotation", "You receive a proposal and a project-specific quotation based on the agreed scope and deliverables."),
             ("Build or consultancy", "We carry out the agreed work, keep you updated and take your feedback along the way."),
             ("Review and handover", "You review the work, we make the agreed refinements and hand over the final deliverables."),
             ("Continued support where agreed", "If ongoing support or maintenance is part of your agreement, we keep helping after handover.")]
    b += (f'<section class="sec" id="how-we-work"><div class="wrap how"><div class="head rv"><p class="kicker">How we work</p><h2>From first conversation to handover.</h2>'
          f'<p class="lead">A clear, step-by-step process, explained in plain language.</p>{note("<strong>On pricing.</strong> " + PRICING)}</div>'
          '<ol class="steps">' + "".join(f'<li class="rv"><span>{i+1:02d}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for i, (t, d) in enumerate(steps)) + "</ol></div></section>\n")

    b += sec('<div class="founder"><figure class="rv"><img src="assets/img/founder.jpg" width="900" height="900" loading="lazy" alt="Portrait of Arpit Gupta, founder of SOLUTIONS BY MIL">'
             '<figcaption><strong>Arpit Gupta</strong>Founder, SOLUTIONS BY MIL</figcaption></figure>'
             '<div class="rv"><h2>The person behind it.</h2><p class="lead flush">I’m Arpit Gupta, an Electronics and Communication Engineering undergraduate who enjoys turning ideas into practical technology, from software and web platforms to embedded prototypes.</p>'
             '<p>I started SOLUTIONS BY MIL to bring a practical, business-minded approach to digital solutions, business support, design and independent GeM consultancy, so that emerging businesses can present themselves clearly and move forward with confidence.</p>'
             f'<div class="row">{btn("Read the full story", "about.html#founder")}{btn("Arpit on LinkedIn", LINKEDIN, "", True)}</div></div></div>',
             "Founder", "", cls="alt")

    b += sec('<div class="grid g2">' + note(f"<strong>GeM consultancy is independent.</strong> {GEM_DISCLAIMER}") + note("<strong>No guaranteed outcomes.</strong> Results depend on your market, offering, eligibility, competition, pricing, compliance and execution. Scope and quotation are agreed before work begins, and third-party research here is labelled as such.") + "</div>",
             "Our commitments", "What we will and won’t promise.")
    b += cta_band()
    return "index.html", page(f"{BRAND} — Digital, Business, Design & GeM Support", "Helping startups and businesses turn ideas into solutions: digital solutions, business solutions, graphics & design and independent GeM consultancy.", "home", b)
PAGES["home"] = home()

# ================= SERVICE PAGES =================
PAGES["digital"] = service("digital", "digital-solutions.html", "01", "Digital Solutions",
  "Business websites, online stores, web applications, custom software, UI/UX design, maintenance and deployment support from SOLUTIONS BY MIL.",
  "Websites, online stores and business software that help you present your business and work more smoothly, scoped to what you actually need.",
  [("Websites &amp; storefronts", ["Business websites", "Portfolio websites", "Landing pages", "E-commerce websites and online stores", "Product showcases", "Digital catalogues"]),
   ("Applications &amp; software", ["Web applications", "Custom business software", "Business dashboards", "Internal tools", "Workflow automation"]),
   ("Design &amp; improvement", ["UI/UX design", "Website redesign and improvement", "Website maintenance and updates"]),
   ("Launch &amp; support", ["Third-party deployment and hosting setup", "Ongoing technical support"], "Help getting live and staying running.")],
  "Hosting, deployment and outcomes",
  "<strong>Third-party hosting.</strong> We help you set up deployment and hosting on third-party platforms of your choice. We do not operate our own hosting infrastructure and cannot guarantee a hosting provider’s availability. <strong>No guaranteed outcomes.</strong> A website or tool can support visibility, communication and processes; results depend on your market, offering and execution.",
  "digital")
PAGES["business"] = service("business", "business-solutions.html", "02", "Business Solutions",
  "Business profiles, proposals, business plans, pitch decks, startup documentation, process documentation and consultation from SOLUTIONS BY MIL.",
  "Clear, professional business documents and practical consultation, so you can present your business, plan its next steps and explain what you do.",
  [("Profiles &amp; introductions", ["Business profile development", "Company introductions", "Company profile and portfolio design"]),
   ("Plans &amp; proposals", ["Business proposal preparation", "Business plans and planning assistance", "Startup documentation assistance"]),
   ("Presentations &amp; communication", ["Business presentations and pitch decks", "Professional email and communication drafting"]),
   ("Strategy &amp; documentation", ["Business strategy and consultation", "Quotation and invoice template preparation", "Business process documentation", "General administrative documentation assistance"])],
  "What this service is, and isn’t",
  "<strong>Documentation, planning, presentation and consultation.</strong> That is the scope of this service. We do not run lead generation, identify or contact prospects, manage day-to-day operations or provide outsourced business operations. <strong>No guaranteed outcomes.</strong> We do not guarantee business growth, customers, contracts or investment or funding.",
  "business")
PAGES["design"] = service("design", "graphics-design.html", "03", "Graphics & Design",
  "Logo and brand identity, marketing and promotional design, product collateral and business presentations from SOLUTIONS BY MIL.",
  "Brand identity, marketing creatives, product collateral and presentation design, kept consistent so your business is easy to recognise and trust.",
  [("Brand identity", ["Logo design", "Brand identity", "Business stationery", "Visiting cards"]),
   ("Marketing &amp; promotional design", ["Brochures", "Flyers", "Promotional creatives", "Social media posts", "Social media carousels", "Social media banners", "Advertisements", "Campaign creatives", "Posters", "Panels", "Banners"]),
   ("Business &amp; product collateral", ["Company profiles", "Infographics", "Data visualisation", "Certificates", "Invitations", "Packaging", "Product labels", "Menus", "Price lists", "Print-ready design files"]),
   ("Presentations", ["Business presentations", "PPT design", "Presentation templates", "Pitch decks"], "Presentations are a core part of this service.")],
  "How design projects run",
  "<strong>Scope first.</strong> The number of concepts, revision rounds, file formats and usage are agreed before work begins. The sample designs on the home page are illustrative and are not client work.",
  "design")
gem_steps = ["Business readiness", "Seller registration", "Catalogue preparation", "Finding relevant bids", "Bid preparation", "Participation", "Possible order"]
gem_top = sec(note(f"<strong>Independent consultancy.</strong> {GEM_DISCLAIMER}", "strong"))
gem_mid = sec('<ol class="journey">' + "".join(f'<li class="rv"><span>{i+1:02d}</span>{s}</li>' for i, s in enumerate(gem_steps)) + "</ol>"
              + note("<strong>Important to know.</strong> Registration does not guarantee an order or contract. Results depend on eligibility, competition, pricing, compliance, buyer requirements and the buyer’s decision. Requirements change, so always check the current official rules. The client keeps control of the official account; official declarations and submissions remain the client’s responsibility."),
              "Government e-Marketplace", "The GeM journey, in outline.", "GeM is India’s public procurement marketplace. These are the general stages a seller moves through. We help you understand and prepare for them.")
PAGES["gem"] = service("gem", "gem-consultancy.html", "04", "GeM Consultancy",
  "Independent GeM consultancy: seller registration help, seller profile set-up, catalogue preparation, documentation and bidding guidance from SOLUTIONS BY MIL.",
  "Independent guidance for manufacturers, sellers and vendors who want to understand and prepare for the Government e-Marketplace.",
  [("Getting started", ["Seller registration assistance", "Business profile and seller profile setup"]),
   ("Listings &amp; documentation", ["Product/service listing assistance", "Catalogue preparation and optimisation", "Documentation assistance"]),
   ("Platform &amp; bidding guidance", ["GeM platform navigation and consultation", "Guidance on bidding and tender participation", "Guidance on order and bid processes"])],
  "Independence and limits", f"{GEM_DISCLAIMER} We never imply special access, official authority or any guaranteed tender success.", "gem", extra_top=gem_top, extra_mid=gem_mid, cat_cols="g3")

# ================= RESEARCH =================
def srcblock(sid, kicker, title, context, figs, rows, link_label, url, caveat=""):
    f = "".join(f'<div class="fig"><b>{v}</b><span>{l}</span></div>' for v, l in figs)
    r = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows)
    return (f'<article class="source rv" id="{sid}"><div class="s-main"><p class="kicker">{kicker}</p><h3>{title}</h3><p>{context}</p>'
            + (f'<p class="caveat"><strong>Read with care:</strong> {caveat}</p>' if caveat else "")
            + f'<dl class="meta">{r}<div><dt>Source</dt><dd>{ext(url, link_label)}</dd></div><div><dt>Checked against source</dt><dd>{CHECKED}</dd></div></dl></div>'
            f'<div class="s-figs">{f}</div></article>')

def research():
    b = sub_hero("Research &amp; Reports", "Verified facts about digital adoption.",
                 "Independent, third-party figures on internet use, connectivity, digital payments and MSME digitisation. Each one is shown with its source, period, definition and a direct link.")
    blocks = (
      srcblock("itu", "Global · ITU", "Global Internet use, 2026",
               "The International Telecommunication Union’s annual global estimates of Internet use.",
               [("6.3 billion", "people estimated to use the Internet in 2026 (6.1 billion in 2025)"), ("76%", "of the world’s population online in 2026 (74% in 2025)"), ("2 billion", "people remain offline")],
               [("Publisher", "International Telecommunication Union (ITU)"), ("Period", "2026 edition (estimates for 2026)")],
               "ITU — Measuring digital development: Facts and Figures 2026", "https://www.itu.int/itu-d/reports/statistics/wp-content/uploads/sites/5/2026/11/ITUFactsAndFigures2026.pdf",
               "The 2026 values are estimates produced with nowcasting techniques. ITU advises that estimates of total Internet users should be interpreted with caution.")
      + srcblock("trai", "India · TRAI", "Internet subscriptions in India, June 2026",
               "TRAI’s quarterly performance indicators for Indian telecom services, as summarised in a Press Information Bureau release.",
               [("1,114.17 million", "internet subscriptions at the end of June 2026"), ("1,087.50 million", "broadband subscriptions in that total"), ("448.08M · 666.09M", "rural · urban internet subscriptions"), ("28.39 GB", "average monthly wireless data usage per subscriber, June 2026")],
               [("Publisher", "Telecom Regulatory Authority of India (TRAI), via PIB"), ("Period", "Quarter ending 30 June 2026 (PIB release of 12 October 2026)")],
               "PIB — Indian Telecom Services Performance Indicator Report, April–June 2026", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2322388&amp;reg=48&amp;lang=1",
               "These are subscriptions, not unique people. One person can hold more than one subscription.")
      + srcblock("upi", "India · Digital payments", "UPI transactions in India, FY 2025–26",
               "UPI payment statistics published by the Press Information Bureau.",
               [("24,161.69 crore", "UPI transactions in FY 2025–26 (PIB text: “over 24,162 crore”)"), ("≈ ₹314 lakh crore", "approximate total transaction value in FY 2025–26"), ("30.0%", "year-on-year growth in transaction volume (value growth: 20.59%)"), ("63%", "of total UPI transaction volume from person-to-merchant (P2M) payments, as stated by PIB")],
               [("Publisher", "Press Information Bureau (PIB), Government of India"), ("Period", "Financial year 2025–26 (release posted 30 April 2026)")],
               "PIB — UPI completes 10 years", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2257087&amp;reg=48&amp;lang=2",
               "UPI counts payment transactions. It does not measure the number of users, businesses or business revenue.")
      + srcblock("msme", "India · MSME survey", "Digital adoption among surveyed MSMEs",
               "A survey of Indian micro, small and medium enterprises by India SME Forum, with Meta (DIGISHAASTRA report card 2025). The report defines digital adoption as having integrated the internet, digitisation or e-commerce into core operations.",
               [("7,835", "MSMEs surveyed across India"), ("53.8%", "(4,218 of 7,835) had adopted at least one digital tool"), ("46.2%", "continued to operate fully offline")],
               [("Publisher", "India SME Forum, with Meta"), ("Period", "Reported as 2024–25 on the highlights page and as 2025 in the methodology section")],
               "India SME Forum — DIGISHAASTRA report card 2025", "https://indiasmeforum.org/digishaastra/assets/docs/Final-META-Report-Card-2025.pdf",
               "The sample was convenience-based and voluntary, and the report describes its findings as “indicative rather than statistically representative”. They are not a figure for all Indian MSMEs."))
    b += sec(note("<strong>How to read this page.</strong> Every figure here is third-party research, quoted from the source linked beside it, with the period and definition that source gives. Nothing on this page is MIL-authored research, and none of it is a promise of results for your business.") + f'<div class="sources">{blocks}</div>',
             "Third-party research", "Where each number comes from.", "Four sources, each opened and checked on " + CHECKED + ".", cls="alt")
    b += sec('<div class="card pub rv"><span class="idx">MIL PUBLICATIONS</span><h3>MIL-authored reports and insights</h3><p>No MIL-authored report has been published yet. If and when one is, it will be listed here with its date, scope, method and limitations, and kept clearly separate from the third-party research above.</p></div>',
             "From MIL", "Our own publications.")
    b += sec(f'<div id="faq-list" class="faq">{faqs(FAQ["research"])}</div>', "Questions", "About this research", cls="alt")
    b += cta_band("Want to talk about your own digital plans?")
    return "research.html", page(f"Research & Reports — {BRAND}", "Verified third-party statistics on internet use, connectivity, digital payments and MSME digital adoption, each with its source, period and definition.", "research", b)
PAGES["research"] = research()

# ================= ABOUT =================
def about():
    b = sub_hero("About MIL", "One of us. <em>For all of us.</em>", f"MIL is a business group built around real problems and long-term value. {BRAND} is its practical business-support initiative.",
                 btn("Explore the MIL website", MIL_URL, "primary", True) + btn("Our four pillars", "index.html#pillars"))
    b += sec('<div class="split"><div class="rv"><p class="lead flush">MIL is built to create and grow businesses around real-world problems, rather than around a single industry or a passing trend.</p>'
             '<p class="muted">Its belief is simple: people are not only customers or beneficiaries. Someone can learn, someone can contribute, someone can build, and someone else can use what they built to build something further. Businesses create opportunities, and opportunities help capable people become builders themselves.</p>'
             '<p class="muted">Earning is the right of every MIL. Growth should not depend on exploitation.</p></div>'
             '<div class="logo-stage rv"><img src="assets/img/logo-mil-transparent.png" width="762" height="260" alt="MIL logo"></div></div>',
             "What is MIL?", "The parent identity.")
    b += sec('<div class="founder" id="founder"><figure class="rv"><img src="assets/img/founder.jpg" width="900" height="900" loading="lazy" alt="Portrait of Arpit Gupta, founder of SOLUTIONS BY MIL">'
             '<figcaption><strong>Arpit Gupta</strong>Founder, SOLUTIONS BY MIL</figcaption></figure>'
             '<div class="rv"><h2>A builder’s mindset. A business-focused vision.</h2>'
             '<p class="lead flush">I’m Arpit Gupta, an Electronics and Communication Engineering undergraduate who enjoys turning ideas into practical technology, from software and web platforms to embedded prototypes.</p>'
             '<p>My projects include JUGAAD, an educational platform in development, a Python-based assistant ecosystem, and HIKKI, an ESP32 automation prototype. Working across programming, hardware integration and debugging has shaped how I approach problems: understand the need, experiment, and build with purpose.</p>'
             '<p>I started SOLUTIONS BY MIL to bring that practical, business-minded approach to digital solutions, business support, design and independent GeM consultancy, helping businesses present themselves clearly and navigate unfamiliar processes with confidence.</p>'
             '<p>My long-term vision is to build useful, accessible technology and guidance that helps businesses move forward, one real problem at a time.</p>'
             f'<div class="row">{btn("Arpit Gupta on LinkedIn", LINKEDIN, "", True)}{btn("Discuss your project", "contact.html", "primary")}</div>'
             '<p class="small muted">The LinkedIn link is Arpit’s personal profile, not a company page.</p></div></div>',
             "Founder", "", cls="alt")
    b += sec('<div class="bridge2"><div class="card rv"><span class="idx">PARENT</span><h3>MIL</h3><p>Direction, principles and the wider group of ventures. Its current ventures include JUGAAD, a student-focused learning and resource platform, with LOCALY planned.</p></div>'
             '<div class="link-line" aria-hidden="true"></div>'
             f'<div class="card rv"><span class="idx">INITIATIVE</span><h3>{E(BRAND)}</h3><p>The business-support initiative: digital solutions, business solutions, graphics &amp; design and independent GeM consultancy.</p></div></div>'
             f'<div class="row rv">{btn("Visit the MIL website", MIL_URL, "", True)}{btn("How we work", "index.html#how-we-work")}</div>',
             "Parent and initiative", "Two sites. One family.", "You are on the SOLUTIONS BY MIL site. The MIL website explains the wider group and its ventures, and opens in a new tab so you keep your place here.")
    b += cta_band()
    return "about.html", page(f"About MIL — {BRAND}", "About MIL and its founder Arpit Gupta. SOLUTIONS BY MIL is MIL’s practical business-support initiative for startups and growing businesses.", "about", b)
PAGES["about"] = about()

# ================= CONTACT =================
def contact():
    b = sub_hero("Contact", "Let’s discuss <em>your project.</em>", "Tell us a little about your business and what you need. We talk through your requirements first; a quotation follows.")
    opts = "".join(f'<option value="{v}">{E(t)}</option>' for v, t in SVC_OPTIONS)
    form = f'''<form id="enquiry-form" class="card form rv" novalidate>
<div class="notice"><strong>How this form works.</strong> Submitting it opens <em>your own email app</em> with your enquiry details filled in, ready for you to review and send. This website does not send, receive or store your details. If your email app does not open, write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</div>
<p class="small muted">Fields marked * are required.</p>
<div class="fields">
<div class="field"><label for="name">Name *</label><input id="name" name="name" autocomplete="name" required aria-describedby="e-name"><span class="err" id="e-name"></span></div>
<div class="field"><label for="business">Business / organisation</label><input id="business" name="business" autocomplete="organization"></div>
<div class="field"><label for="email">Email address *</label><input id="email" name="email" type="email" autocomplete="email" required aria-describedby="e-email"><span class="err" id="e-email"></span></div>
<div class="field"><label for="mobile">Mobile number</label><input id="mobile" name="mobile" type="tel" autocomplete="tel"></div>
<div class="field"><label for="location">Business location</label><input id="location" name="location" placeholder="City / State"></div>
<div class="field"><label for="service">Service required *</label><select id="service" name="service" required aria-describedby="e-service"><option value="">Choose a service</option>{opts}</select><span class="err" id="e-service"></span></div>
<div class="field"><label for="budget">Project budget (optional)</label><input id="budget" name="budget" aria-describedby="h-budget"><span class="hint" id="h-budget">Only if you have a figure or range in mind. It is not a price and does not set the quotation.</span></div>
<div class="field"><label for="contact-method">Preferred contact method</label><select id="contact-method" name="contact_method"><option>Email</option><option>Phone</option><option>WhatsApp</option></select></div>
<div class="field full"><label for="details">Briefly describe your requirement *</label><textarea id="details" name="details" rows="5" placeholder="What are you looking to build, improve or understand?" required aria-describedby="e-details"></textarea><span class="err" id="e-details"></span></div></div>
<div class="row"><button class="btn primary" type="submit">Open in my email app <span class="arr" aria-hidden="true">↗</span></button></div>
<div id="form-status" role="status" aria-live="polite"></div>
<p class="small muted">Privacy: the details you type stay in your browser until you choose to send the email yourself. Anything you send us is used to respond to your enquiry.</p></form>'''
    aside = (f'<aside class="card rv aside"><h3>Prefer to reach us directly?</h3><ul class="clist">'
             f'<li><span>Email</span><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><span>Phone</span><a href="tel:{PHONE_TEL}">{PHONE_TXT}</a></li>'
             f'<li><span>WhatsApp</span>{ext(WA, "Message on WhatsApp")}</li><li><span>MIL website</span>{ext(MIL_URL, "ft-arpiit.github.io/MIL")}</li>'
             f'<li><span>LinkedIn</span>{ext(LINKEDIN, "Arpit Gupta (founder, personal profile)")}</li></ul>'
             f'<div class="note"><strong>About pricing.</strong> {PRICING}</div></aside>')
    b += sec(f'<div class="contact-grid">{form}{aside}</div>', "Enquiry", "Tell us what you need.")
    allf = [("General", "general"), ("Digital Solutions", "digital"), ("Business Solutions", "business"), ("Graphics &amp; Design", "design"), ("GeM Consultancy", "gem")]
    body = ('<label class="sr" for="faq-search">Search frequently asked questions</label><input id="faq-search" class="faq-search" type="search" placeholder="Search questions…">'
            '<div id="faq-list" class="faq">' + "".join(f"<h3>{n}</h3>{faqs(FAQ[k])}" for n, k in allf) + '</div><p id="faq-empty" class="note" hidden>No matching questions found. Try another search.</p>')
    b += sec(body, "Questions", "Common questions", cls="alt")
    return "contact.html", page(f"Contact — {BRAND}", "Contact SOLUTIONS BY MIL about digital solutions, business solutions, graphics & design or GeM consultancy. Email, phone, WhatsApp or the enquiry form.", "contact", b)
PAGES["contact"] = contact()

# ---------- write ----------
for k, (fn, content) in PAGES.items():
    with open(os.path.join(ROOT, fn), "w", encoding="utf-8") as fh:
        fh.write(content)

# ---------- lint: fail the build on the problems this project has had before ----------
def lint():
    errs, ids = [], {}
    for k, (fn, content) in PAGES.items():
        ids[fn] = set(re.findall(r'\bid="([^"]+)"', content)) | set(re.findall(r"\bid=([A-Za-z0-9_-]+)", content))
    for k, (fn, c) in PAGES.items():
        if "&amp;amp;" in c or "&amp;lt;" in c or "&amp;#" in c: errs.append(f"{fn}: double-escaped entity")
        text = re.sub(r"<script.*?</script>|<style.*?</style>", "", c, flags=re.S)
        bare = re.findall(r"&(?!(?:amp|lt|gt|quot|#\d+|#x[0-9a-fA-F]+);)", re.sub(r'href="[^"]*"', "", text))
        if bare: errs.append(f"{fn}: {len(bare)} unescaped ampersand(s)")
        for bad in ("rv-toggle", "needs-verify", 'class="vf"', "Review flags", "REVIEW_DEFAULT", "TODO", "confirm email", "id=\"gl\""):
            if bad in c: errs.append(f"{fn}: leftover development marker {bad!r}")
        if "₹" in c and fn != "research.html": errs.append(f"{fn}: rupee amount outside the sourced research page")
        if re.search(r"starting (at|from|price)|from ₹|\bINR\b|₹\s?999", c, re.I): errs.append(f"{fn}: possible public price")
        for m in re.finditer(r'href="([^"#]*)(#[^"]*)?"', c):
            path, frag = m.group(1), (m.group(2) or "")[1:]
            if re.match(r"(https?:|mailto:|tel:)", path): continue
            tgt = path.split("?")[0] or fn
            if not os.path.exists(os.path.join(ROOT, tgt)): errs.append(f"{fn}: missing file {tgt}")
            elif frag and tgt in ids and frag not in ids[tgt]: errs.append(f"{fn}: missing anchor {tgt}#{frag}")
        for src in re.findall(r'src="(assets/[^"]+)"', c):
            if not os.path.exists(os.path.join(ROOT, src)): errs.append(f"{fn}: missing asset {src}")
        if c.count("<h1") != 1: errs.append(f"{fn}: expected exactly one h1")
    return errs

errs = lint()
print("built", [fn for fn, _ in PAGES.values()])
if errs:
    print("LINT FAILED:\n  " + "\n  ".join(errs)); sys.exit(1)
print("lint ok")
