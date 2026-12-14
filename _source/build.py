#!/usr/bin/env python3
"""Builds the Somali American Partnership website.

  python3 build.py            -> site/ (multi-page, ready to host) and preview.html (single file)
  python3 build.py --final    -> same, with the gold review notes hidden

Page copy lives in this file. Figures, publications and datasets live in site/data/*.js
so they can be updated without touching page markup.
"""
import re, sys, json, math, shutil, pathlib, html

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "site"
REVIEW = "--final" not in sys.argv
BASE_URL = "https://www.sap-mn.com/"
ORG = "Somali American Partnership"
EMAIL = "ekram@sap-mn.org"
PHONE = "612-223-3343"
FONT_FILES = {"opensans.woff2": "src/fonts/opensans.woff2"}
FONT_CSS = '@font-face{font-family:"Open Sans";font-style:normal;font-display:swap;font-weight:300 800;src:url(%s) format("woff2")}\n'
FONTS = ""

NAV = [
    ("about", "About us", [("Who we are", "who-we-are"), ("Mission and vision", "mission"), ("Our approach", "approach"), ("Values", "values")]),
    ("work", "Our work", None),
    ("public-health", "Public health", []),
    ("research", "Research", [("Publications", "publications"), ("Community data", "community-data"), ("Impact", "impact")]),
    ("get-involved", "Get involved", [("Partner with us", "partner"), ("Donate", "donate"), ("Volunteer", "volunteer")]),
    ("contact", "Contact", []),
]

STAGES = [
    ("Early childhood development", "Learning starts at home, years before school. We work with parents and caregivers on early learning, child health and the local resources open to them, in the language and setting families are comfortable with."),
    ("Kindergarten readiness", "The move into school goes better when families know what to expect. We help families understand enrollment, early screening and their early learning options so children arrive ready and parents arrive informed."),
    ("K–12 academic success", "Students do better when someone knows them well. Mentoring and academic support sit alongside work with parents and schools, so that home and classroom are pulling in the same direction."),
    ("High school graduation", "Graduation is a milestone and a launch point. We help students stay on track and use options such as dual enrollment to earn college credit before they finish high school."),
    ("Postsecondary access", "Cost and paperwork keep capable students out of college. We guide students and families through college and career planning, applications and FAFSA completion."),
    ("Postsecondary completion", "Getting in is half the work. We stay connected to students after enrollment, because the credential, not the acceptance letter, is what changes a family's prospects."),
    ("Career readiness and employment", "Workforce development connects training to real jobs. We work with job seekers and with employers so that skills, expectations and openings line up."),
    ("Economic mobility", "A good job is one part of economic security. Entrepreneurship support, financial education and housing knowledge help families build assets and pass stability on to the next generation."),
]

WORK = [
    ("education", "Education and student success", "Early childhood through twelfth grade: mentoring, academic support and a working relationship between families and schools.",
     ["Early learning and kindergarten readiness support for families", "Youth mentoring and academic support", "Family–school connection and navigation"],
     "Students and a mentor working together at an SAP education session."),
    ("college-career", "College and career readiness", "Planning for life after high school, with practical help on the steps that most often stop students: applications, aid forms and early college credit.",
     ["College and career planning", "Dual enrollment guidance", "FAFSA completion support for students and families", "Postsecondary access and persistence"],
     "A student and family member completing a college or aid application with SAP staff."),
    ("workforce", "Workforce development", "Preparing people for work that pays and lasts, and working with employers on hiring and retaining talent from our community.",
     ["Career readiness and job search support", "Connections to training and credentials", "Employer partnerships"],
     "A workforce participant in training or at a partner workplace."),
    ("entrepreneurship", "Entrepreneurship", "Support for people starting and growing businesses, as a route to ownership, income and local jobs.",
     ["Guidance for new and growing business owners", "Financial education for entrepreneurs", "Connections to capital and technical assistance providers"],
     "A local business owner at their place of business."),
    ("wellbeing", "Youth and family wellbeing", "Young people do well when they belong somewhere and their families are involved. This area covers youth development, wellness and family engagement.",
     ["Youth development and leadership", "Wellness activities for young people", "Family and community engagement"],
     "Families at an SAP community event."),
    ("public-health", "Public health", "Trusted health information for Somali American families, and a clear path to care. Our first focus is the opioid crisis facing young people.",
     ["Culturally responsive health navigation: help finding care and wellness resources", "Health education for families, in Somali and English", "Connections to clinics and public health programs"],
     "SAP staff with a family at a health education session or resource event."),
    ("community-development", "Community and economic development", "Housing knowledge, financial education and community research that strengthen the conditions families live in.",
     ["Housing and financial education", "Community research and needs assessment", "Advocacy for systems that work for our community"],
     "Community members at a housing or financial education workshop."),
]

PARTNER_SECTORS = [
    ("education-partners", "Educational institutions", "Schools, districts, colleges and universities. Together we work on family engagement, dual enrollment, college access and the handoffs between one stage of education and the next."),
    ("employers", "Employers", "Businesses and industry groups. We work on hiring pathways, workplace readiness and retention, so that training leads to employment."),
    ("community-organizations", "Community organizations", "Nonprofits, faith institutions and neighborhood groups. No single organization covers the whole path, so we coordinate with those who serve the same families."),
    ("government", "Government agencies", "City, county and state agencies. We bring community knowledge into public programs and help families use the services already available to them."),
    ("philanthropy", "Philanthropic partners", "Foundations and donors. Their investment funds direct work with families and the research and coordination that make that work more effective."),
]


def note(text):
    if not REVIEW:
        return ""
    return '<span class="note">Review: %s</span>' % text


def photo(caption, cls=""):
    if not REVIEW:
        light = "photo-light" in cls
        return '<div class="photo panel %s" aria-hidden="true"><svg viewBox="0 0 64 64">%s</svg></div>' % (cls, mark("#12264b" if light else "#fff", "#c9982e"))
    return ('<figure class="photo %s"><figcaption><b>Photograph to be supplied by SAP</b>%s</figcaption></figure>' % (cls, caption))


def pathway():
    steps = "".join(
        '<li style="--i:%d"><button type="button" class="step-btn" aria-pressed="false" data-n="%d" data-title="%s" data-body="%s">'
        '<span class="t">%s</span></button></li>'
        % (i, i + 1, html.escape(t), html.escape(b), t) for i, (t, b) in enumerate(STAGES))
    return ('<div class="pathway"><ol class="steps">%s</ol>'
            '<ul class="foundations" aria-label="What supports every stage">'
            '<li><b>Family engagement</b><span>Parents and caregivers are partners at every stage, not an audience.</span></li>'
            '<li><b>Community partnerships</b><span>Schools, employers, agencies and community organizations each hold part of the path.</span></li>'
            '<li><b>Systems change</b><span>Where a policy or practice blocks families, we work with institutions to change it.</span></li></ul>'
            '<p class="foundations-label">Three foundations run beneath all eight stages. Choose a stage to see what it involves.</p>'
            '<div class="step-detail" aria-live="polite"></div></div>') % steps


def field(form, name, label, kind="text", required=True, hint="", options=None, auto=""):
    fid = "%s-%s" % (form, name)
    req = ' required aria-required="true"' if required else ""
    lab = '<label for="%s">%s%s</label>' % (fid, label, "" if required else ' <span class="hint">(optional)</span>')
    common = 'id="%s" name="%s" data-label="%s" data-name="%s"%s' % (fid, name, label, hint or label.lower(), req)
    if auto:
        common += ' autocomplete="%s"' % auto
    if kind == "textarea":
        ctl = "<textarea %s></textarea>" % common
    elif kind == "select":
        ctl = "<select %s>%s</select>" % (common, "".join("<option>%s</option>" % o for o in options))
    else:
        ctl = '<input type="%s" %s>' % (kind, common)
    return "<div>%s%s</div>" % (lab, ctl)


def page_head(title, lede, crumb):
    return ('<section class="page-head on-navy"><div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / %s</p>'
            '<h1>%s</h1><p class="lede">%s</p></div><div class="weave-thin" aria-hidden="true"></div></section>') % (crumb, title, lede)


def subnav(slug):
    items = [n for n in NAV if n[0] == slug][0][2]
    if items is None:
        items = [(t, a) for a, t, *_ in WORK if a != "public-health"]
    return ('<nav class="subnav" aria-label="On this page"><div class="wrap"><ul>%s</ul></div></nav>'
            % "".join('<li><a href="%s.html#%s">%s</a></li>' % (slug, a, t) for t, a in items))


# ---------------------------------------------------------------- pages

SDC_URL = "https://mn.gov/admin/assets/The%20Economic%20Status%20of%20Minnesotans%202026_tcm36-717691.pdf"
DEED_URL = "https://mn.gov/deed/newscenter/publications/trends/march-2026/somali.jsp"


def home():
    work_rows = "".join('<li><h3><a href="work.html#%s">%s</a></h3><p>%s</p></li>' % (a, t, d) for a, t, d, _, _ in WORK if a != "public-health")
    return """
<section class="hero on-navy">
  <div class="wrap hero-inner">
    <h1>Somali American Partnership</h1>
    <p class="tagline">Building pathways. Transforming systems. Advancing communities.</p>
    <p class="lede">We work alongside Somali American families on education, economic opportunity and health, from a child's first years to a family's economic footing.</p>
    <div class="actions"><a class="btn btn-gold" href="work.html">Explore our work</a><a class="btn btn-line" href="public-health.html">Public health</a><a class="btn btn-line" href="get-involved.html#partner">Partner with us</a></div>
  </div>
  <div class="weave" aria-hidden="true"></div>
</section>

<section class="band intro"><div class="wrap">
  <p class="statement">SAP is a community-based 501(c)(3) nonprofit in Minneapolis, serving Somali American children, youth and families across Minneapolis, Saint Paul and the Twin Cities.</p>
  <p class="intro-more">We remove barriers in education, work and health, and build research that shows what is working. <a class="more" href="about.html">About SAP</a></p>
</div></section>

<section class="band band-stone" id="pathway"><div class="wrap">
  <div class="head"><h2>The cradle-to-career pathway</h2>
  <p>Each stage of a young person's life sets up the next. A gap at any one of them, a missed kindergarten screening or an unfinished aid form, can close doors years later. We organize our work around eight stages so that no handoff is left to chance.</p></div>
  """ + pathway() + """
  <p style="margin-top:2rem"><a class="more" href="about.html#approach">How the framework guides our work</a></p>
</div></section>

<section class="band" id="impact" data-impact-section hidden><div class="wrap split">
  <div><h2>Our impact</h2>
  <p>Each figure is checked against our records and states the period it covers.</p>
  <p><a class="more" href="research.html#impact">How we report impact</a></p></div>
  <dl class="ledger" data-impact></dl>
</div></section>

<section class="band on-navy"><div class="wrap">
  <div class="head"><h2>Our work</h2><p>Our areas of work cover the whole pathway. Families often take part in more than one, and staff coordinate across them.</p></div>
  <ul class="rows rows-2">""" + work_rows + """</ul>
</div></section>

<section class="band" id="health"><div class="wrap">
  <div class="head"><h2>Public health</h2>
  <p>Trusted health information for Somali American families, in Somali and English, and a clear path to the care that already exists. Our first focus is the opioid crisis facing young people.</p></div>
  <div class="cols">
    <div><h3>Young people and the opioid crisis</h3><p>Fentanyl has reached young people in our community. We help parents understand what is happening, recognize the warning signs, talk with their children, carry naloxone and find treatment.</p></div>
    <div><h3>Adult health and staying connected to care</h3><p>We share practical health information and connect adults to clinics and public health programs, so that care continues before a problem becomes serious.</p></div>
  </div>
  <p class="od-note"><b>If someone may be overdosing, call 911.</b> Give naloxone if you have it. <a href="public-health.html#od-title">What to do in an overdose</a></p>
  <div class="actions" style="justify-content:center"><a class="btn btn-navy" href="public-health.html">Our public health work</a><a class="btn btn-line" href="contact.html">Request a family session</a></div>
</div></section>

<section class="band band-stone"><div class="wrap">
  <div class="head"><h2>What the data shows</h2>
  <p>Public records describe a young community that works hard and stays in Minnesota, but faces wide gaps in education, work and health.</p></div>
  <ol class="facts">
    <li><p>Somali Minnesotans are a young community. Half are <b>21 or younger</b>, against a statewide median age of 38.</p>
      <p class="src">Minnesota State Demographic Center, <a href=\"""" + SDC_URL + """\">The Economic Status of Minnesotans 2026</a></p></li>
    <li><p>Of Somali students who left a Minnesota high school between 2006 and 2020, <b>27%</b> went on to complete a college credential. For white students the figure was 42%.</p>
      <p class="src">Minnesota Department of Employment and Economic Development, <a href=\"""" + DEED_URL + """\">The Experience of Somali Youth in Minnesota</a>, 2026</p></li>
    <li><p>Eight to eleven years after high school, Somali young adults were more likely to be working in Minnesota than white peers. But <b>half</b> worked full-time, against 65% of white peers.</p>
      <p class="src">Same study</p></li>
    <li><p>Between 2019 and 2023, Somali Minnesotans were <b>at least twice as likely</b> as white Minnesotans to die of an opioid overdose. The true number is likely higher, because Somali deaths are often not recorded as Somali.</p>
      <p class="src">Sahan Journal analysis of Minnesota death records, <a href="https://sahanjournal.com/health/minnesota-opioid-fentanyl-overdose-deaths-race/">July 2024</a></p></li>
  </ol>
  <p style="margin-top:2rem"><a class="more" href="research.html">More data and research</a></p>
</div></section>

<section class="band on-navy closing"><div class="wrap">
  <h2>Work with us on the path from cradle to career.</h2>
  <p class="lede" style="margin-top:1.25rem;color:#dfe5f0">Schools, employers, public agencies, community organizations and funders each hold part of the pathway. No one moves these outcomes alone.</p>
  <div class="actions"><a class="btn btn-gold" href="get-involved.html#partner">Become a partner</a><a class="btn btn-line" href="get-involved.html#donate">Support our work</a><a class="more" href="contact.html">Contact us</a></div>
</div></section>
"""



# ---------------------------------------------------------------- the six pages

def sec(anchor, title, body, cls="section split"):
    return '<section class="%s" id="%s"><div><h2>%s</h2></div><div>%s</div></section>' % (cls, anchor, title, body)


def about_page():
    approach = ('<section class="section" id="approach"><div class="head"><h2>Our approach</h2>'
                '<p>We serve families directly and we work to change the systems that hold them back. Each makes the other possible. '
                'Our work follows eight stages, from early childhood to economic mobility, so that no handoff is left to chance.</p></div>'
                + pathway() +
                '<div class="cols" style="margin-top:3rem">'
                '<div><h3>Systems change</h3><p>When the same barrier appears for many families, the problem is the system, not the family. We document it and work with the institution that can fix it.</p></div>'
                '<div><h3>Community engagement</h3><p>Families set priorities with us. Our work begins with listening, in Somali and in English, where families already gather.</p></div>'
                '<div><h3>Partnerships</h3><p>Each stage of the pathway belongs to a different institution. We work with schools, colleges, employers, agencies and funders to connect them.</p></div>'
                '<div><h3>Equity and economic mobility</h3><p>We hold ourselves to outcomes that last: a credential earned, a stable job, a business started, a home secured.</p></div>'
                '</div></section>')
    return (page_head("About us", "A community-based nonprofit working for educational equity and economic mobility among Somali American families in the Twin Cities.", "About us")
            + subnav("about") + '<div class="wrap">'
            + sec("who-we-are", "Who we are",
                  '<p class="lede">SAP is a 501(c)(3) nonprofit rooted in the Somali American community of Minneapolis and Saint Paul.</p>'
                  '<p>Our staff share language, culture and lived experience with the families we work with, and that trust is the starting point for everything else.</p>'
                  "<p>We are a cradle-to-career organization. Rather than running separate programs for separate problems, we follow the whole course of a young person's development and work on the points where families most often meet barriers.</p>"
                  '<p>Alongside education and economic opportunity, our <a href="public-health.html">public health</a> department gives families trusted health information and a clear path to care.</p>')
            + sec("mission", "Mission and vision",
                  '<h3>Mission</h3><p class="lede">To remove systemic barriers, expand educational opportunity, strengthen economic mobility and improve long-term outcomes for our communities.</p>'
                  '<h3 style="margin-top:2rem">Vision</h3><p class="lede">A Twin Cities where every child has a clear path from early learning to a career, and every family can build lasting economic security.</p>')
            + approach
            + '<section class="section" id="values"><div class="head"><h2>Values</h2></div><div class="cols cols-3">'
              '<div><h3>Community leadership</h3><p>The people most affected by a problem understand it best. Community members shape our priorities and lead our work.</p></div>'
              "<div><h3>Equity</h3><p>Opportunity should not depend on a family's income, language or immigration history. We focus effort where barriers are highest.</p></div>"
              '<div><h3>Collaboration</h3><p>Lasting change is shared work. We build partnerships across sectors and share credit for results.</p></div>'
              '<div><h3>Evidence</h3><p>We collect data, listen to families and adjust course. We report what we find, including what did not work.</p></div>'
              "<div><h3>Generational commitment</h3><p>We measure success over years and across generations, from a child's first classroom to the household that child will one day lead.</p></div>"
              '</div></section>'
            + "</div>")


def work_page():
    rows = ""
    for a, t, d, items, _ in [w for w in WORK if w[0] != "public-health"]:
        link = ' <a class="more" href="public-health.html">Read more</a>' if a == "public-health" else ""
        inc = "; ".join([items[0]] + [x[0].lower() + x[1:] for x in items[1:]])
        rows += '<li id="%s"><h2>%s</h2><div><p>%s%s</p><p class="includes">Includes: %s.</p></div></li>' % (a, t, d, link, inc)
    return (page_head("Our work", "Six connected areas of education and economic work, from a child's first years to a family's economic footing. Our health work has its own department: <a href=\"public-health.html\">Public health</a>.", "Our work")
            + '<div class="wrap"><ul class="areas">' + rows + '</ul>'
            + '<section class="section split" id="take-part"><div><h2>Take part</h2></div><div>'
              '<p>Families and students can contact us directly. Schools and organizations can make a referral. Staff can speak with you in Somali or English.</p>'
              '<p><a class="btn btn-navy" href="contact.html">Ask about a program</a></p></div></section></div>')


def public_health_page():
    return (page_head("Public health", LEDE_PH, "Public health")
            + '<div class="wrap"><div class="sub sub-wide">' + public_health() + "</div></div>")


def research_page():
    return (page_head("Research", "Research, data and reporting on education, work and economic mobility in Minnesota's Somali American community.", "Research")
            + subnav("research") + '<div class="wrap">'
            + '<section class="section" id="publications"><div class="head"><h2>Publications</h2>'
              '<p>Research reports, policy briefs, community needs assessments and annual impact reports, free to download.</p></div>'
              '<div class="filters" role="search" aria-label="Filter publications">'
              '<div><label for="pub-q">Search publications</label><input type="search" id="pub-q" data-pub-q></div>'
              '<div><label for="pub-type">Type</label><select id="pub-type" data-pub-type><option value="">All types</option></select></div>'
              '<div><label for="pub-topic">Topic</label><select id="pub-topic" data-pub-topic><option value="">All topics</option></select></div></div>'
              '<div data-pubs data-empty="The first publications are in preparation. They will be listed here on release."></div></section>'
            + sec("community-data", "Community data",
                  '<p>Charts on education, employment and economic conditions, each with its source and date.</p><div data-datasets></div>')
            + sec("impact", "Impact",
                  '<p>We publish outcomes only after they have been verified against our records, with the reporting period and a definition of what was counted.</p>'
                  '<dl class="ledger" data-impact></dl>'
                  '<p class="empty" data-impact-empty>We are preparing our first verified figures. They will cover students supported, families engaged, educational opportunities expanded, workforce participants supported, community partnerships, and research and community initiatives.</p>')
            + "</div>")


def involved_page():
    sectors = "".join("<li><h3>%s</h3><p>%s</p></li>" % (t, d) for _, t, d in PARTNER_SECTORS)
    return (page_head("Get involved", "Partner with us, give, or volunteer your time.", "Get involved")
            + subnav("get-involved") + '<div class="wrap">'
            + '<section class="section" id="partner"><div class="head"><h2>Partner with us</h2>'
              '<p>The pathway from cradle to career crosses many institutions. We work with five kinds of partner, each holding a different part of it.</p></div>'
              '<div class="split split-even"><ul class="rows">' + sectors + '</ul>'
              '<form data-form="partnership" data-subject="Partnership inquiry"><h3>Start a conversation</h3>'
              '<div class="two">' + field("partner", "name", "Your name", auto="name") + field("partner", "organization", "Organization", auto="organization") + '</div>'
            + field("partner", "email", "Email address", "email", hint="your email address", auto="email")
            + field("partner", "sector", "Type of organization", "select", options=[t for _, t, _ in PARTNER_SECTORS] + ["Other"])
            + field("partner", "message", "What would you like to work on together?", "textarea", hint="a short description of the partnership you have in mind")
            + '<div><button class="btn btn-navy" type="submit">Send partnership inquiry</button></div><p class="form-status" role="status" aria-live="polite"></p></form></div></section>'
            + sec("donate", "Donate",
                  '<p class="lede">Gifts fund direct work with families and the research behind it.</p>'
                  '<p>Somali American Partnership is a 501(c)(3) nonprofit organization. Contributions are tax-deductible to the extent allowed by law.</p>'
                  '<p>Secure online giving is being set up. Until then, contact us to make a gift and we will send a receipt for your records.</p>'
                  '<p><a class="btn btn-gold" href="mailto:%s?subject=Making%%20a%%20gift">Email us about giving</a></p>' % EMAIL)
            + '<section class="section split" id="volunteer"><div><h2>Volunteer</h2><p>Mentor a student, help at a community event or share a professional skill. Tell us what you would like to do and when you are available.</p></div>'
              '<form data-form="volunteer" data-subject="Volunteer application"><div class="two">' + field("vol", "name", "Your name", auto="name") + field("vol", "email", "Email address", "email", hint="your email address", auto="email") + '</div>'
              '<div class="two">' + field("vol", "phone", "Phone number", "tel", required=False, auto="tel") + field("vol", "interest", "Area of interest", "select", options=["Mentoring students", "College and career support", "Community events", "Professional skills", "Not sure yet"]) + '</div>'
            + field("vol", "message", "Availability and anything else we should know", "textarea", required=False)
            + '<div><button class="btn btn-navy" type="submit">Send volunteer application</button></div><p class="form-status" role="status" aria-live="polite"></p></form></section>'
            + "</div>")


def contact_page():
    return (page_head("Contact us", "Questions about our programs, our research or working together are all welcome. Staff can speak with you in Somali or English.", "Contact")
            + '<div class="wrap"><section class="section split" id="general"><div><h2>Reach us</h2><ul class="contact-list">'
              '<li><b>Office</b><address>2833 13th Ave S, Suite 225<br>Minneapolis, MN 55407</address></li>'
              '<li><b>Phone</b><a href="tel:+16122233343">%s</a></li><li><b>Email</b><a href="mailto:%s">%s</a></li></ul>'
              '<p style="margin-top:1.5rem">Families, students and organizations making a referral can use this form and choose a program area.</p></div>'
              '<form data-form="contact" data-subject="Website inquiry"><div class="two">' % (PHONE, EMAIL, EMAIL)
            + field("contact", "name", "Your name", auto="name") + field("contact", "email", "Email address", "email", hint="your email address", auto="email") + '</div><div class="two">'
            + field("contact", "phone", "Phone number", "tel", required=False, auto="tel")
            + field("contact", "topic", "What is this about?", "select", options=["General question", "A program for me or my family", "Making a referral", "Partnership", "Research or data", "Media"]) + '</div>'
            + field("contact", "area", "Program area, if any", "select", required=False, options=["Not about a program"] + [w[1] for w in WORK if w[0] != "public-health"] + ["Public health"])
            + field("contact", "message", "Your message", "textarea", hint="your message")
            + '<div><button class="btn btn-navy" type="submit">Send message</button></div><p class="form-status" role="status" aria-live="polite"></p></form></section></div>')


NALOXONE = "https://www.health.state.mn.us/communities/overdose/harmreduce/naloxone.html"
MDH_OVERDOSE = "https://www.health.mn.gov/communities/opioids/basics/overdose.html"
GOOD_SAM = "https://www.revisor.mn.gov/statutes/cite/604A.05"


def public_health():
    return (
        '<div class="split"><div><h2>What we do</h2></div><div>'
        '<p class="lede">We give families clear health information they can trust, in Somali and English, and we connect them to the clinics and public health services that already exist.</p>'
        '<p>SAP does not provide medical care or addiction treatment. Our role is to make sure families know what is happening, know what to do, and can reach the people who treat it.</p>'
        '</div></div>'

        '<div class="cols">'
        '<div><h2>Young people and the opioid crisis</h2>'
        '<p>Fentanyl has reached young people in our community. Parents often learn about it too late, and stigma keeps families from asking for help. We help families understand what is happening and what to do about it.</p>'
        '<ul class="checks">'
        '<li>What fentanyl is, and why pills bought outside a pharmacy are dangerous</li>'
        '<li>Warning signs of drug use and of an overdose</li>'
        '<li>How to talk with young people about drugs</li>'
        '<li>Where to get naloxone, and how to use it</li>'
        '<li>Where to find treatment and recovery support</li>'
        '</ul></div>'
        '<div><h2>Adult health and staying connected to care</h2>'
        '<p>Many adults go without regular care until a problem becomes serious. We share practical health information and connect people to clinics and public health programs, so that care continues.</p>'
        '<ul class="checks">'
        '<li>Health information sessions in Somali and English</li>'
        '<li>Help finding a clinic and keeping regular appointments</li>'
        '<li>Connections to county and state public health programs</li>'
        '</ul></div>'
        '</div>'

        '<aside class="alert" aria-labelledby="od-title"><h2 id="od-title">If someone may be overdosing</h2>'
        '<p>Signs include very small pupils, trouble breathing, and not waking up.</p>'
        '<ol>'
        '<li><b>Call 911.</b></li>'
        '<li><b>Give naloxone</b> if you have it.</li>'
        '<li><b>Give rescue breaths</b> and stay with the person until help arrives.</li>'
        '</ol>'
        '<p>Minnesota\'s <a href="%s">Good Samaritan law</a> gives legal protection to a person who calls for help for someone who is overdosing. '
        'For step-by-step naloxone help, call Minnesota Poison Control at <a href="tel:+18002221222">1-800-222-1222</a>, any time. '
        'Steps from the <a href="%s">Minnesota Department of Health</a>.</p>'
        '</aside>'

        '<div><h2>How we work</h2><div class="cols">'
        '<div><h3>In Somali and English</h3><p>Information is shared in the language families use at home, by people they know.</p></div>'
        '<div><h3>With imams, elders and parents</h3><p>Stigma stops more families than missing facts. Faith and community leaders help make it safe to talk about addiction and to ask for help.</p></div>'
        '<div><h3>Through schools and youth programs</h3><p>Our education work already reaches young people and parents, so health information travels the same route.</p></div>'
        '<div><h3>Referral, not treatment</h3><p>When a family needs care, we connect them to clinics, treatment programs and public health services, and follow up.</p></div>'
        '</div></div>'

        '<div><h2>Resources you can use now</h2><ul class="contact-list">'
        '<li><b>Emergency</b>Call <a href="tel:911">911</a></li>'
        '<li><b>Find naloxone near you</b><a href="%s">Minnesota Department of Health naloxone page and Naloxone Finder</a></li>'
        '<li><b>Find treatment in Minnesota</b><a href="https://fasttrackermn.org/">Fast-Tracker</a>, the state\'s searchable list of mental health and substance use treatment</li>'
        '<li><b>Treatment referral helpline</b>SAMHSA National Helpline, free and confidential, 24 hours: <a href="tel:+18006624357">1-800-662-4357</a></li>'
        '<li><b>Naloxone help by phone</b>Minnesota Poison Control, 24 hours: <a href="tel:+18002221222">1-800-222-1222</a></li>'
        '</ul></div>'

        '<div><h2>Bring a session to your community</h2>'
        '<p>Mosques, schools, parent groups and community organizations can ask us to hold a family information session. Families can also contact us directly. Staff can speak with you in Somali or English.</p>'
        '<p><a class="btn btn-navy" href="contact.html">Request a session or ask a question</a></p></div>'
    ) % (GOOD_SAM, MDH_OVERDOSE, NALOXONE)


LEDE_PH = [w for w in WORK if w[0] == "public-health"][0][2]


def all_pages():
    return [
        ("index", "index", "Somali American Partnership | Cradle-to-career pathways in the Twin Cities",
         "Somali American Partnership works with families, schools, employers and public systems to build equitable pathways from cradle to career across Minneapolis and Saint Paul.", home()),
        ("about", "about", "About us | %s" % ORG, "Who we are, our mission and vision, our cradle-to-career approach and our values.", about_page()),
        ("work", "work", "Our work | %s" % ORG, "Six connected areas of education and economic work, from early childhood to economic mobility.", work_page()),
        ("public-health", "public-health", "Public health | %s" % ORG, LEDE_PH, public_health_page()),
        ("research", "research", "Research | %s" % ORG, "Publications, community data and verified impact from Somali American Partnership.", research_page()),
        ("get-involved", "get-involved", "Get involved | %s" % ORG, "Partner with us, donate or volunteer with Somali American Partnership.", involved_page()),
        ("contact", "contact", "Contact us | %s" % ORG, "Contact Somali American Partnership in Minneapolis about programs, partnerships and research.", contact_page()),
    ], (lambda h: h)


def _star(cx, cy, R, r):
    return " ".join("%.2f,%.2f" % (cx + (R if i % 2 == 0 else r) * math.sin(i * math.pi / 5), cy - (R if i % 2 == 0 else r) * math.cos(i * math.pi / 5)) for i in range(10))


def mark(a="var(--a)", g="var(--b)"):
    """The SAP mark: five people joined at the centre form a star."""
    heads = "".join('<circle cx="%.2f" cy="%.2f" r="5" fill="%s"/>' % (32 + 27 * math.sin(i * 2 * math.pi / 5), 34 - 27 * math.cos(i * 2 * math.pi / 5), a) for i in range(5))
    return '<polygon points="%s" fill="%s"/>%s' % (_star(32, 34, 19.5, 9), g, heads)


def logos(uid):
    return '<span class="brand-logo" aria-hidden="true"><svg viewBox="0 0 64 64">%s</svg></span>' % mark()


def brand(uid):
    return ('<a class="brand" href="index.html" aria-label="%s, home">%s'
            '<span class="brand-name"><span>Somali American</span><span>Partnership</span></span></a>' % (ORG, logos(uid)))


def header(current):
    items = "".join('<li><a class="nav-link" data-page="%s" href="%s.html"%s>%s</a></li>' % (slug, slug, ' aria-current="page"' if slug == current else "", label)
                    for slug, label, _ in NAV)
    return ('<a class="skip" href="#main">Skip to main content</a>'
            '<header class="site-header"><div class="wrap">%s'
            '<button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav">Menu</button>'
            '<nav class="nav" id="site-nav" aria-label="Main"><ul>%s<li><a class="btn btn-gold" href="get-involved.html#donate">Donate</a></li></ul></nav>'
            '</div></header>') % (brand("h"), items)


def footer():
    links = "".join('<li><a href="%s.html">%s</a></li>' % (s_, l) for s_, l, _ in NAV)
    return ('<footer class="site-footer"><div class="weave-thin" aria-hidden="true"></div><div class="wrap"><div class="foot-top"><div>%s'
            '<address>2833 13th Ave S, Suite 225<br>Minneapolis, MN 55407<br><a href="tel:+16122233343">%s</a><br><a href="mailto:%s">%s</a></address>%s</div>'
            '<div><h2>Newsletter</h2><p style="margin-bottom:1rem">Research releases, program news and events, sent by email.</p>'
            '<form data-form="newsletter" data-subject="Newsletter subscription"><div><label for="news-email">Email address</label>'
            '<input type="email" id="news-email" name="email" data-label="Please subscribe this address" data-name="your email address" required aria-required="true" autocomplete="email"></div>'
            '<button class="btn btn-gold" type="submit">Subscribe</button><p class="form-status" role="status" aria-live="polite"></p></form>%s</div></div>'
            '<nav class="foot-links" aria-label="Footer"><ul>%s</ul></nav>'
            '<div class="legal"><span>&copy; 2026 Somali American Partnership. A 501(c)(3) nonprofit organization. Contributions are tax-deductible to the extent allowed by law.</span>%s</div>'
            '</div></footer>') % (brand("f"), PHONE, EMAIL, EMAIL, note("add social media links."), note("connect a newsletter service (Mailchimp, Constant Contact or similar)."), links, note("add EIN and a privacy policy link."))


def document(title, desc, body, slug, css, scripts, extra_head=""):
    canonical = BASE_URL + ("" if slug == "index" else slug + ".html")
    return ('<!doctype html>\n<html lang="en"%s><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">'
            '<meta property="og:type" content="website"><meta property="og:site_name" content="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">'
            '<meta name="theme-color" content="#12264b"><link rel="icon" href="assets/favicon.svg">%s%s%s</head><body>%s%s</body></html>\n'
            ) % (' class="review"' if REVIEW else "", title, desc, canonical, ORG, title, desc, canonical, FONTS, css, extra_head, body, scripts)


JSONLD = '<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org", "@type": "NGO", "name": ORG, "url": BASE_URL, "telephone": "+1-" + PHONE, "email": EMAIL,
    "address": {"@type": "PostalAddress", "streetAddress": "2833 13th Ave S, Suite 225", "addressLocality": "Minneapolis", "addressRegion": "MN", "postalCode": "55407", "addressCountry": "US"},
    "areaServed": "Minneapolis–Saint Paul metropolitan area"}) + "</script>"

DATA = {
    "config.js": "/* Site settings. Set formEndpoint to a form service URL to send forms directly;\n   leave it empty and forms open the visitor's email app addressed to `email`. */\nwindow.SAP_CONFIG = { email: \"%s\", formEndpoint: \"\" };\n" % EMAIL,
    "impact.js": "/* Verified outcomes. Leave value as null until the figure is checked against records.\n   Example: { label: \"Students supported\", value: \"1,240\", period: \"July 2025 to June 2026\", source: \"SAP program records\" } */\nwindow.SAP_IMPACT = [\n"
                 + ",\n".join('  { label: "%s", value: null, period: "", source: "", definition: "%s" }' % x for x in [
                     ("Students supported", "Individual students who took part in an SAP education program."),
                     ("Families engaged", "Households that worked with SAP staff at least once."),
                     ("Educational opportunities expanded", "For example dual enrollment courses started or FAFSA forms completed."),
                     ("Workforce participants supported", "People who received career readiness or job placement support."),
                     ("Community partnerships", "Organizations with a confirmed, active partnership."),
                     ("Research and community initiatives", "Studies, assessments and initiatives completed or under way.")]) + "\n];\n",
    "publications.js": "/* Research library. Add one entry per publication, newest date first or in any order.\n   type:  Research report | Policy brief | Needs assessment | Impact report | Data brief | Guide\n   file:  path to the PDF in /publications, or a full URL.\n   Delete the sample entry before launch. */\nwindow.SAP_PUBLICATIONS = [\n  { sample: true, title: \"Title of the publication\", type: \"Research report\", topic: \"Postsecondary access\", date: \"2026-01\",\n    summary: \"Two sentences on the question the publication asks and what it found.\", file: \"\", format: \"PDF\" }\n];\n",
    "community-data.js": "/* Community data charts. Every dataset needs a source.\n   Example: { title: \"...\", summary: \"...\", unit: \"%\", source: \"Minnesota Department of Education, 2025\",\n              rows: [ { label: \"Group A\", value: 62 }, { label: \"Group B\", value: 71 } ] } */\nwindow.SAP_DATASETS = [\n  { title: \"Completed a college credential\", summary: \"Students who left a Minnesota high school between 2006 and 2020.\", unit: \"%\",\n    source: \"Minnesota Department of Employment and Economic Development, The Experience of Somali Youth in Minnesota, March 2026\",\n    rows: [ { label: \"Somali students\", value: 27 }, { label: \"White students\", value: 42 } ] },\n  { title: \"Working full-time, 8 to 11 years after high school\", summary: \"Young adults who left high school between 2007 and 2016 and were employed in Minnesota.\", unit: \"%\",\n    source: \"Minnesota Department of Employment and Economic Development, The Experience of Somali Youth in Minnesota, March 2026\",\n    rows: [ { label: \"Somali young adults\", value: 50 }, { label: \"White young adults\", value: 65 } ] }\n];\n",
}
DATA_ORDER = ["config.js", "impact.js", "publications.js", "community-data.js"]


def build():
    css = (ROOT / "src/site.css").read_text()
    js = (ROOT / "src/site.js").read_text()
    if OUT.exists():
        shutil.rmtree(OUT)
    for d in ("assets", "data", "publications", "images"):
        (OUT / d).mkdir(parents=True)
    import base64
    for name, src in FONT_FILES.items():
        shutil.copy(ROOT / src, OUT / "assets" / name)
    b64 = ["data:font/woff2;base64," + base64.b64encode((ROOT / src).read_bytes()).decode() for src in FONT_FILES.values()]
    (OUT / "assets/site.css").write_text(FONT_CSS % "opensans.woff2" + css)
    css_inline = FONT_CSS % b64[0] + css
    (OUT / "assets/site.js").write_text(js)
    for name, text in DATA.items():
        if name == "publications.js" and not REVIEW:
            text = text[:text.index("window.SAP_PUBLICATIONS")] + "window.SAP_PUBLICATIONS = [];\n"
        (OUT / "data" / name).write_text(text)
    (OUT / "assets/favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -4 76 76"><rect x="-6" y="-4" width="76" height="76" fill="#12264b"/>%s</svg>' % mark("#fff", "#c9982e"))
    (OUT / "publications/README.txt").write_text("Put publication PDFs here and reference them from data/publications.js.\n")
    (OUT / "images/README.txt").write_text("Put photographs and the SAP logo here. See CONTENT-CHECKLIST.md.\n")
    scripts = "".join('<script src="data/%s"></script>' % n for n in DATA_ORDER) + '<script src="assets/site.js"></script>'
    PAGES, fix = all_pages()
    routes = ""
    for slug, top, title, desc, main in PAGES:
        body = fix(header(top)) + '<main id="main">' + main + "</main>" + fix(footer())
        (OUT / (slug + ".html")).write_text(document(title, desc, body, slug, '<link rel="preload" href="assets/opensans.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="assets/site.css">', scripts, JSONLD if slug == "index" else ""))
        routes += '<div class="route" id="route-%s" data-top="%s" data-title="%s" hidden>%s</div>' % (slug, top, html.escape(title), main)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join("  <url><loc>%s%s</loc></url>\n" % (BASE_URL, "" if p[0] == "index" else p[0] + ".html") for p in PAGES) + "</urlset>\n")
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % BASE_URL)

    # Single-file preview: every page in one document, links turned into #/page/anchor routes
    body = fix(header("index")) + '<main id="main">' + routes + "</main>" + fix(footer())
    body = re.sub(r'href="([a-z-]+)\.html(?:#([\w-]+))?"', lambda m: 'href="#/%s%s"' % (m.group(1), "/" + m.group(2) if m.group(2) else ""), body)
    body = body.replace('href="#main"', 'href="#main" onclick="document.getElementById(\'main\').scrollIntoView();return false"')
    inline = "<script>" + "\n".join(DATA[n] for n in DATA_ORDER) + "\n" + js + "</script>"
    (ROOT / "SAP-website-preview.html").write_text(document(PAGES[0][2], PAGES[0][3], body, "index", "<style>" + css_inline + "</style>", inline, '<meta name="robots" content="noindex">').replace('<link rel="icon" href="assets/favicon.svg">', ""))
    print("built", len(PAGES), "pages; review notes", "on" if REVIEW else "off")


if __name__ == "__main__":
    build()
