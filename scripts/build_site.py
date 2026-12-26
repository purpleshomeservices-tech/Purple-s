#!/usr/bin/env python3
"""Generate the static marketing site HTML, sitemap, and robots.txt."""

from __future__ import annotations

import html
import json
from pathlib import Path

from PIL import Image

ROOT = Path("/workspace")
SITE = "https://purplesservices.com"
PHONE_DISPLAY = "(659) 215-9295"
PHONE_TEL = "+16592159295"
PHONE_SCHEMA = "+1-659-215-9295"
WASH_QUOTE = "https://purples-crm.onrender.com/request/wash?source=website"
LIGHTS_QUOTE = "https://purples-crm.onrender.com/request/lights?source=website"
GOOGLE_REVIEWS = "https://share.google/13USTIOVYBBHdvtUX"
BUSINESS = "Purple's Pressure Washing"

IMG = {}
for path in (ROOT / "assets").glob("*.webp"):
    with Image.open(path) as im:
        IMG[path.name] = im.size
IMG["og-share.jpg"] = (1200, 630)
IMG["favicon.png"] = (192, 192)


def e(text: str) -> str:
    return html.escape(text, quote=True)


def img_tag(name: str, alt: str, *, lazy: bool = True, priority: bool = False, extra: str = "") -> str:
    w, h = IMG[name]
    attrs = [
        f'src="/assets/{name}"',
        f'alt="{e(alt)}"',
        f'width="{w}"',
        f'height="{h}"',
    ]
    if priority:
        attrs.append('fetchpriority="high"')
    elif lazy:
        attrs.append('loading="lazy"')
        attrs.append('decoding="async"')
    if extra:
        attrs.append(extra)
    return "<img " + " ".join(attrs) + ">"


def gtag() -> str:
    return """  <script async src="https://www.googletagmanager.com/gtag/js?id=AW-18464052389"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', 'AW-18464052389');
  </script>"""


def business_node() -> dict:
    return {
        "@type": ["HomeAndConstructionBusiness", "LocalBusiness"],
        "@id": f"{SITE}/#business",
        "name": BUSINESS,
        "alternateName": "Purple's",
        "url": f"{SITE}/",
        "sameAs": [GOOGLE_REVIEWS],
        "logo": f"{SITE}/assets/purples-logo.webp",
        "image": [
            f"{SITE}/assets/ben-owner.webp",
            f"{SITE}/assets/walkway-before-after.webp",
            f"{SITE}/assets/og-share.jpg",
        ],
        "telephone": PHONE_SCHEMA,
        "priceRange": "$$",
        "description": "Owner-operated residential driveway, concrete, and house soft washing serving Huntsville, Alabama and nearby communities.",
        "areaServed": [
            {"@type": "City", "name": "Huntsville", "addressRegion": "AL", "addressCountry": "US"},
            {"@type": "Place", "name": "Hampton Cove"},
            {"@type": "Place", "name": "Owens Cross Roads"},
            {"@type": "Place", "name": "Riverpark"},
            {"@type": "City", "name": "Madison", "addressRegion": "AL"},
            {"@type": "Place", "name": "Jones Valley"},
            {"@type": "Place", "name": "Blossomwood"},
        ],
        "founder": {"@type": "Person", "name": "Ben"},
        "makesOffer": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Driveway and concrete pressure washing", "areaServed": "Huntsville, Alabama"}},
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "House soft washing", "areaServed": "Huntsville, Alabama"}},
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Christmas light installation", "areaServed": "Huntsville, Alabama"}},
        ],
    }


def website_node() -> dict:
    return {
        "@type": "WebSite",
        "@id": f"{SITE}/#website",
        "url": f"{SITE}/",
        "name": BUSINESS,
        "publisher": {"@id": f"{SITE}/#business"},
    }


def breadcrumb_node(items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i,
                "name": name,
                "item": url,
            }
            for i, (name, url) in enumerate(items, start=1)
        ],
    }


def faq_node(faqs: list[tuple[str, str]]) -> dict:
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faqs
        ],
    }


def json_ld(graph: list[dict]) -> str:
    payload = {"@context": "https://schema.org", "@graph": graph}
    return json.dumps(payload, ensure_ascii=True, separators=(",", ":"))


NAV = [
    ("/", "Home"),
    ("/driveway-concrete-cleaning-huntsville/", "Driveways"),
    ("/house-soft-washing-huntsville/", "Soft washing"),
    ("/#areas", "Service areas"),
    ("/christmas-lights/", "Christmas lights"),
    ("/blog/", "Guides"),
]


def header(current: str, quote_href: str, quote_label: str) -> str:
    links = []
    mobile = []
    for href, label in NAV:
        current_attr = ' aria-current="page"' if href == current else ""
        links.append(f'<a href="{href}"{current_attr}>{label}</a>')
        mobile.append(f'<a href="{href}">{label}</a>')
    mobile_quote = "Get a Christmas lights quote" if "lights" in quote_href else "Get a free quote"
    mobile.append(f'<a class="mobile-menu-quote quote-conversion" href="{quote_href}" target="_blank" rel="noopener">{mobile_quote}</a>')
    return f"""  <a class="skip" href="#main">Skip to content</a>
  <header>
    <div class="wrap">
      <nav>
        <a class="brand" href="/" aria-label="{e(BUSINESS)} home">{img_tag("purples-logo.webp", BUSINESS, lazy=False)}</a>
        <div class="navlinks">{"".join(links)}</div>
        <div class="nav-actions">
          <a class="btn primary quote-conversion" href="{quote_href}" target="_blank" rel="noopener">{quote_label}</a>
          <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="Open navigation menu"><span></span><span></span><span></span></button>
        </div>
      </nav>
      <div class="mobile-menu" id="mobile-menu">{"".join(mobile)}</div>
    </div>
  </header>"""


def footer() -> str:
    return f"""  <footer>
    <div class="wrap foot">
      <div class="foot-top">
        <a href="/" aria-label="{e(BUSINESS)} home">{img_tag("purples-logo.webp", BUSINESS)}</a>
        <div class="foot-cols">
          <div>
            <h2>Services</h2>
            <a href="/driveway-concrete-cleaning-huntsville/">Driveway &amp; concrete cleaning</a>
            <a href="/house-soft-washing-huntsville/">House soft washing</a>
            <a href="/christmas-lights/">Christmas light installation</a>
            <a href="/blog/">Pressure washing guide</a>
          </div>
          <div>
            <h2>Service areas</h2>
            <a href="/service-areas/hampton-cove/">Hampton Cove</a>
            <a href="/service-areas/owens-cross-roads/">Owens Cross Roads</a>
            <a href="/service-areas/madison-al/">Madison, AL</a>
            <a href="/service-areas/jones-valley-blossomwood/">Jones Valley &amp; Blossomwood</a>
            <span>Riverpark and greater Huntsville</span>
          </div>
          <div>
            <h2>Contact</h2>
            <span>Huntsville, Alabama</span>
            <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>
            <a class="quote-conversion" href="{WASH_QUOTE}" target="_blank" rel="noopener">Request a wash quote</a>
            <a href="{LIGHTS_QUOTE}" target="_blank" rel="noopener">Request a lights quote</a>
          </div>
        </div>
      </div>
      <details class="foot-privacy" id="privacy">
        <summary>Privacy notice</summary>
        <p>When you submit our quote form, Purple's Pressure Washing receives the information you choose to provide, such as your name, property address, phone number, email address, job details, and photos. We use it only to respond to your request, prepare an estimate, communicate with you, and schedule or provide service. We do not sell your personal information. Quote requests are submitted through Purple's CRM. To ask about your information or request deletion, call or text <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
      </details>
    </div>
  </footer>
  <script src="/js/site.js" defer></script>"""


def page(
    *,
    path: str,
    title: str,
    description: str,
    body: str,
    faqs: list[tuple[str, str]] | None = None,
    crumbs: list[tuple[str, str]] | None = None,
    extra_graph: list[dict] | None = None,
    og_type: str = "website",
    current: str | None = None,
    quote_href: str = WASH_QUOTE,
    quote_label: str = "Free quote",
    robots: str = "index,follow",
) -> str:
    canonical = SITE + path
    crumbs = crumbs or [("Home", f"{SITE}/")]
    graph = [business_node(), website_node(), breadcrumb_node(crumbs)]
    if faqs:
        graph.append(faq_node(faqs))
    if extra_graph:
        graph.extend(extra_graph)
    return f"""<!doctype html>
<html lang="en">
<head>
{gtag()}
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="robots" content="{e(robots)}">
  <meta name="theme-color" content="#51258f">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" type="image/png" sizes="192x192" href="/favicon.png">
  <link rel="apple-touch-icon" href="/favicon.png">
  <link rel="stylesheet" href="/css/site.css">
  <meta property="og:type" content="{e(og_type)}">
  <meta property="og:site_name" content="{e(BUSINESS)}">
  <meta property="og:locale" content="en_US">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE}/assets/og-share.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Purple's Pressure Washing driveway and concrete cleaning in Huntsville, AL">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{SITE}/assets/og-share.jpg">
  <script type="application/ld+json">{json_ld(graph)}</script>
</head>
<body>
{header(current or path, quote_href, quote_label)}
  <main id="main">
{body}
  </main>
{footer()}
</body>
</html>
"""


HOME_FAQS = [
    ("What services does Purple's Pressure Washing offer?", "Purple's Pressure Washing cleans residential driveways, sidewalks, patios, and other exterior concrete, and provides low-pressure house soft washing in the Huntsville area."),
    ("What area does Purple's Pressure Washing serve?", "Purple's Pressure Washing serves homeowners in Huntsville, Alabama, including Hampton Cove, Owens Cross Roads, Riverpark, Madison, Jones Valley, and Blossomwood."),
    ("How much does driveway pressure washing cost?", "Small driveways currently start at $175. Final pricing depends on the size, condition, and surfaces included in the job."),
    ("What is the difference between pressure washing and soft washing?", "Pressure washing uses controlled mechanical cleaning for durable surfaces such as concrete. Soft washing uses lower pressure and an appropriate cleaning solution for more delicate exterior surfaces such as house siding."),
    ("How can I request a quote?", "Use the free quote form or call or text Purple's Pressure Washing at (659) 215-9295 with the property address, surfaces to clean, and photos when available."),
]


def faq_html(faqs: list[tuple[str, str]]) -> str:
    blocks = []
    for q, a in faqs:
        blocks.append(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>")
    return '<div class="faq-grid">' + "".join(blocks) + "</div>"


def quote_panel(kind: str = "wash") -> str:
    href = WASH_QUOTE if kind == "wash" else LIGHTS_QUOTE
    heading = "Request a free quote" if kind == "wash" else "Request a Christmas lights quote"
    copy = (
        "Send the property address, the surfaces you want cleaned, and photos if you have them. Ben will follow up with a clear price."
        if kind == "wash"
        else "Send the property address, a front photo, and the areas you want lit. Purple's will follow up with a design and price."
    )
    label = "Open the quote form" if kind == "wash" else "Open the lights quote form"
    return f"""    <section class="quote-section">
      <div class="wrap quote-panel">
        <div>
          <div class="kicker">Owner-operated</div>
          <h2>{heading}</h2>
          <p>{copy}</p>
        </div>
        <div class="quote-actions">
          <h3>Call or text Ben</h3>
          <a class="phone" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>
          <a class="btn primary quote-conversion" href="{href}" target="_blank" rel="noopener">{label}</a>
        </div>
      </div>
    </section>"""


def reviews_wash() -> str:
    slides = [
        ("A", "Allen Forche", "Google review · 7 weeks ago", "Reasonable price", "Ben did a very good job power washing my drive way and walk way infront of my house. Definitely made a difference especially when look at my neighbors. Thanks", None),
        ("J", "Jimmy Kennamer", "Google review · 7 weeks ago", "Reasonable price", "Provided an estimate and quickly scheduled a service date. Pressure washed the walkways, porches, driveway, and curbs to make them bright white again! Excellent communication and service. Highly recommend for pressure washing!!", "google-review-jimmy.webp"),
        ("M", "Matt Epperson", "Google review · 8 weeks ago", "Reasonable price", "Professional, punctual, and great service. Highly recommend!", None),
        ("P", "Precisionz_A1 YT", "Google review · 4 weeks ago", "Great price", "Ben did a great job cleaning my driveway. He even went over and beyond and cleaned my stair as well. Hard working young man. I highly recommend him for any pressure wash services!!", None),
        ("F", "Franz Georg Weber", "Google review · 9 weeks ago", "Reasonable price", "Super Service with a good price. I just can recommend this professional working company.", None),
    ]
    html_slides = []
    for i, (initial, name, date, tag, quote, media) in enumerate(slides):
        hidden = ' aria-hidden="true"' if i else ""
        media_html = ""
        card_class = "review-card"
        if media:
            card_class += " has-media"
            media_html = f'<div class="review-media">{img_tag(media, "Clean driveway and walkway photos uploaded with Jimmy Kennamer’s Google review")}</div>'
        html_slides.append(f"""        <article class="review-slide"{hidden}><div class="{card_class}"><div><div class="review-meta"><div class="review-avatar" aria-hidden="true">{initial}</div><div><div class="review-name">{e(name)}</div><div class="review-date">{e(date)}</div></div></div><div class="review-stars" aria-label="5 out of 5 stars">★★★★★</div><div class="review-tag">{e(tag)}</div><blockquote class="review-quote">“{e(quote)}”</blockquote></div>{media_html}</div></article>""")
    return f"""    <section class="reviews-section" id="reviews">
      <div class="wrap">
        <div class="reviews-head">
          <div class="kicker">Real Google reviews</div>
          <h2>Five-star feedback from local customers.</h2>
          <p>Verified customer reviews from Purple’s Pressure Washing on Google.</p>
        </div>
        <div class="review-carousel" aria-label="Customer reviews">
          <div class="review-viewport"><div class="review-track" id="review-track">
{chr(10).join(html_slides)}
          </div></div>
          <div class="review-controls">
            <button class="review-arrow" id="review-prev" type="button" aria-label="Previous review">‹</button>
            <div class="review-dots" id="review-dots" aria-label="Choose a review"></div>
            <button class="review-arrow" id="review-next" type="button" aria-label="Next review">›</button>
          </div>
          <div class="reviews-link"><a href="{GOOGLE_REVIEWS}" target="_blank" rel="noopener">Read all reviews on Google</a></div>
        </div>
      </div>
    </section>"""


def write(path: str, content: str) -> None:
    dest = ROOT / path.lstrip("/")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")
    print("wrote", dest.relative_to(ROOT))


def home() -> None:
    body = f"""    <section class="hero" id="services">
      <div class="wrap hero-grid">
        <div>
          <div class="eyebrow">Huntsville, Alabama</div>
          <h1>Driveway &amp; Concrete Pressure Washing in <span>Huntsville, AL</span></h1>
          <p class="lead">Purple’s Pressure Washing cleans residential driveways, sidewalks, and other concrete around Huntsville. We lift dirt, algae, and the dark organic film that collects on local hard surfaces, then rinse the area so the concrete looks even again.</p>
          <p class="offer">Small driveways now starting at $175!</p>
          <div class="cta">
            <a class="btn primary quote-conversion" href="{WASH_QUOTE}" target="_blank" rel="noopener">Get a free quote</a>
            <a class="btn light" href="sms:{PHONE_TEL}">Text us</a>
          </div>
          <div class="trust"><span>Residential service</span><span>Clear upfront pricing</span><span>Local &amp; responsive</span></div>
        </div>
        <figure class="photo-card">
          <div class="photo-wrap">{img_tag("ben-owner.webp", "Ben, owner of Purple’s Pressure Washing, with his equipment", lazy=False, priority=True)}</div>
          <figcaption><strong>Ben, owner of Purple’s</strong><span>Call or text me directly: <a href="sms:{PHONE_TEL}">{PHONE_DISPLAY}</a></span></figcaption>
        </figure>
      </div>
    </section>
    <section class="results" id="results">
      <div class="wrap results-grid">
        <div>
          <div class="eyebrow">Before &amp; after</div>
          <h2>See the difference one wash makes.</h2>
          <p class="lead">Before and after a concrete walkway cleaning by Purple’s Pressure Washing. Driveway and sidewalk cleaning in Huntsville often starts with the street-facing concrete homeowners see every day.</p>
          <div class="cta">
            <a class="btn primary quote-conversion" href="{WASH_QUOTE}" target="_blank" rel="noopener">Request a free quote</a>
            <a class="btn light" href="/driveway-concrete-cleaning-huntsville/">Driveway cleaning details</a>
          </div>
        </div>
        <div class="photo-card">
          <div class="photo-wrap">{img_tag("walkway-before-after.webp", "Before and after pressure washing of a concrete walkway")}<div class="photo-label">BEFORE &amp; AFTER</div></div>
        </div>
      </div>
    </section>
    <section>
      <div class="wrap">
        <div class="section-head">
          <div class="kicker">What we clean</div>
          <h2>Concrete first, with soft washing when the house needs it.</h2>
          <p>Most jobs start with the driveway, walk, and curb. House exteriors get a lower-pressure wash when siding or painted surfaces should not take a hard blast.</p>
        </div>
        <div class="cards four">
          <article class="card"><div class="icon">▣</div><h3>Driveways</h3><p>Remove dirt, algae, and dark organic buildup from residential concrete. <a href="/driveway-concrete-cleaning-huntsville/">See driveway cleaning</a></p></article>
          <article class="card"><div class="icon">▭</div><h3>Sidewalks &amp; patios</h3><p>Clean front walks, curb approaches, paths, and outdoor hard surfaces.</p></article>
          <article class="card"><div class="icon">⌂</div><h3>House soft washing</h3><p>Low-pressure cleaning for a home’s exterior. <a href="/house-soft-washing-huntsville/">See soft washing</a></p></article>
          <article class="card"><div class="icon">✦</div><h3>Christmas lights</h3><p>Custom-fit holiday lighting supplied, installed, maintained, and removed. <a href="/christmas-lights/">See lights</a></p></article>
        </div>
      </div>
    </section>
{reviews_wash()}
    <section class="gallery-section" id="gallery">
      <div class="wrap">
        <div class="section-head">
          <div class="kicker">Recent work</div>
          <h2>Real results from local projects.</h2>
          <p>Before-and-after and in-progress photos from Purple’s Pressure Washing jobs.</p>
        </div>
        <div class="gallery-grid" id="work-gallery">
          <figure class="gallery-item">{img_tag("walkway-before-after.webp", "Before and after pressure washing result on a residential concrete walkway")}<figcaption>Concrete walkway · Before &amp; after</figcaption></figure>
          <figure class="gallery-item">{img_tag("driveway-cleaning.webp", "Surface cleaner removing dark buildup from concrete beside a brick home", extra='style="object-position:center 42%"')}<figcaption>Driveway cleaning · Surface cleaner</figcaption></figure>
          <figure class="gallery-item extra-work">{img_tag("sidewalk-cleaning-progress.webp", "A concrete sidewalk shown partly cleaned during pressure washing")}<figcaption>Sidewalk cleaning · In progress</figcaption></figure>
          <figure class="gallery-item extra-work">{img_tag("surface-cleaning-sidewalk.webp", "Purple’s Pressure Washing cleaning a neighborhood sidewalk with a surface cleaner")}<figcaption>Neighborhood sidewalk cleaning</figcaption></figure>
          <figure class="gallery-item extra-work">{img_tag("clean-residential-driveway.webp", "A freshly cleaned residential concrete driveway")}<figcaption>Residential driveway · After cleaning</figcaption></figure>
        </div>
        <div class="gallery-more"><button class="btn light" id="gallery-toggle" type="button" aria-expanded="false" aria-controls="work-gallery">See more</button></div>
      </div>
    </section>
    <section class="areas" id="areas">
      <div class="wrap">
        <div class="section-head">
          <div class="kicker">Service area</div>
          <h2>Huntsville neighborhoods we serve.</h2>
          <p>Purple’s is based around Huntsville residential work. If you are in Hampton Cove, Owens Cross Roads, Riverpark, Madison, Jones Valley, or Blossomwood, send the address and we will confirm the job.</p>
        </div>
        <ul class="area-list">
          <li><a href="/service-areas/hampton-cove/">Hampton Cove</a></li>
          <li><a href="/service-areas/owens-cross-roads/">Owens Cross Roads</a></li>
          <li><span>Riverpark</span></li>
          <li><a href="/service-areas/madison-al/">Madison</a></li>
          <li><a href="/service-areas/jones-valley-blossomwood/">Jones Valley</a></li>
          <li><a href="/service-areas/jones-valley-blossomwood/">Blossomwood</a></li>
        </ul>
        <div class="area-grid">
          <article class="card"><h3>Red clay and shaded concrete</h3><p>North Alabama clay tracks onto driveways after rain, and shaded walks hold algae longer than open slabs. We plan the wash around the stain, not just the square footage.</p></article>
          <article class="card"><h3>Clear local quotes</h3><p>Small driveways start at $175. Larger driveways, extra walks, and heavy staining change the price. Photos help us quote without a guessing game.</p></article>
        </div>
      </div>
    </section>
    <section class="process" id="process">
      <div class="wrap">
        <div class="section-head">
          <div class="kicker">Easy from start to finish</div>
          <h2>Three simple steps.</h2>
          <p>No complicated booking system. Tell us about the job, receive a price, then choose a time.</p>
        </div>
        <div class="steps">
          <div class="step"><div class="num">01</div><h3>Request a quote</h3><p>Send the property address, your contact details, and what you need cleaned.</p></div>
          <div class="step"><div class="num">02</div><h3>Get your price</h3><p>We’ll review the job and contact you with a clear estimate.</p></div>
          <div class="step"><div class="num">03</div><h3>Pick a time</h3><p>Choose a convenient day, and we’ll take care of the dirty work.</p></div>
        </div>
      </div>
    </section>
    <section class="faq" id="faq">
      <div class="wrap">
        <div class="section-head">
          <div class="kicker">Common questions</div>
          <h2>Pressure washing in Huntsville, Alabama.</h2>
          <p>Clear answers about our service area, cleaning methods, pricing, and quotes.</p>
        </div>
        {faq_html(HOME_FAQS)}
        <div class="local-about">
          <h3>Local, owner-operated exterior cleaning</h3>
          <p>Purple’s Pressure Washing provides residential driveway and concrete cleaning plus house soft washing in the Huntsville area, with straightforward quotes and direct communication from Ben, the owner.</p>
          <p style="margin-top:12px"><a href="/blog/">Read our Huntsville pressure-washing guide</a></p>
        </div>
      </div>
    </section>
{quote_panel()}"""
    write(
        "index.html",
        page(
            path="/",
            title="Driveway & Concrete Pressure Washing in Huntsville, AL | Purple's",
            description="Owner-operated driveway and concrete pressure washing in Huntsville, AL. Small driveways start at $175. Serving Hampton Cove, Madison, Owens Cross Roads, and nearby neighborhoods.",
            body=body,
            faqs=HOME_FAQS,
            crumbs=[("Home", f"{SITE}/")],
            current="/",
        ),
    )


def service_page(
    *,
    path: str,
    title: str,
    description: str,
    h1: str,
    intro: str,
    sections: str,
    faqs: list[tuple[str, str]],
    crumb_name: str,
    image: str,
    image_alt: str,
) -> None:
    related = """
        <div class="related">
          <a href="/driveway-concrete-cleaning-huntsville/">Driveway cleaning</a>
          <a href="/house-soft-washing-huntsville/">House soft washing</a>
          <a href="/service-areas/hampton-cove/">Hampton Cove</a>
          <a href="/service-areas/madison-al/">Madison</a>
          <a href="/blog/">Homeowner guide</a>
        </div>"""
    body = f"""    <section class="page-hero">
      <div class="wrap">
        <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a> / {e(crumb_name)}</nav>
        <div class="eyebrow">Huntsville, Alabama</div>
        <h1>{h1}</h1>
        <p class="lead">{intro}</p>
        <p class="offer">Small driveways now starting at $175!</p>
        <div class="cta">
          <a class="btn primary quote-conversion" href="{WASH_QUOTE}" target="_blank" rel="noopener">Get a free quote</a>
          <a class="btn light" href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a>
        </div>
      </div>
    </section>
    <section>
      <div class="wrap split">
        <div class="prose">
{sections}
          {related}
        </div>
        <figure class="photo-card">
          <div class="photo-wrap">{img_tag(image, image_alt)}</div>
        </figure>
      </div>
    </section>
    <section class="faq">
      <div class="wrap">
        <div class="section-head"><div class="kicker">Local questions</div><h2>Straight answers before you book.</h2></div>
        {faq_html(faqs)}
      </div>
    </section>
{quote_panel()}"""
    write(
        path.strip("/") + "/index.html",
        page(
            path=path,
            title=title,
            description=description,
            body=body,
            faqs=faqs,
            crumbs=[("Home", f"{SITE}/"), (crumb_name, SITE + path)],
            current=path,
        ),
    )


def neighborhood_page(
    *,
    path: str,
    title: str,
    description: str,
    h1: str,
    intro: str,
    sections: str,
    faqs: list[tuple[str, str]],
    crumb_name: str,
    image: str,
    image_alt: str,
) -> None:
    body = f"""    <section class="page-hero">
      <div class="wrap">
        <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/#areas">Service areas</a> / {e(crumb_name)}</nav>
        <div class="eyebrow">Huntsville-area service</div>
        <h1>{h1}</h1>
        <p class="lead">{intro}</p>
        <p class="offer">Small driveways now starting at $175!</p>
        <div class="cta">
          <a class="btn primary quote-conversion" href="{WASH_QUOTE}" target="_blank" rel="noopener">Get a free quote</a>
          <a class="btn light" href="sms:{PHONE_TEL}">Text {PHONE_DISPLAY}</a>
        </div>
      </div>
    </section>
    <section>
      <div class="wrap split">
        <div class="prose">
{sections}
          <div class="related">
            <a href="/driveway-concrete-cleaning-huntsville/">Driveway &amp; concrete cleaning</a>
            <a href="/house-soft-washing-huntsville/">House soft washing</a>
            <a href="/service-areas/hampton-cove/">Hampton Cove</a>
            <a href="/service-areas/owens-cross-roads/">Owens Cross Roads</a>
            <a href="/service-areas/madison-al/">Madison</a>
            <a href="/service-areas/jones-valley-blossomwood/">Jones Valley &amp; Blossomwood</a>
          </div>
        </div>
        <figure class="photo-card">
          <div class="photo-wrap">{img_tag(image, image_alt)}</div>
        </figure>
      </div>
    </section>
    <section class="faq">
      <div class="wrap">
        <div class="section-head"><div class="kicker">{e(crumb_name)} FAQ</div><h2>Questions homeowners ask before a wash.</h2></div>
        {faq_html(faqs)}
      </div>
    </section>
{quote_panel()}"""
    write(
        path.strip("/") + "/index.html",
        page(
            path=path,
            title=title,
            description=description,
            body=body,
            faqs=faqs,
            crumbs=[
                ("Home", f"{SITE}/"),
                ("Service areas", f"{SITE}/#areas"),
                (crumb_name, SITE + path),
            ],
            current="/#areas",
        ),
    )


def build_service_and_area_pages() -> None:
    service_page(
        path="/driveway-concrete-cleaning-huntsville/",
        title="Driveway & Concrete Cleaning in Huntsville, AL | Purple's",
        description="Residential driveway, sidewalk, and patio concrete cleaning in Huntsville, Alabama. Surface-cleaner washing for algae, dirt, and red clay. Small driveways start at $175.",
        h1="Driveway and concrete cleaning in Huntsville, AL",
        intro="Huntsville driveways collect more than dust. Humidity feeds algae, shade keeps slabs damp, and red Alabama clay tracks in from yards and construction. Purple’s cleans residential concrete with a surface cleaner so the finish looks even instead of striped.",
        image="driveway-cleaning.webp",
        image_alt="Surface cleaner removing dark buildup from concrete beside a brick home",
        crumb_name="Driveway & concrete cleaning",
        sections="""
          <h2>What a concrete wash actually covers</h2>
          <p>Most Huntsville homeowners ask about the driveway first, then realize the walk, curb, and front stoop are part of the same view from the street. Cleaning those surfaces together usually looks more finished than washing only the parking pad.</p>
          <ul>
            <li>Residential driveways and driveway aprons</li>
            <li>Sidewalks, front walks, and concrete paths</li>
            <li>Patios, steps, and small exterior slabs</li>
            <li>Curbs and the approach from the street</li>
          </ul>
          <h2>Why local concrete turns dark</h2>
          <p>Warm, humid weather around Huntsville lets algae and mildew-like growth settle into the pores of concrete. North-facing walks, slabs under trees, and edges near irrigation stay wet longer. After storms, red clay can leave a film that a garden hose will not lift.</p>
          <p>A surface cleaner keeps the spray at a consistent distance from the slab. That matters on a driveway, where a narrow wand can leave zebra stripes if the operator rushes.</p>
          <h2>Pricing and how to get a quote</h2>
          <p>Small driveways currently start at $175. The final price depends on size, condition, and whether sidewalks, patios, or heavy staining are included. Send the address, a few photos, and the surfaces you want cleaned through the quote form, or call or text Ben at (659) 215-9295.</p>
          <div class="note"><strong>Practical tip:</strong> Move cars, planters, and kids’ toys off the concrete before the appointment. Note any loose joints or painted surfaces so the wash plan can stay conservative around them.</div>
""",
        faqs=[
            ("How much does driveway cleaning cost in Huntsville?", "Small driveways currently start at $175. Larger driveways, extra sidewalks, and heavy staining change the final price."),
            ("Do you clean sidewalks and patios with the driveway?", "Yes. Many quotes include the front walk, curb approach, and patio when those surfaces need the same cleaning."),
            ("Will pressure washing remove red clay stains?", "Clay film and the dirt that rides in with it usually respond well to a proper concrete wash. Deep rust or fertilizer spots can need extra attention and should be mentioned in the quote request."),
            ("Is a surface cleaner safer than a wand?", "On large concrete, a surface cleaner helps keep pressure even and reduces the chance of visible stripes. Delicate surfaces still need a gentler method."),
        ],
    )
    service_page(
        path="/house-soft-washing-huntsville/",
        title="House Soft Washing in Huntsville, AL | Purple's Pressure Washing",
        description="Low-pressure house soft washing in Huntsville, Alabama for siding and delicate exteriors. Pair it with driveway cleaning when the whole front of the home needs attention.",
        h1="House soft washing in Huntsville, AL",
        intro="Soft washing is the lower-pressure option for a home’s exterior. Purple’s uses it when siding, painted trim, or other delicate surfaces should not be cleaned like a concrete driveway.",
        image="ben-owner.webp",
        image_alt="Ben, owner of Purple’s Pressure Washing, with his equipment",
        crumb_name="House soft washing",
        sections="""
          <h2>When soft washing is the better choice</h2>
          <p>Pressure washing is the right tool for durable concrete. House exteriors are different. Vinyl, painted wood, fiber cement, and similar surfaces can scar, force water behind laps, or strip finish if someone treats them like a driveway.</p>
          <p>Soft washing uses lower pressure and an appropriate cleaning solution so the chemistry does more of the work. The goal is to remove the green or gray film that shows up on shaded Huntsville elevations without beating the surface.</p>
          <h2>Huntsville conditions that dirty a house exterior</h2>
          <p>Humidity, tree cover, and irrigation overspray keep north and east walls damp. That is where homeowners usually notice mildew first. A house wash is often paired with driveway and walk cleaning so the front of the property looks consistent from the street.</p>
          <h2>What to send with a quote request</h2>
          <p>Include the property address, photos of the elevations that look dirty, and a note about siding type if you know it. Mention decks, painted brick, or oxidized surfaces so the method can be matched to the material. Small driveway cleaning still starts at $175 when concrete is part of the same visit.</p>
          <div class="note"><strong>Not every stain is organic.</strong> Oxidation, rust, and failed paint need a different conversation than algae. Photos help us say so before anyone starts washing.</div>
""",
        faqs=[
            ("Is soft washing the same as pressure washing?", "No. Soft washing uses lower pressure and a cleaning solution for more delicate exterior surfaces. Concrete driveways usually need controlled pressure and a surface cleaner."),
            ("Can you wash the house and driveway on the same visit?", "Yes. Many homeowners request both so the siding, walk, and driveway are cleaned together."),
            ("Do I need to be home?", "It helps to confirm access, pets, and any problem areas. Ben can coordinate timing by phone or text at (659) 215-9295."),
            ("How do I request a house-wash quote?", "Use the free quote form or call or text with the address, photos, and which sides of the house look dirty."),
        ],
    )

    neighborhood_page(
        path="/service-areas/hampton-cove/",
        title="Pressure Washing in Hampton Cove, Huntsville AL | Purple's",
        description="Driveway and concrete pressure washing for Hampton Cove homeowners in southeast Huntsville. Clay stains, algae, and clear quotes from Purple's Pressure Washing.",
        h1="Pressure washing in Hampton Cove",
        intro="Hampton Cove sits in southeast Huntsville, with neighborhood streets, concrete driveways, and front walks that show dirt quickly after rain. Purple’s cleans those residential surfaces and can quote house soft washing when the siding needs a gentler wash.",
        image="clean-residential-driveway.webp",
        image_alt="A freshly cleaned residential concrete driveway",
        crumb_name="Hampton Cove",
        sections="""
          <h2>What Hampton Cove concrete usually needs</h2>
          <p>Many Hampton Cove homes have street-facing driveways, sidewalks, and HOA-visible front approaches. After wet weeks, algae darkens the shaded edges and clay from landscaping beds tracks onto the slab. A full front-concrete wash is often more useful than cleaning only the tire paths.</p>
          <p>Newer landscaping and irrigation can keep joints damp. That is where green film returns first. We treat the driveway, walk, and curb as one curb-appeal job when the photos show they all need it.</p>
          <h2>Local quoting notes</h2>
          <p>Small driveways start at $175. Longer drives, extra parking pads, and heavy organic staining change the number. Include the Hampton Cove address and photos of the driveway, walk, and any patio. If the house exterior is also streaked, say so in the same request.</p>
          <div class="note">Purple’s does not publish a street address. Service is scheduled from the property address you send with the quote.</div>
""",
        faqs=[
            ("Do you serve Hampton Cove?", "Yes. Hampton Cove is part of the Huntsville-area residential service Purple’s quotes for driveway, concrete, and house soft washing."),
            ("Can you clean the sidewalk with the driveway?", "Yes. Front walks and curb approaches are common add-ons because they sit in the same street view."),
            ("How do Hampton Cove homeowners request a price?", "Send the address, surfaces, and photos through the quote form, or call or text (659) 215-9295."),
        ],
    )
    neighborhood_page(
        path="/service-areas/owens-cross-roads/",
        title="Pressure Washing in Owens Cross Roads, AL | Purple's",
        description="Driveway and concrete cleaning for Owens Cross Roads homes south of Huntsville. Longer driveways, clay soil, and algae buildup. Small driveways start at $175.",
        h1="Pressure washing in Owens Cross Roads",
        intro="Owens Cross Roads sits south of Huntsville, where lots are often larger and driveways run longer than a typical in-town pad. Purple’s quotes residential concrete cleaning and house soft washing for homeowners there.",
        image="surface-cleaning-sidewalk.webp",
        image_alt="Purple’s Pressure Washing cleaning a neighborhood sidewalk with a surface cleaner",
        crumb_name="Owens Cross Roads",
        sections="""
          <h2>Longer drives and open lots</h2>
          <p>Owens Cross Roads properties often have more concrete to cover: a longer driveway, a wider apron, and walks that pick up clay from the yard. Open sun helps some slabs, but shaded garage sides and tree lines still grow algae.</p>
          <p>Because square footage varies more here, photos matter. A small-driveway starting price of $175 is a baseline, not a promise that every Owens Cross Roads driveway is the same size.</p>
          <h2>Clay, pollen, and rinse-off</h2>
          <p>Red clay soil is common across this part of Madison County. After rain, it films the lower driveway and the street approach. A thorough rinse after surface cleaning keeps that residue from drying back onto the slab.</p>
          <p>If the home exterior is also dull or green on the shaded side, house soft washing can be quoted with the concrete work.</p>
""",
        faqs=[
            ("Do you travel to Owens Cross Roads?", "Yes. Owens Cross Roads is in the Huntsville-area service list for Purple’s Pressure Washing."),
            ("Are longer driveways priced the same as small driveways?", "No. Small driveways start at $175. Longer or larger concrete is quoted from the photos and surfaces you send."),
            ("What should I include in the quote request?", "The property address, approximate driveway size if you know it, photos, and whether walks or the house exterior should be included."),
        ],
    )
    neighborhood_page(
        path="/service-areas/madison-al/",
        title="Driveway Pressure Washing in Madison, AL | Purple's",
        description="Residential driveway, sidewalk, and concrete cleaning in Madison, Alabama. Purple's Pressure Washing serves Madison homeowners from the Huntsville area. Quotes start with photos and the property address.",
        h1="Driveway pressure washing in Madison, AL",
        intro="Madison sits just west of Huntsville, with subdivision driveways, sidewalks, and patios that collect the same humidity-driven algae as the rest of the metro. Purple’s cleans residential concrete in Madison and can add house soft washing when the siding needs it.",
        image="walkway-before-after.webp",
        image_alt="Before and after pressure washing of a concrete walkway",
        crumb_name="Madison, AL",
        sections="""
          <h2>Madison homes and street-facing concrete</h2>
          <p>Many Madison neighborhoods put the driveway, sidewalk, and front walk in full view of the street. When those slabs go dark, the whole front of the house looks older than it is. Cleaning the driveway and walk together is usually the practical first step.</p>
          <p>Irrigation and afternoon shade on west-facing or tree-lined lots keep concrete damp. That is a common reason Madison homeowners call after a wet summer rather than waiting for a remodel.</p>
          <h2>How Madison quotes work</h2>
          <p>Purple’s is a Huntsville-area, owner-operated business. Madison jobs use the same process: send the address and photos, get a clear price, then pick a day. Small driveways start at $175. Call or text (659) 215-9295 if you would rather talk it through.</p>
          <div class="note">Madison is a separate city from Huntsville. Include the Madison address so travel and scheduling are confirmed with the quote.</div>
""",
        faqs=[
            ("Do you serve Madison, Alabama?", "Yes. Purple’s Pressure Washing serves residential customers in Madison as part of the Huntsville-area service area."),
            ("Can you wash Madison sidewalks and driveways together?", "Yes. Street-facing sidewalks and driveway aprons are often quoted with the driveway."),
            ("Where do I send Madison job photos?", "Use the free quote form, or text photos to (659) 215-9295 with the property address."),
        ],
    )
    neighborhood_page(
        path="/service-areas/jones-valley-blossomwood/",
        title="Pressure Washing in Jones Valley & Blossomwood | Huntsville",
        description="Driveway, sidewalk, and house soft washing for Jones Valley and Blossomwood in Huntsville. Mature trees, shaded concrete, and algae on older walks. Request a quote from Purple's.",
        h1="Pressure washing in Jones Valley and Blossomwood",
        intro="Jones Valley and Blossomwood are established Huntsville neighborhoods with mature trees, brick homes, and concrete that stays shaded longer than a new subdivision slab. Purple’s cleans those driveways and walks, and soft-washes house exteriors when the siding needs a lighter touch.",
        image="sidewalk-cleaning-progress.webp",
        image_alt="A concrete sidewalk shown partly cleaned during pressure washing",
        crumb_name="Jones Valley & Blossomwood",
        sections="""
          <h2>Shade, older concrete, and organic film</h2>
          <p>Tree canopy is part of what people like about Jones Valley and Blossomwood. It also means north-facing walks, driveway edges, and brick-lined approaches stay damp. Algae and mildew-like growth show up there first, especially after a humid stretch.</p>
          <p>Older concrete can have more texture, patches, and joints than a new pour. A surface cleaner still helps keep the wash even, but the plan should respect cracks, painted steps, and nearby plantings.</p>
          <h2>Brick homes and soft washing</h2>
          <p>Many homes in these neighborhoods have brick fronts with painted trim or siding on other elevations. Driveway cleaning handles the hardscape. Soft washing is the better conversation for the house itself. Send photos of both if you want one visit to cover the front of the property.</p>
          <p>Small driveways start at $175. Tight access, extra walks, and heavy shade staining can change the quote.</p>
""",
        faqs=[
            ("Do you serve both Jones Valley and Blossomwood?", "Yes. Both Huntsville neighborhoods are in the residential service area for driveway, concrete, and house soft washing."),
            ("Why do shaded walks in these neighborhoods stay dirty?", "Mature trees and slower drying let algae and organic film linger on concrete, especially on north-facing or irrigated edges."),
            ("Should I request house washing with the driveway?", "If the siding or shaded walls look green or dull, include those photos. Soft washing is quoted separately from concrete when the surfaces need different methods."),
        ],
    )


def christmas() -> None:
    faqs = [
        ("What is included in the service?", "The service includes the agreed lighting design, supplied lights and installation equipment, professional installation, seasonal maintenance for the installed display, and removal after the holidays."),
        ("Do I need to buy the lights?", "No. Purple's supplies the agreed lights, custom-cut strands, clips, timers, and related equipment for seasonal use."),
        ("How much does installation cost?", "Residential installations start at $750. The final quote depends on roofline length, height, access, design complexity, and any trees, columns, shrubs, or walkway lighting included."),
        ("What colors are available?", "Warm white is a popular choice, and multicolor or coordinated color combinations may be available depending on the design and inventory."),
        ("What happens if the weather is unsafe?", "Installation or removal may be rescheduled when weather or site conditions make ladder and roof work unsafe."),
        ("Where do you install?", "Purple's Pressure Washing installs residential Christmas lights in Huntsville, Alabama and the surrounding Huntsville area."),
    ]
    w, h = IMG["christmas-lights-roofline-huntsville.webp"]
    body = f"""    <section class="lights-hero" style="background-image:url('/assets/christmas-lights-roofline-huntsville.webp')">
      <div class="wrap">
        <div class="eyebrow">Huntsville, Alabama</div>
        <h1>Christmas lights, without the ladder.</h1>
        <p>Custom-fit residential holiday lighting supplied, installed, maintained through the season, and removed when the holidays are over.</p>
        <div class="cta">
          <a class="btn light" href="{LIGHTS_QUOTE}" target="_blank" rel="noopener">Get a Christmas lights quote</a>
          <a class="btn ghost" href="sms:{PHONE_TEL}">Text us</a>
        </div>
        <div class="trust"><span>Local service</span><span>Custom-fit lights</span><span>Seasonal maintenance</span></div>
      </div>
    </section>
    <section id="services">
      <div class="wrap">
        <div class="section-head">
          <div class="kicker">A complete holiday-light service</div>
          <h2>We handle the whole season.</h2>
          <p>A clean design, professional installation, help if a light needs attention, and removal after the holidays.</p>
        </div>
        <div class="cards four">
          <article class="card"><div class="icon">01</div><h3>Design &amp; supply</h3><p>We plan the display and provide commercial-grade lights, custom-cut roofline strands, clips, and timers.</p></article>
          <article class="card"><div class="icon">02</div><h3>Installation</h3><p>Rooflines, peaks, columns, shrubs, small trees, and walkway lighting installed for a crisp, fitted look.</p></article>
          <article class="card"><div class="icon">03</div><h3>Maintenance</h3><p>If an installed light or connection needs attention during the season, contact us and we’ll take care of it.</p></article>
          <article class="card"><div class="icon">04</div><h3>Removal</h3><p>After the season, we return on an agreed date and carefully remove the display and equipment.</p></article>
        </div>
      </div>
    </section>
    <section class="results">
      <div class="wrap split">
        <figure class="photo-card"><div class="photo-wrap">{img_tag("christmas-lights-porch-huntsville.webp", "Warm white Christmas lights installed on a porch and roofline in Huntsville, Alabama")}</div></figure>
        <div>
          <div class="kicker">Built for your home</div>
          <h2>Clean lines. Warm glow. No tangled storage bins.</h2>
          <p class="lead">Your display is measured and fitted to the house instead of pieced together from retail strings.</p>
          <ul>
            <li><strong>Rooflines and peaks.</strong> Even spacing and custom lengths shaped to the architecture.</li>
            <li><strong>Columns, trees, and shrubs.</strong> Mini-light wraps add depth beyond the roofline.</li>
            <li><strong>Walkway accents.</strong> Ground lighting can frame the approach and tie the design together.</li>
            <li><strong>Timers and connections.</strong> A practical setup designed for simple nightly operation.</li>
          </ul>
          <p class="offer">Residential installations start at $750. Final pricing depends on the home, design, and scope.</p>
        </div>
      </div>
    </section>
    <section id="gallery">
      <div class="wrap">
        <div class="section-head">
          <div class="kicker">Recent work</div>
          <h2>Real Huntsville-area installations.</h2>
          <p>Each display is custom-fit to the home’s roofline and landscape.</p>
        </div>
        <div class="lights-gallery">
          <figure class="shot">{img_tag("christmas-lights-roofline-huntsville.webp", "Custom warm white roofline and walkway Christmas lights on a brick home")}<figcaption>Roofline, columns, trees &amp; walkway</figcaption></figure>
          <figure class="shot">{img_tag("christmas-lights-porch-huntsville.webp", "Warm white roofline and red and white walkway Christmas lights")}<figcaption>Roofline, porch &amp; landscape</figcaption></figure>
        </div>
        <div class="gallery-more-lights">
          <figure class="shot">{img_tag("christmas-installation-6373.webp", "Multicolor Christmas lights along a roofline and garden bed, with a lit tree in the yard")}<figcaption>Multicolor roofline, tree &amp; garden bed</figcaption></figure>
          <figure class="shot">{img_tag("christmas-installation-5643.webp", "Warm white Christmas lights outlining the roof and dormers of a brick house")}<figcaption>Warm white roofline &amp; dormers</figcaption></figure>
        </div>
      </div>
    </section>
    <section class="reviews-section" id="reviews">
      <div class="wrap">
        <div class="reviews-head">
          <div class="kicker">Google reviews</div>
          <h2>Five-star feedback from local customers.</h2>
        </div>
        <div class="review-carousel" aria-label="Customer reviews">
          <div class="review-viewport"><div class="review-track" id="review-track">
            <article class="review-slide"><div class="review-card"><div class="review-meta"><div class="review-avatar" aria-hidden="true">S</div><div><div class="review-name">Samuel Krucay</div><div class="review-date">Google review</div></div></div><div class="review-stars" aria-label="5 out of 5 stars">★★★★★</div><blockquote class="review-quote">“Great service and beautiful Christmas lights! 🙌 Professional, friendly, and easy to work with. Highly recommend Purple’s Christmas Lights to anyone looking to make their home stand out during the holiday season! 🎄✨”</blockquote></div></article>
            <article class="review-slide" aria-hidden="true"><div class="review-card"><div class="review-meta"><div class="review-avatar" aria-hidden="true">T</div><div><div class="review-name">Tom Gerald</div><div class="review-date">Google review</div></div></div><div class="review-stars" aria-label="5 out of 5 stars">★★★★★</div><blockquote class="review-quote">“He did a great job on my house. Highly recommend him.”</blockquote></div></article>
            <article class="review-slide" aria-hidden="true"><div class="review-card"><div class="review-meta"><div class="review-avatar" aria-hidden="true">F</div><div><div class="review-name">Franz Georg Weber</div><div class="review-date">Google review</div></div></div><div class="review-stars" aria-label="5 out of 5 stars">★★★★★</div><blockquote class="review-quote">“Good service with amazing results”</blockquote></div></article>
          </div></div>
          <div class="review-controls">
            <button class="review-arrow" id="review-prev" type="button" aria-label="Previous review">‹</button>
            <div class="review-dots" id="review-dots" aria-label="Choose a review"></div>
            <button class="review-arrow" id="review-next" type="button" aria-label="Next review">›</button>
          </div>
        </div>
      </div>
    </section>
    <section class="process">
      <div class="wrap">
        <div class="section-head"><div class="kicker">Simple from start to finish</div><h2>Three steps to a brighter home.</h2></div>
        <div class="steps">
          <div class="step"><div class="num">01</div><h3>Send your address</h3><p>Share the property address, a front photo, and the areas you want illuminated.</p></div>
          <div class="step"><div class="num">02</div><h3>Approve the design</h3><p>We’ll provide a clear quote based on the layout, materials, and installation scope.</p></div>
          <div class="step"><div class="num">03</div><h3>Enjoy the display</h3><p>We install it, maintain it during the season, and return to remove it afterward.</p></div>
        </div>
      </div>
    </section>
    <section class="faq">
      <div class="wrap">
        <div class="section-head"><div class="kicker">Common questions</div><h2>Christmas light installation FAQs.</h2></div>
        {faq_html(faqs)}
        <p style="margin-top:22px"><a href="/blog/christmas-light-installation-huntsville/">Read the Huntsville Christmas-light installation guide</a></p>
      </div>
    </section>
{quote_panel("lights")}"""
    extra = [{
        "@type": "Service",
        "name": "Christmas Light Installation",
        "serviceType": "Residential Christmas and holiday light installation",
        "provider": {"@id": f"{SITE}/#business"},
        "areaServed": {"@type": "City", "name": "Huntsville", "addressRegion": "AL"},
        "description": "Custom-fit residential Christmas lighting supplied, installed, maintained during the season, and removed after the holidays by Purple's Pressure Washing.",
        "offers": {"@type": "Offer", "priceCurrency": "USD", "price": "750", "description": "Residential Christmas light installations start at $750. Final price depends on design, home size, and scope."},
    }]
    write(
        "christmas-lights/index.html",
        page(
            path="/christmas-lights/",
            title="Christmas Light Installation Huntsville AL | Purple's Pressure Washing",
            description="Professional Christmas light installation in Huntsville, Alabama. Custom-fit rooflines, trees, columns, and walkways with installation, maintenance, and removal included.",
            body=body,
            faqs=faqs,
            crumbs=[("Home", f"{SITE}/"), ("Christmas lights", f"{SITE}/christmas-lights/")],
            extra_graph=extra,
            current="/christmas-lights/",
            quote_href=LIGHTS_QUOTE,
            quote_label="Lights quote",
        ),
    )
    # silence unused vars from earlier draft
    _ = (w, h)


def blog() -> None:
    faqs = [
        ("Why do Huntsville driveways turn dark?", "Warm, humid weather lets algae and other organic material collect in concrete pores, especially on shaded or damp surfaces."),
        ("Should every exterior surface be pressure washed the same way?", "No. Durable concrete can take controlled mechanical cleaning. Siding, paint, and wood usually need lower pressure and a suitable cleaning solution."),
        ("How do I request a pressure-washing quote?", "Send the property address, surfaces to clean, and photos through the quote form, or call or text (659) 215-9295."),
    ]
    body = f"""    <section class="article-hero">
      <div class="wrap" style="width:min(860px,91%)">
        <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a> / Guides</nav>
        <div class="eyebrow">Local exterior cleaning guide</div>
        <h1>The Huntsville homeowner’s guide to pressure washing</h1>
        <p class="lead">What Alabama homeowners should know about driveway cleaning, sidewalk washing, patio cleaning, organic growth, surface safety, and choosing a pressure-washing service.</p>
        <nav class="toc" aria-label="On this page"><strong>In this guide</strong> <a href="#concrete">Concrete cleaning</a><a href="#climate">Huntsville conditions</a><a href="#surfaces">Different surfaces</a><a href="#timing">When to clean</a><a href="#professional">Hiring a professional</a></nav>
      </div>
    </section>
    <article class="article">
      <div class="wrap">
        <section id="concrete">
          <h2>Driveway and concrete cleaning in Huntsville</h2>
          <p>Concrete driveways, sidewalks, and front walkways gradually darken as dirt, algae, and other organic material collect in the pores of the surface. Professional concrete cleaning combines appropriate treatment, even surface cleaning, and a thorough rinse. The goal is a consistent result without visible stripes or unnecessary surface damage.</p>
          <p>Homeowners searching for driveway pressure washing in Huntsville often notice the largest visual improvement at the street-facing areas: the driveway apron, curb, sidewalk, and front approach. Cleaning these areas together generally produces a more uniform appearance.</p>
          <h3>Common concrete areas to clean</h3>
          <ul>
            <li>Residential driveways and driveway aprons</li>
            <li>Sidewalks, front walks, and concrete paths</li>
            <li>Concrete patios and backyard entertaining areas</li>
            <li>Curbs, steps, and small exterior hardscape surfaces</li>
          </ul>
          <p><a href="/driveway-concrete-cleaning-huntsville/">See Purple’s driveway and concrete cleaning page</a></p>
        </section>
        <section id="climate">
          <h2>Why Huntsville surfaces develop organic growth</h2>
          <p>Huntsville’s warm, humid conditions can encourage algae and mildew-like organic buildup, particularly in shaded areas that stay damp. North-facing walks, surfaces beneath trees, and concrete near irrigation often discolor faster than open areas that receive full sun.</p>
          <p>A cleaning plan should account for shade, drainage, landscaping, and the type of staining. Applying maximum pressure is not the answer to every stain. A suitable cleaning solution and controlled technique can reduce the need for aggressive pressure.</p>
        </section>
        <section id="surfaces">
          <h2>Pressure washing versus soft washing</h2>
          <p>“Pressure washing” is often used as a general term, but different exterior materials require different approaches. Durable concrete can usually tolerate controlled mechanical cleaning. Painted surfaces, siding, wood, and delicate masonry often require lower pressure and greater reliance on an appropriate cleaning solution.</p>
          <h3>Concrete driveways and sidewalks</h3>
          <p>A surface cleaner helps maintain an even distance from the concrete and can provide a more consistent finish than cleaning a large driveway with a narrow wand pattern.</p>
          <h3>Patios and outdoor living areas</h3>
          <p>Patio cleaning depends on the material. Concrete, pavers, natural stone, painted surfaces, and composite materials should not automatically be treated the same way. An inconspicuous test area is useful when the coating or material is uncertain.</p>
          <h3>Wood, fences, and painted furniture</h3>
          <p>These surfaces can be damaged by excessive pressure. Lower pressure, careful chemical selection, and a test spot are especially important. Loose paint or already-weathered fibers may need repair rather than stronger cleaning.</p>
          <p><a href="/house-soft-washing-huntsville/">Read about house soft washing in Huntsville</a></p>
        </section>
        <section id="timing">
          <h2>How often should exterior concrete be cleaned?</h2>
          <p>There is no single schedule for every Huntsville property. Many homeowners clean visible concrete when staining becomes noticeable, before listing a home, after a wet season, or ahead of outdoor gatherings. Shaded or frequently damp areas may need attention sooner than sunny, well-drained concrete.</p>
          <p>Routine cleaning can improve curb appeal and help keep slick organic buildup from accumulating on walking surfaces. It is also easier to evaluate cracks, wear, and drainage when the surface is clean.</p>
        </section>
        <section id="professional">
          <h2>Choosing a pressure-washing service in Huntsville, Alabama</h2>
          <p>A useful quote should identify the areas being cleaned and provide clear pricing before work begins. Photos, the property address, approximate dimensions, and a description of heavy staining can help a local pressure-washing company estimate the job accurately.</p>
          <h3>Questions worth asking</h3>
          <ul>
            <li>Which exact surfaces are included in the estimate?</li>
            <li>Will adjacent landscaping be protected and rinsed?</li>
            <li>Is the cleaning method appropriate for the specific material?</li>
            <li>Are heavily stained or rust-marked areas handled separately?</li>
            <li>What should be moved before the scheduled service?</li>
          </ul>
          <p>For homeowners comparing concrete cleaning, driveway washing, sidewalk pressure washing, or patio cleaning in the Huntsville area, the best starting point is a clear description and several current photos of the property.</p>
        </section>
        <section id="christmas-lights">
          <h2>Planning Christmas lights in Huntsville?</h2>
          <p>Purple’s also provides custom-fit residential Christmas light installation, including the agreed lights, professional installation, seasonal maintenance, and post-holiday removal.</p>
          <p><a href="/blog/christmas-light-installation-huntsville/">Read the Huntsville Christmas-light installation guide</a></p>
          <p><a href="/christmas-lights/">View Christmas light services and real installations</a></p>
        </section>
        <div class="quote-panel" style="margin-top:20px">
          <div>
            <h2>Request a free pressure-washing estimate</h2>
            <p>Purple’s Pressure Washing serves residential customers in the Huntsville area. Send the address, surfaces that need cleaning, and a few photos for a straightforward quote.</p>
          </div>
          <div class="quote-actions">
            <a class="btn primary quote-conversion" href="{WASH_QUOTE}" target="_blank" rel="noopener">Request a quote</a>
            <a class="phone" href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a>
          </div>
        </div>
      </div>
    </article>"""
    extra = [{
        "@type": "Article",
        "headline": "The Huntsville Homeowner's Guide to Pressure Washing",
        "description": "Practical guidance about driveway, sidewalk, patio, and exterior surface cleaning in Huntsville, Alabama.",
        "author": {"@type": "Organization", "name": BUSINESS, "url": f"{SITE}/"},
        "publisher": {"@id": f"{SITE}/#business"},
        "mainEntityOfPage": f"{SITE}/blog/",
        "dateModified": "2026-12-26",
        "image": f"{SITE}/assets/og-share.jpg",
        "about": ["pressure washing Huntsville AL", "driveway cleaning Huntsville", "sidewalk cleaning", "patio cleaning", "concrete cleaning", "house soft washing"],
    }]
    write(
        "blog/index.html",
        page(
            path="/blog/",
            title="Huntsville Pressure Washing Guide | Purple's Pressure Washing",
            description="A practical Huntsville homeowner's guide to driveway cleaning, sidewalk pressure washing, patio washing, algae removal, and exterior surface care.",
            body=body,
            faqs=faqs,
            crumbs=[("Home", f"{SITE}/"), ("Guides", f"{SITE}/blog/")],
            extra_graph=extra,
            og_type="article",
            current="/blog/",
        ),
    )


def blog_lights() -> None:
    faqs = [
        ("What does professional Christmas light installation include?", "Design and measurement, supplied lights and equipment, custom-fit installation, seasonal maintenance, and removal after the holidays."),
        ("How much do Purple's Christmas light installations cost?", "Residential installations currently start at $750. Final price depends on the home, design, and scope."),
        ("When should Huntsville homeowners schedule installation?", "Demand rises as Thanksgiving approaches, so earlier booking gives more choice of dates and materials."),
    ]
    body = f"""    <section class="article-hero">
      <div class="wrap" style="width:min(860px,91%)">
        <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/blog/">Guides</a> / Christmas lights</nav>
        <div class="eyebrow">Huntsville homeowner guide</div>
        <h1>Christmas light installation in Huntsville, Alabama</h1>
        <p class="lead">How a professional holiday-light service handles design, materials, safe installation, mid-season maintenance, and post-holiday removal.</p>
        <nav class="toc" aria-label="On this page"><strong>In this guide</strong> <a href="#included">What’s included</a><a href="#design">Design choices</a><a href="#price">Pricing</a><a href="#safety">Safety</a><a href="#timing">Timing</a></nav>
      </div>
    </section>
    <article class="article">
      <div class="wrap">
        {img_tag("christmas-lights-roofline-huntsville.webp", "Professional Christmas light installation on a Huntsville brick home", extra='class="feature"')}
        <section id="included">
          <h2>What professional Christmas light installation includes</h2>
          <p>A full-service installer does more than hang light strings. The process usually begins with a design and measurement of the roofline or landscape features. The installer then supplies the agreed lights, custom-fits the strands, installs clips and timers, checks the display, provides maintenance during the season, and returns after the holidays for removal.</p>
          <p>For homeowners, that means one point of contact and no need to buy mismatched retail strands, store bulky bins, or climb onto a roof.</p>
        </section>
        <section id="design">
          <h2>Designing a display for the house</h2>
          <p>The best displays follow the architecture. Roof peaks and gutters create the main outline; columns, small trees, shrubs, and walkways add depth. A simple roofline can look refined, while a larger design can connect multiple parts of the property without appearing cluttered.</p>
          <h3>Warm white or color?</h3>
          <p>Warm white C9 bulbs give brick homes a classic, consistent look. Red and white or multicolor combinations can feel more playful. The right choice depends on the home, existing landscape lighting, and the effect the homeowner wants from the street.</p>
          <h3>Commercial-grade, custom-fit strands</h3>
          <p>Custom-cut roofline strands avoid loose loops and awkward extra wire. Even bulb spacing and straight clips create the clean line people associate with a professional display.</p>
        </section>
        <section id="price">
          <h2>What affects Christmas-light installation pricing?</h2>
          <p>Price depends on the linear footage, roof height and pitch, access, number of peaks, design complexity, and whether the project includes columns, trees, shrubs, or ground lighting. Maintenance and removal are also part of a full-service quote.</p>
          <p class="note"><strong>Purple’s residential Christmas-light installations currently start at $750.</strong> A property address and clear front photo are usually enough to begin an estimate; the final price depends on the agreed design and scope.</p>
        </section>
        <section id="safety">
          <h2>Why homeowners hire an installer</h2>
          <p>Holiday decorating often combines ladders, roof edges, electrical connections, and short winter daylight. A professional installer brings the correct ladders, clips, cords, and installation process for the property. Unsafe weather or site conditions may still require rescheduling, because roof and ladder work should not be rushed.</p>
          <p>Homeowners should provide safe access to the property, disclose known electrical or structural problems, and make sure a working exterior outlet is available.</p>
        </section>
        <section id="timing">
          <h2>When to schedule in Huntsville</h2>
          <p>Demand rises quickly as Thanksgiving approaches, so earlier booking gives homeowners more choice of installation dates and materials. Removal normally happens after the holiday season on an agreed schedule. If a bulb or connection needs attention while the display is installed, a full-service provider can handle the maintenance instead of leaving the homeowner to troubleshoot from a ladder.</p>
        </section>
        <section>
          <h2>Choosing a local Christmas-light installer</h2>
          <p>Ask what the quote includes, who supplies and owns the lights, whether seasonal maintenance is included, when removal will occur, and how weather delays are handled. Look at real installations rather than stock photos so you can judge spacing, roofline alignment, and how the overall design looks on a finished home.</p>
        </section>
        <div class="quote-panel" style="margin-top:20px">
          <div>
            <h2>Get a Christmas-light quote</h2>
            <p>Purple’s Pressure Washing serves Huntsville and the surrounding area with custom-fit residential displays, seasonal maintenance, and removal.</p>
          </div>
          <div class="quote-actions">
            <a class="btn primary" href="{LIGHTS_QUOTE}" target="_blank" rel="noopener">Get a Christmas lights quote</a>
            <a class="phone" href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a>
          </div>
        </div>
      </div>
    </article>"""
    extra = [{
        "@type": "Article",
        "headline": "Christmas Light Installation in Huntsville: A Homeowner’s Guide",
        "description": "How professional Christmas light installation works in Huntsville, Alabama, including design, materials, pricing, maintenance, and removal.",
        "author": {"@type": "Organization", "name": BUSINESS, "url": f"{SITE}/"},
        "publisher": {"@id": f"{SITE}/#business"},
        "mainEntityOfPage": f"{SITE}/blog/christmas-light-installation-huntsville/",
        "datePublished": "2026-11-20",
        "dateModified": "2026-12-26",
        "image": f"{SITE}/assets/christmas-lights-roofline-huntsville.webp",
        "about": ["Christmas light installation Huntsville AL", "holiday light installation", "roofline Christmas lights", "professional Christmas lights"],
    }]
    write(
        "blog/christmas-light-installation-huntsville/index.html",
        page(
            path="/blog/christmas-light-installation-huntsville/",
            title="Christmas Light Installation in Huntsville: Homeowner Guide",
            description="A Huntsville homeowner's guide to professional Christmas light installation: design, materials, safety, pricing, maintenance, and removal.",
            body=body,
            faqs=faqs,
            crumbs=[
                ("Home", f"{SITE}/"),
                ("Guides", f"{SITE}/blog/"),
                ("Christmas light installation guide", f"{SITE}/blog/christmas-light-installation-huntsville/"),
            ],
            extra_graph=extra,
            og_type="article",
            current="/blog/",
            quote_href=LIGHTS_QUOTE,
            quote_label="Lights quote",
        ),
    )


def not_found() -> None:
    body = """    <section class="page-hero">
      <div class="wrap">
        <div class="eyebrow">Page not found</div>
        <h1>That page is not on this site.</h1>
        <p class="lead">The link may be outdated. Use the homepage, a service page, or call Purple’s Pressure Washing for help.</p>
        <div class="cta"><a class="btn primary" href="/">Back to the homepage</a><a class="btn light" href="/driveway-concrete-cleaning-huntsville/">Driveway cleaning</a></div>
      </div>
    </section>"""
    write(
        "404.html",
        page(
            path="/404.html",
            title="Page not found | Purple's Pressure Washing",
            description="The requested page was not found on the Purple's Pressure Washing website.",
            body=body,
            crumbs=[("Home", f"{SITE}/")],
            robots="noindex,follow",
        ),
    )


PAGES = [
    "/",
    "/christmas-lights/",
    "/blog/",
    "/blog/christmas-light-installation-huntsville/",
    "/driveway-concrete-cleaning-huntsville/",
    "/house-soft-washing-huntsville/",
    "/service-areas/hampton-cove/",
    "/service-areas/owens-cross-roads/",
    "/service-areas/madison-al/",
    "/service-areas/jones-valley-blossomwood/",
]


def sitemap_and_robots() -> None:
    urls = "\n".join(
        f"""  <url>
    <loc>{SITE}{path}</loc>
    <lastmod>2026-12-26</lastmod>
    <changefreq>{"weekly" if path == "/" else "monthly"}</changefreq>
    <priority>{"1.0" if path == "/" else "0.8"}</priority>
  </url>"""
        for path in PAGES
    )
    (ROOT / "sitemap.xml").write_text(
        f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
""",
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(
        """User-agent: *
Allow: /

Sitemap: https://purplesservices.com/sitemap.xml
""",
        encoding="utf-8",
    )
    print("wrote sitemap.xml and robots.txt")


def main() -> None:
    home()
    christmas()
    blog()
    blog_lights()
    build_service_and_area_pages()
    not_found()
    sitemap_and_robots()


if __name__ == "__main__":
    main()
