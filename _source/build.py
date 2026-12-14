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
FONT_FILES = {"archivo.woff2": "src/fonts/archivo.woff2",
              "literata.woff2": "src/fonts/literata.woff2"}
FONT_CSS = ('@font-face{font-family:"Archivo Variable";font-style:normal;font-display:swap;font-weight:100 900;font-stretch:62%% 125%%;src:url(%s) format("woff2")}'
            '@font-face{font-family:"Literata Variable";font-style:normal;font-display:swap;font-weight:200 900;src:url(%s) format("woff2")}\n')
FONTS = ""

NAV = [
    ("about", "About us", [("Who we are", "who-we-are"), ("Mission and vision", "mission"), ("Organizational values", "values")]),
    ("approach", "Our approach", [("Cradle-to-career framework", "framework"), ("Systems change", "systems-change"), ("Community engagement", "community-engagement"), ("Collaborative partnerships", "partnerships"), ("Equity and economic mobility", "equity")]),
    ("work", "Our work", [("Education and student success", "education"), ("College and career readiness", "college-career"), ("Workforce development", "workforce"), ("Entrepreneurship", "entrepreneurship"), ("Youth and family wellbeing", "wellbeing"), ("Public health", "public-health"), ("Community and economic development", "community-development")]),
    ("research", "Research & impact", [("Research and publications", "publications"), ("Community data", "community-data"), ("Impact reports", "impact-reports"), ("Community stories", "stories"), ("Resources and insights", "resources")]),
    ("partners", "Our partners", [("Educational institutions", "education-partners"), ("Employers", "employers"), ("Community organizations", "community-organizations"), ("Government agencies", "government"), ("Philanthropic partners", "philanthropy")]),
    ("get-involved", "Get involved", [("Become a partner", "become-a-partner"), ("Donate", "donate"), ("Volunteer", "volunteer"), ("Support our work", "support")]),
    ("contact", "Contact", [("General inquiries", "general"), ("Program inquiries", "programs"), ("Partnership opportunities", "partnership-opportunities")]),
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
            '<h1>%s</h1><p class="lede">%s</p></div></section>') % (crumb, title, lede)


def subnav(slug):
    items = [n for n in NAV if n[0] == slug][0][2]
    return ('<nav class="subnav" aria-label="On this page"><div class="wrap"><ul>%s</ul></div></nav>'
            % "".join('<li><a href="%s.html#%s">%s</a></li>' % (slug, a, t) for t, a in items))


# ---------------------------------------------------------------- pages

def home():
    work_rows = "".join('<li><h3><a href="work.html#%s">%s</a></h3><p>%s</p></li>' % (a, t, d) for a, t, d, _, _ in WORK)
    sectors = "".join('<div><h3>%s</h3><p><a class="more" href="partners.html#%s">How we work together</a></p></div>' % (t, a) for a, t, _ in PARTNER_SECTORS)
    return """
<section class="hero on-navy"><div class="wrap hero-grid">
  <div class="hero-copy">
    <h1><span>Building pathways.</span><span>Transforming systems.</span><span>Advancing communities.</span></h1>
    <p class="lede">Somali American Partnership works alongside communities, educational institutions, employers, and public systems to create equitable pathways from cradle to career and advance long-term economic mobility for children and families.</p>
    <div class="actions"><a class="btn btn-gold" href="work.html">Explore our work</a><a class="btn btn-line" href="approach.html">Discover our approach</a><a class="more" href="get-involved.html#become-a-partner">Partner with us</a></div>
  </div>
  """ + photo("Hero image. A real moment from SAP's work in Minneapolis or Saint Paul: students, families or staff, photographed with consent. Portrait orientation.", "tall") + """
</div></section>

<section class="band after-hero"><div class="wrap split">
  <div><h2>One organization, the whole path from a child's first years to a family's economic footing.</h2></div>
  <div>
    <p class="lede">Somali American Partnership (SAP) is a community-based 501(c)(3) nonprofit serving children, youth, individuals and families across Minneapolis, Saint Paul and the surrounding Twin Cities metropolitan area.</p>
    <p>We work to remove systemic barriers, expand educational opportunity and strengthen economic mobility. That takes more than programs. It takes direct work with families, lasting partnerships with the institutions that shape their lives, and research that shows what is working and what is not.</p>
    <p><a class="more" href="about.html">About SAP</a></p>
  </div>
</div></section>

<section class="band band-stone" id="pathway"><div class="wrap">
  <div class="head"><h2>The cradle-to-career pathway</h2>
  <p>Each stage of a young person's life sets up the next. A gap at any one of them, a missed kindergarten screening or an unfinished aid form, can close doors years later. We organize our work around eight stages so that no handoff is left to chance.</p></div>
  """ + pathway() + """
  <p style="margin-top:2rem"><a class="more" href="approach.html#framework">How the framework guides our work</a></p>
</div></section>

<section class="band" id="impact"><div class="wrap split">
  <div><h2>Our impact, reported with evidence</h2>
  <p>We publish outcomes only after they have been verified against our records. Each figure will carry its reporting period and a definition of what was counted.</p>
  """ + note("the current site shows 1,500+ youth, 450+ families, 120+ workshops and 25+ partners. Confirm these against records, then enter them in data/impact.js.") + """
  <p><a class="more" href="research.html#impact-reports">Impact reports</a></p></div>
  <dl class="ledger" data-impact></dl>
</div></section>

<section class="band on-navy"><div class="wrap">
  <div class="head"><h2>Our work</h2><p>Our areas of work cover the whole pathway. Families often take part in more than one, and staff coordinate across them.</p></div>
  <div class="split split-even">
    """ + photo("An SAP program in session: a workshop, mentoring session or family meeting. Landscape orientation.", "tall") + """
    <ul class="rows">""" + work_rows + """</ul>
  </div>
</div></section>

<section class="band"><div class="wrap split">
  <div><h2>Research and insights</h2>
  <p>Good decisions about our community need good information about it. SAP gathers community knowledge and publishes research, reports and data on education, workforce and economic mobility among Somali American families in Minnesota.</p>
  <p><a class="btn btn-navy" href="research.html">Visit the research library</a></p></div>
  <div><h3 style="margin-bottom:1rem">Latest publications</h3>
  <div data-pubs data-limit="3" data-empty="The first publications are in preparation. They will be listed here on release."></div></div>
</div></section>

<section class="band band-stone"><div class="wrap">
  <div class="head"><h2>Progress at this scale is shared work</h2>
  <p>No school, employer or agency can move these outcomes alone, and neither can we. SAP works with five kinds of partner, each holding a different part of the pathway.</p></div>
  <div class="cols cols-5">""" + sectors + """</div>
  <p class="small" style="margin-top:2rem">Partner names and logos appear on this site once each partner has confirmed the listing.</p>
</div></section>

<section class="band"><div class="wrap split split-wide-left">
  """ + photo("Portrait of a student, parent or community member whose story SAP will tell, taken and published with written consent.", "photo-light tall") + """
  <div><h2>Community stories</h2>
  <p>Numbers show scale. Stories show what changed for one student or one family, in their own words.</p>
  <p>We publish a story only with the written consent of the people in it, and they can ask us to remove it at any time.</p>
  <p class="empty">The first community stories are being gathered and will appear here.</p>
  <p><a class="more" href="research.html#stories">About our community stories</a></p></div>
</div></section>

<section class="band on-navy closing"><div class="wrap">
  <h2>Work with us on the path from cradle to career.</h2>
  <div class="actions"><a class="btn btn-gold" href="get-involved.html#become-a-partner">Become a partner</a><a class="btn btn-line" href="get-involved.html#donate">Support our work</a><a class="more" href="contact.html">Contact us</a></div>
</div></section>
"""


def about():
    return page_head("About Somali American Partnership", "A community-based organization working for educational equity and economic mobility across the Twin Cities.", "About us") + subnav("about") + """
<div class="wrap">
<section class="section split" id="who-we-are">
  <div><h2>Who we are</h2>""" + photo("SAP staff and community members together, at the office or a community event.", "photo-light wide") + """</div>
  <div><p class="lede">SAP is a 501(c)(3) nonprofit rooted in the Somali American community of Minneapolis and Saint Paul.</p>
  <p>We serve children, youth, individuals and families across the Twin Cities metropolitan area. Our staff share language, culture and lived experience with the families we work with, and that trust is the starting point for everything else.</p>
  <p>We are a cradle-to-career organization. Rather than running separate programs for separate problems, we follow the whole course of a young person's development and work on the points where families most often meet barriers.</p>
  """ + note("the current site gives a founding date of December 2024. Confirm before publishing an organizational history here.") + """</div>
</section>

<section class="section split" id="mission">
  <div><h2>Mission and vision</h2></div>
  <div><h3>Mission</h3>
  <p class="lede">To remove systemic barriers, expand educational opportunity, strengthen economic mobility and improve long-term outcomes for our communities.</p>
  <h3 style="margin-top:2rem">Vision</h3>
  <p class="lede">A Twin Cities where every child has a clear path from early learning to a career, and every family can build lasting economic security.</p>
  """ + note("the mission is taken from your brief. The vision is a draft for board approval.") + """
  <h3 style="margin-top:2rem">How we work</h3>
  <p>Our approach combines direct community engagement, strategic partnerships, research and systems-level change. <a href="approach.html">Read about our approach</a>.</p></div>
</section>

<section class="section split" id="leadership">
  <div><h2>Our leadership</h2></div>
  <div class="cols">
    <div>""" + photo("Portrait of Ekram Elmoge.", "photo-light") + """<h3 style="margin-top:1rem">Ekram Elmoge</h3><p class="small">Founder and Executive Director</p>""" + note("add a short biography approved by the Executive Director.") + """</div>
    <div><h3>Staff</h3><p>Staff profiles will be added here as they are approved for publication.</p>""" + note("supply names, titles, photographs and short biographies.") + """</div>
  </div>
</section>

<section class="section split" id="board">
  <div><h2>Board of directors</h2></div>
  <div><p>SAP is governed by a volunteer board of directors responsible for the organization's mission, finances and accountability to the community.</p>
  <p class="empty">The board listing will be published here.</p>""" + note("supply board members' names, offices held and affiliations.") + """</div>
</section>

<section class="section" id="values">
  <div class="head"><h2>Organizational values</h2>""" + note("these five values are drafted from the positioning in your brief. The existing site's values page could not be read. Replace with the adopted values if they differ.") + """</div>
  <div class="cols cols-3">
    <div><h3>Community leadership</h3><p>The people most affected by a problem understand it best. Community members shape our priorities and lead our work.</p></div>
    <div><h3>Equity</h3><p>Opportunity should not depend on a family's income, language or immigration history. We focus effort where barriers are highest.</p></div>
    <div><h3>Collaboration</h3><p>Lasting change is shared work. We build partnerships across sectors and share credit for results.</p></div>
    <div><h3>Evidence</h3><p>We collect data, listen to families and adjust course. We report what we find, including what did not work.</p></div>
    <div><h3>Generational commitment</h3><p>We measure success over years and across generations, from a child's first classroom to the household that child will one day lead.</p></div>
  </div>
</section>
</div>
"""


def approach():
    return page_head("Our approach", "We serve families directly and we work to change the systems that hold them back. Each makes the other possible.", "Our approach") + subnav("approach") + """
<section class="band band-stone" id="framework"><div class="wrap">
  <div class="head"><h2>Cradle-to-career framework</h2>
  <p>The framework describes eight stages from early childhood to economic mobility. It gives families, staff and partners a common map: where a young person is now, what comes next, and who is responsible for the handoff.</p></div>
  """ + pathway() + """
</div></section>
<div class="wrap">
<section class="section split" id="systems-change">
  <div><h2>Systems change</h2></div>
  <div><p class="lede">A program can help the families who walk through its door. Changing how an institution works helps every family that institution touches.</p>
  <p>When the same barrier appears again and again, such as an enrollment process no one explains or a form available in one language, the barrier is in the system, not the family. We document these patterns and bring them to the schools, agencies and employers able to fix them.</p>
  <ul class="checks"><li>Identify barriers that recur across many families</li><li>Document them with data and community testimony</li><li>Work with institutions on changes to policy and practice</li><li>Follow up to see whether the change reached families</li></ul></div>
</section>
<section class="section split" id="community-engagement">
  <div><h2>Community engagement</h2></div>
  <div><p class="lede">Our work begins with listening, in Somali and in English, in the places where families already gather.</p>
  <p>Families are partners in setting priorities, not recipients of decisions made elsewhere. Parents and caregivers are involved at every stage of the pathway, and young people have a voice in the programs built for them.</p></div>
</section>
<section class="section split" id="partnerships">
  <div><h2>Collaborative partnerships</h2></div>
  <div><p class="lede">Each stage of the pathway belongs to a different institution. Partnerships are how the stages connect.</p>
  <p>We work with educational institutions, employers, community organizations, government agencies and philanthropic partners. A good partnership has a shared goal, a clear division of work and an agreed way to measure progress. <a href="partners.html">See how we work with each kind of partner</a>.</p></div>
</section>
<section class="section split" id="equity">
  <div><h2>Equity and economic mobility</h2></div>
  <div><p class="lede">Education is the surest route to economic mobility, and mobility is the test of whether the route is open.</p>
  <p>We hold ourselves to outcomes that matter over a lifetime: a credential earned, a stable job, a business started, a home secured. We pay attention to who is reaching those outcomes and who is not, and we use that information to direct our effort.</p>
  <p><a class="more" href="research.html">See our research and impact</a></p></div>
</section>
</div>
"""


def work():
    secs = ""
    for i, (a, t, d, items, cap) in enumerate(WORK):
        secs += ('<section class="section split" id="%s"><div><h2>%s</h2>%s</div><div><p class="lede">%s</p>'
                 '<h3 style="margin-top:1.75rem">What this includes</h3><ul class="checks">%s</ul>'
                 '<p style="margin-top:1.5rem"><a class="more" href="contact.html#programs">Ask about this work</a></p></div></section>'
                 % (a, t, photo(cap, "photo-light wide"), d, "".join("<li>%s</li>" % x for x in items)))
    return page_head("Our work", "Six connected areas of work, covering every stage from early childhood to economic mobility.", "Our work") + subnav("work") + '<div class="wrap">' + note("program descriptions are written from the core areas in your brief. Add program names, schedules, eligibility and locations as each is confirmed.") + secs + "</div>"


def research():
    return page_head("Research and impact", "Community knowledge, published. Research, data and reporting on education, workforce and economic mobility in Minnesota's Somali American community.", "Research & impact") + subnav("research") + """
<div class="wrap">
<section class="section" id="publications">
  <div class="head"><h2>Research and publications</h2>
  <p>The library holds SAP's research reports, policy briefs, community needs assessments and annual impact reports. Search by title or filter by type and topic.</p></div>
  <div>
    <div class="filters" role="search" aria-label="Filter publications">
      <div><label for="pub-q">Search publications</label><input type="search" id="pub-q" data-pub-q></div>
      <div><label for="pub-type">Type</label><select id="pub-type" data-pub-type><option value="">All types</option></select></div>
      <div><label for="pub-topic">Topic</label><select id="pub-topic" data-pub-topic><option value="">All topics</option></select></div>
    </div>
    <div data-pubs data-empty="The first publications are in preparation. They will be listed here on release."></div>
  </div>
  <h3 style="margin-top:3rem;margin-bottom:1.25rem">What the library will hold</h3>
  <div class="cols cols-3">
    <div><h4>Education research</h4><p>Somali American educational research, K–12 student achievement reports, and postsecondary access and completion data.</p></div>
    <div><h4>Workforce and mobility</h4><p>Workforce development research and economic mobility studies.</p></div>
    <div><h4>Community and policy</h4><p>Community needs assessments, policy briefs and annual impact reports.</p></div>
  </div>
</section>

<section class="section split" id="community-data">
  <div><h2>Community data</h2>
  <p>Interactive charts on education, employment and economic conditions, each with its source and date so that others can check and reuse the figures.</p></div>
  <div data-datasets></div>
</section>

<section class="section split" id="impact-reports">
  <div><h2>Impact reports</h2>
  <p>Each year SAP will report who we served, what changed and what we learned. Figures are published once verified, with the reporting period and a definition of what was counted.</p></div>
  <div><dl class="ledger" data-impact></dl>
  <h3 style="margin-top:2.5rem;margin-bottom:1rem">Annual reports</h3>
  <div data-pubs data-only="Impact report" data-empty="The first annual impact report will be published here."></div></div>
</section>

<section class="section split" id="stories">
  <div><h2>Community stories</h2></div>
  <div><p class="lede">Stories of students, families and community members, told in their own words.</p>
  <p>Every story is published with the written consent of the people in it. For anyone under 18, a parent or guardian also consents. People can ask us to change or remove their story at any time.</p>
  <p class="empty">The first community stories are being gathered and will appear here.</p></div>
</section>

<section class="section split" id="resources">
  <div><h2>Resources and insights</h2></div>
  <div><p>Practical guides for families and short commentary for practitioners and policymakers will be published here.</p>
  <p>To be told when new research is released, subscribe to the newsletter at the foot of this page. Researchers and journalists can <a href="contact.html#general">contact us</a> about data requests and collaboration.</p></div>
</section>
</div>
"""


def partners():
    secs = "".join('<section class="section split" id="%s"><div><h2>%s</h2></div><div><p class="lede">%s</p><p class="empty">Confirmed partners in this group will be listed here.</p></div></section>' % (a, t, d) for a, t, d in PARTNER_SECTORS)
    return page_head("Our partners", "The pathway from cradle to career crosses many institutions. We work with each of them.", "Our partners") + subnav("partners") + '<div class="wrap">' + note("the current site names the City of Minneapolis, Hennepin County, the Minnesota Department of Health and Twin Cities schools. List a partner here only after that partner has confirmed in writing.") + secs + """
<section class="section"><h2>Become a partner</h2><p>If your institution shares these goals, we would like to hear from you.</p><p><a class="btn btn-navy" href="get-involved.html#become-a-partner">Start a partnership conversation</a></p></section></div>
"""


def involved():
    return page_head("Get involved", "Partner with us, give, or volunteer your time. Each makes the work possible.", "Get involved") + subnav("get-involved") + """
<div class="wrap">
<section class="section split" id="become-a-partner">
  <div><h2>Become a partner</h2>
  <p>Schools, colleges, employers, agencies, community organizations and funders work with SAP in different ways. Tell us about your organization and what you have in mind, and the right person will reply.</p></div>
  <form data-form="partnership" data-subject="Partnership inquiry">
    <div class="two">""" + field("partner", "name", "Your name", auto="name") + field("partner", "organization", "Organization", auto="organization") + """</div>
    <div class="two">""" + field("partner", "email", "Email address", "email", hint="your email address", auto="email") + field("partner", "sector", "Type of organization", "select", options=["Educational institution", "Employer", "Community organization", "Government agency", "Philanthropic partner", "Other"]) + """</div>
    """ + field("partner", "message", "What would you like to work on together?", "textarea", hint="a short description of the partnership you have in mind") + """
    <div><button class="btn btn-navy" type="submit">Send partnership inquiry</button></div><p class="form-status" role="status" aria-live="polite"></p>
  </form>
</section>

<section class="section split" id="donate">
  <div><h2>Donate</h2></div>
  <div><p class="lede">Gifts fund direct work with families and the research and coordination behind it.</p>
  <p>Somali American Partnership is a 501(c)(3) nonprofit organization. Contributions are tax-deductible to the extent allowed by law.</p>
  <p>Secure online giving is being set up. Until it is available, please contact us to make a gift and we will send a receipt for your records.</p>
  <p><a class="btn btn-gold" href="mailto:""" + EMAIL + """?subject=Making%20a%20gift">Email us about giving</a></p>
  """ + note("connect a donation processor (for example GiveMN, Givebutter or Stripe) and replace this button with the live giving link. Add the EIN.") + """</div>
</section>

<section class="section split" id="volunteer">
  <div><h2>Volunteer</h2>
  <p>Volunteers mentor students, help at community events and share professional skills. Tell us what you would like to do and when you are available.</p></div>
  <form data-form="volunteer" data-subject="Volunteer application">
    <div class="two">""" + field("vol", "name", "Your name", auto="name") + field("vol", "email", "Email address", "email", hint="your email address", auto="email") + """</div>
    <div class="two">""" + field("vol", "phone", "Phone number", "tel", required=False, auto="tel") + field("vol", "interest", "Area of interest", "select", options=["Mentoring students", "College and career support", "Community events", "Professional skills", "Not sure yet"]) + """</div>
    """ + field("vol", "message", "Availability and anything else we should know", "textarea", required=False) + """
    <div><button class="btn btn-navy" type="submit">Send volunteer application</button></div><p class="form-status" role="status" aria-live="polite"></p>
  </form>
</section>

<section class="section split" id="support">
  <div><h2>Support our work</h2></div>
  <div><p>There are other ways to help.</p>
  <ul class="checks"><li>Employers: talk to us about hiring, internships and workplace visits</li><li>Institutions: share data or collaborate on research</li><li>Everyone: subscribe to the newsletter and share our publications</li></ul>
  <p style="margin-top:1.5rem"><a class="more" href="contact.html">Contact us</a></p></div>
</section>
</div>
"""


def contact():
    return page_head("Contact us", "Questions about our programs, our research or working together are all welcome.", "Contact") + subnav("contact") + """
<div class="wrap">
<section class="section split" id="general">
  <div><h2>General inquiries</h2>
  <ul class="contact-list">
    <li><b>Office</b><address>2833 13th Ave S, Suite 225<br>Minneapolis, MN 55407</address></li>
    <li><b>Phone</b><a href="tel:+16122233343">""" + PHONE + """</a></li>
    <li><b>Email</b><a href="mailto:""" + EMAIL + '">' + EMAIL + """</a></li>
  </ul>""" + note("contact details are copied from the current site. Add office hours and confirm a general inbox (for example info@) so inquiries do not depend on one person.") + """</div>
  <form data-form="contact" data-subject="Website inquiry">
    <div class="two">""" + field("contact", "name", "Your name", auto="name") + field("contact", "email", "Email address", "email", hint="your email address", auto="email") + """</div>
    <div class="two">""" + field("contact", "phone", "Phone number", "tel", required=False, auto="tel") + field("contact", "topic", "What is this about?", "select", options=["General inquiry", "Program or service inquiry", "Referral", "Partnership opportunity", "Research or data request", "Media"]) + """</div>
    """ + field("contact", "message", "Your message", "textarea", hint="your message") + """
    <div><button class="btn btn-navy" type="submit">Send message</button></div><p class="form-status" role="status" aria-live="polite"></p>
  </form>
</section>
<section class="section split" id="programs">
  <div><h2>Program inquiries</h2></div>
  <div><p>Families, students and referring organizations can ask about any area of our work. Use the form above and choose "Program or service inquiry" or "Referral", or call the office. Staff can speak with you in Somali or English.</p>
  <p><a class="more" href="work.html">See our work</a></p></div>
</section>
<section class="section split" id="partnership-opportunities">
  <div><h2>Partnership opportunities</h2></div>
  <div><p>Schools, employers, agencies, community organizations and funders can start a conversation through the partnership inquiry form.</p>
  <p><a class="btn btn-navy" href="get-involved.html#become-a-partner">Send a partnership inquiry</a></p></div>
</section>
</div>
"""


# ---------------------------------------------------------------- one page per navigation item

LEDES = {
    ("about", "who-we-are"): "A community-based nonprofit rooted in the Somali American community of Minneapolis and Saint Paul.",
    ("about", "mission"): "What we are here to do, and the Twin Cities we are working toward.",
    ("about", "leadership"): "The people responsible for SAP's direction and daily work.",
    ("about", "board"): "The volunteer board that governs SAP and answers to the community.",
    ("about", "values"): "The commitments that guide how we work with families and partners.",
    ("approach", "framework"): "The stages from early childhood to economic mobility, and the three foundations beneath them.",
    ("approach", "systems-change"): "Changing how institutions work, so that every family they serve benefits.",
    ("approach", "community-engagement"): "Families set priorities with us. Our work begins with listening.",
    ("approach", "partnerships"): "Each stage of the pathway belongs to a different institution. Partnerships connect them.",
    ("approach", "equity"): "Opportunity should not depend on income, language or immigration history.",
    ("research", "publications"): "Reports, briefs and assessments, searchable and free to download.",
    ("research", "community-data"): "Charts on education, employment and economic conditions, each with its source.",
    ("research", "impact-reports"): "Who we served, what changed and what we learned, verified before it is published.",
    ("research", "stories"): "Students, families and community members, in their own words and with their consent.",
    ("research", "resources"): "Practical guides for families, and commentary for practitioners and policymakers.",
    ("get-involved", "become-a-partner"): "Tell us about your organization and what you have in mind.",
    ("get-involved", "donate"): "Gifts fund direct work with families and the research behind it.",
    ("get-involved", "volunteer"): "Mentor a student, help at an event or share a professional skill.",
    ("get-involved", "support"): "Other ways to strengthen this work.",
    ("contact", "general"): "Office address, phone, email and a message form.",
    ("contact", "programs"): "For families, students and organizations making a referral.",
    ("contact", "partnership-opportunities"): "For schools, employers, agencies, community organizations and funders.",
}
for _a, _t, _d, _i, _c in WORK:
    LEDES[("work", _a)] = _d
for _a, _t, _d in PARTNER_SECTORS:
    LEDES[("partners", _a)] = _d.split(". ")[0] + "."

HUBS = {
    "about": ("About Somali American Partnership", "A community-based organization working for educational equity and economic mobility across the Twin Cities.", about),
    "approach": ("Our approach", "We serve families directly and we work to change the systems that hold them back. Each makes the other possible.", approach),
    "work": ("Our work", "Connected areas of work, covering every stage from early childhood to economic mobility.", work),
    "research": ("Research and impact", "Community knowledge, published. Research, data and reporting on education, workforce and economic mobility in Minnesota's Somali American community.", research),
    "partners": ("Our partners", "The pathway from cradle to career crosses many institutions. We work with each of them.", partners),
    "get-involved": ("Get involved", "Partner with us, give, or volunteer your time. Each makes the work possible.", involved),
    "contact": ("Contact us", "Questions about our programs, our research or working together are all welcome.", contact),
}

WORK_FOR = {
    "education": ("Children and young people from early childhood through twelfth grade, and their parents and caregivers.", [0, 1, 2, 3]),
    "college-career": ("High school students, recent graduates, adult learners and their families.", [3, 4, 5]),
    "workforce": ("Job seekers, working adults looking for better employment, and employers who want to hire from our community.", [6]),
    "entrepreneurship": ("People planning a business and owners of existing small businesses.", [7]),
    "wellbeing": ("Young people and their parents and caregivers.", [0, 1, 2, 3]),
    "public-health": ("Families and individuals who need help finding health care, understanding their options or staying well.", None),
    "community-development": ("Renters, prospective homeowners and households working toward financial stability.", [7]),
}
PARTNER_WAYS = {
    "education-partners": ["Family engagement in schools, in Somali and English", "Dual enrollment and college access support", "Shared information on student progress, within privacy rules"],
    "employers": ["Hiring pathways and job referrals", "Internships, job shadowing and workplace visits", "Advice on recruiting and retaining employees from our community"],
    "community-organizations": ["Referrals in both directions", "Shared events and outreach", "Joint projects and funding proposals"],
    "government": ["Community outreach for public programs", "Feedback from families on how services work in practice", "Joint work on policy and practice"],
    "philanthropy": ["Program and operating support", "Funding for research and evaluation", "Introductions to other partners and funders"],
}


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
        '<p><a class="btn btn-navy" href="contact.html#programs">Request a session or ask a question</a></p></div>'
    ) % (GOOD_SAM, MDH_OVERDOSE, NALOXONE)


def extra(slug, anchor):
    if slug == "work":
        who, stages = WORK_FOR[anchor]
        if stages is None:
            return ('<div><h2>Who this is for</h2><p>%s</p></div><div><h2>Where this sits on the pathway</h2>'
                    '<p>Health supports every stage of the pathway. A child who is well can learn, and an adult who is well can work. '
                    'Staff in this area work alongside our education and workforce teams, so a family that comes to us for one kind of help can find the others.</p>'
                    '<p><a class="more" href="approach.html#framework">See the whole pathway</a></p></div>'
                    '<div><h2>How to take part</h2><p>Families can contact us directly. Clinics, schools and other organizations can make a referral. Staff can speak with you in Somali or English.</p>'
                    '<p><a class="btn btn-navy" href="contact.html#programs">Send a program inquiry</a></p></div>') % who
        return ('<div><h2>Who this is for</h2><p>%s</p></div><div><h2>Where this sits on the pathway</h2><ul class="checks">%s</ul>'
                '<p style="margin-top:1.25rem"><a class="more" href="approach.html#framework">See the whole pathway</a></p></div>'
                '<div><h2>How to take part</h2><p>Families and students can contact us directly. Schools and organizations can make a referral. Staff can speak with you in Somali or English.</p>'
                '<p><a class="btn btn-navy" href="contact.html#programs">Send a program inquiry</a></p></div>') % (who, "".join("<li>%s</li>" % STAGES[i][0] for i in stages))
    if slug == "partners":
        return ('<div><h2>What working together can include</h2><ul class="checks">%s</ul></div>'
                '<div><h2>Start a conversation</h2><p>Tell us about your organization and what you have in mind, and the right person will reply.</p>'
                '<p><a class="btn btn-navy" href="get-involved.html#become-a-partner">Send a partnership inquiry</a></p></div>') % "".join("<li>%s</li>" % w for w in PARTNER_WAYS[anchor])
    if (slug, anchor) == ("approach", "framework"):
        return '<div><h2>The stages in full</h2><ul class="rows">%s</ul></div><div><p><a class="btn btn-navy" href="work.html">See the work at each stage</a></p></div>' % "".join("<li><h3>%s</h3><p>%s</p></li>" % st for st in STAGES)
    if (slug, anchor) == ("contact", "programs"):
        return ('<form data-form="program" data-subject="Program inquiry"><div class="two">' + field("prog", "name", "Your name", auto="name") + field("prog", "email", "Email address", "email", hint="your email address", auto="email")
                + '</div><div class="two">' + field("prog", "phone", "Phone number", "tel", required=False, auto="tel")
                + field("prog", "role", "I am a", "select", options=["Parent or caregiver", "Student", "Community member", "Referring organization"]) + "</div>"
                + field("prog", "area", "Area of work", "select", options=[w[1] for w in WORK] + ["Not sure"])
                + field("prog", "message", "How can we help?", "textarea", hint="a short description of what you need")
                + '<div><button class="btn btn-navy" type="submit">Send program inquiry</button></div><p class="form-status" role="status" aria-live="polite"></p></form>')
    return ""


def section_of(source, anchor):
    m = re.search(r'<section class="[^"]*" id="%s">(.*?)</section>' % anchor, source, re.S)
    inner = re.sub(r"<h2>.*?</h2>", "", m.group(1), count=1, flags=re.S)
    return inner.replace("<div></div>", "")


def sibling_nav(slug, current):
    subs = [n for n in NAV if n[0] == slug][0][2]
    return ('<nav class="subnav" aria-label="In this section"><div class="wrap"><ul>%s</ul></div></nav>'
            % "".join('<li><a href="%s-%s.html"%s>%s</a></li>' % (slug, a, ' aria-current="page"' if a == current else "", t) for t, a in subs))


def hub(slug, label, subs):
    title, lede, fn = HUBS[slug]
    rows = "".join('<li><h3><a href="%s-%s.html">%s</a></h3><p>%s</p></li>' % (slug, a, t, LEDES[(slug, a)]) for t, a in subs)
    top = ""
    if slug == "approach":
        top = '<section class="band band-stone"><div class="wrap"><div class="head"><h2>The cradle-to-career pathway</h2></div>' + pathway() + "</div></section>"
    side = {"research": '<h3 style="margin-top:2.5rem;margin-bottom:1rem">Latest publications</h3><div data-pubs data-limit="3" data-empty="The first publications are in preparation. They will be listed here on release."></div>',
            "work": note("program descriptions are written from the core areas in your brief. Add program names, schedules, eligibility and locations as each is confirmed."),
            "partners": note("the current site names the City of Minneapolis, Hennepin County, the Minnesota Department of Health and Twin Cities schools. List a partner only after that partner has confirmed in writing."),
            "contact": '<ul class="contact-list" style="margin-top:1.5rem"><li><b>Phone</b><a href="tel:+16122233343">%s</a></li><li><b>Email</b><a href="mailto:%s">%s</a></li></ul>' % (PHONE, EMAIL, EMAIL)}.get(slug, "")
    return (page_head(title, lede, label) + top + '<section class="band"><div class="wrap split"><div><h2>In this section</h2>%s</div><ul class="rows">%s</ul></div></section>' % (side, rows))


def subpage(slug, label, t, anchor, source):
    if (slug, anchor) == ("work", "public-health"):
        crumb = '<a href="%s.html">%s</a> / %s' % (slug, label, t)
        return (page_head(t, LEDES[(slug, anchor)], crumb) + sibling_nav(slug, anchor)
                + '<div class="wrap"><div class="sub sub-wide">' + public_health() + "</div></div>")
    if (slug, anchor) == ("approach", "framework"):
        inner = '<div><p class="lede">The framework gives families, staff and partners a common map: where a young person is now, what comes next, and who is responsible for the handoff.</p></div><div>' + pathway() + "</div>"
    else:
        inner = section_of(source, anchor)
    if (slug, anchor) == ("contact", "programs"):
        inner = inner.replace('Use the form above and choose "Program or service inquiry" or "Referral", or call the office.', "Use the form on this page, or call the office.")
    if (slug, anchor) == ("research", "resources"):
        inner = inner.replace("at the foot of this page", "at the foot of any page")
    if slug == "work":
        inner = re.sub(r'<p class="lede">.*?</p>', "", inner, count=1, flags=re.S)
    crumb = '<a href="%s.html">%s</a> / %s' % (slug, label, t)
    return (page_head(t, LEDES[(slug, anchor)], crumb) + sibling_nav(slug, anchor)
            + '<div class="wrap"><div class="sub">' + inner + extra(slug, anchor) + "</div></div>")


def all_pages():
    pages = [("index", "index", "Somali American Partnership | Cradle-to-career pathways in the Twin Cities",
              "Somali American Partnership works with families, schools, employers and public systems to build equitable pathways from cradle to career across Minneapolis and Saint Paul.", home())]
    for slug, label, subs in NAV:
        title, lede, fn = HUBS[slug]
        source = fn()
        pages.append((slug, slug, "%s | %s" % (label, ORG), lede, hub(slug, label, subs)))
        for t, a in subs:
            pages.append(("%s-%s" % (slug, a), slug, "%s | %s" % (t, ORG), LEDES[(slug, a)], subpage(slug, label, t, a, source)))
    known = set((s_, a_) for s_, _, subs in NAV for _, a_ in subs)
    fix = lambda h: re.sub(r'href="([a-z-]+)\.html#([\w-]+)"', lambda m: 'href="%s-%s.html"' % m.groups() if m.groups() in known else m.group(0), h)
    return [(f_, top, t_, d_, fix(b_)) for f_, top, t_, d_, b_ in pages], fix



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
    items = ""
    for slug, label, subs in NAV:
        cur = " is-current" if slug == current else ""
        links = "".join('<li><a href="%s.html#%s">%s</a></li>' % (slug, a, t) for t, a in subs)
        items += ('<li><button type="button" class="nav-btn%s" data-page="%s" aria-expanded="false" aria-controls="panel-%s">%s</button>'
                  '<div class="nav-panel" id="panel-%s" hidden><ul><li class="overview"><a href="%s.html"%s>%s overview</a></li>%s</ul></div></li>'
                  % (cur, slug, slug, label, slug, slug, ' aria-current="page"' if cur else "", label, links))
    return ('<a class="skip" href="#main">Skip to main content</a>'
            '<div class="topline"><div class="wrap"><span>Serving Minneapolis, Saint Paul and the Twin Cities metro</span><span><a href="tel:+16122233343">%s</a></span></div></div>'
            '<header class="site-header"><div class="wrap">%s'
            '<button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav">Menu</button>'
            '<nav class="nav" id="site-nav" aria-label="Main"><ul>%s<li><a class="btn btn-gold" href="get-involved.html#donate">Donate</a></li></ul></nav>'
            '</div></header>') % (PHONE, brand("h"), items)


def footer():
    cols = "".join('<div><h2><a href="%s.html">%s</a></h2><ul>%s</ul></div>' % (s, l, "".join('<li><a href="%s.html#%s">%s</a></li>' % (s, a, t) for t, a in subs)) for s, l, subs in NAV)
    return ('<footer class="site-footer"><div class="wrap"><div class="foot-top"><div>%s'
            '<address>2833 13th Ave S, Suite 225<br>Minneapolis, MN 55407<br><a href="tel:+16122233343">%s</a><br><a href="mailto:%s">%s</a></address>%s</div>'
            '<div><h2>Newsletter</h2><p style="margin-bottom:1rem">Research releases, program news and events, sent by email.</p>'
            '<form data-form="newsletter" data-subject="Newsletter subscription"><div><label for="news-email">Email address</label>'
            '<input type="email" id="news-email" name="email" data-label="Please subscribe this address" data-name="your email address" required aria-required="true" autocomplete="email"></div>'
            '<button class="btn btn-gold" type="submit">Subscribe</button><p class="form-status" role="status" aria-live="polite"></p></form>%s</div></div>'
            '<nav class="foot-nav" aria-label="Footer">%s</nav>'
            '<div class="legal"><span>&copy; 2026 Somali American Partnership. A 501(c)(3) nonprofit organization. Contributions are tax-deductible to the extent allowed by law.</span>%s</div>'
            '</div></footer>') % (brand("f"), PHONE, EMAIL, EMAIL, note("add social media links."), note("connect a newsletter service (Mailchimp, Constant Contact or similar)."), cols, note("add EIN and a privacy policy link."))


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
    "community-data.js": "/* Community data charts. Every dataset needs a source.\n   Example: { title: \"...\", summary: \"...\", unit: \"%\", source: \"Minnesota Department of Education, 2025\",\n              rows: [ { label: \"Group A\", value: 62 }, { label: \"Group B\", value: 71 } ] } */\nwindow.SAP_DATASETS = [];\n",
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
    (OUT / "assets/site.css").write_text(FONT_CSS % ("archivo.woff2", "literata.woff2") + css)
    css_inline = FONT_CSS % tuple(b64) + css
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
        (OUT / (slug + ".html")).write_text(document(title, desc, body, slug, '<link rel="preload" href="assets/archivo.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="assets/site.css">', scripts, JSONLD if slug == "index" else ""))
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
