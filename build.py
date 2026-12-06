from datetime import datetime, timezone
from pathlib import Path
from html import escape
import json

dist = Path('dist')
services = [
 ('digital-marketing','Digital Marketing','Turn Attention Into Action.','Reach people who are already looking, build demand among those who aren’t, and measure what they do next.',[
 ('meta-ads','Meta Ads','Build demand with creative made for the feed.','Plan campaigns around audience intent, test a focused set of creative angles and improve the next round using lead quality and conversion data.'),
 ('google-ads','Google Ads','Show up when the search starts.','Map campaign structure to real search intent, match ads to relevant landing pages and track conversions that matter to the business.'),
 ('seo','SEO','Earn visibility that compounds.','Prioritize technical health, search intent and useful content, then map changes to qualified visits and meaningful actions.'),
 ('social-media-marketing','Social Media Marketing','Give people a reason to come back.','Define editorial pillars, build platform-native formats and create a publishing rhythm the brand can sustain.'),
 ('lead-generation','Lead Generation','Make the next step easy.','Connect the campaign, offer and inquiry flow, then use follow-up feedback to identify sources of qualified demand.')]),
 ('website-development','Website Development','Designed to Impress. Built to Perform.','Create a website that communicates quickly, feels effortless to use and supports your next stage of growth.',[
 ('business-websites','Business Websites','Make every visit count.','Structure pages around the questions customers ask and give them a clear route from discovery to inquiry.'),
 ('e-commerce-development','E-commerce Development','Make it easier to buy.','Design product discovery, collection pages and purchase flows around the information shoppers need at each step.'),
 ('saas-development','SaaS Development','Turn complex workflows into clear products.','Define the smallest valuable release, prototype critical journeys and build around maintainable product architecture.'),
 ('ui-ux-design','UI/UX Design','Make the right action feel obvious.','Research the user journey, prototype key tasks and turn the findings into a consistent, accessible design system.')]),
 ('video-editing','Video Editing','Make Every Frame Count.','Turn raw footage into YouTube videos, polished Reels and Shorts, and campaign edits ready for delivery.',[
 ('long-form-editing','Long-Form Video Editing','Shape the cut around the story.','Edit YouTube videos, reels and commercial footage with clear pacing, sound, captions and delivery formats.'),
 ('short-form-editing','Short-Form Video Editing','Win the first few seconds.','Edit Instagram Reels, YouTube Shorts and vertical ads with tight pacing, readable captions, sound design and channel-ready exports.'),
 ('motion-graphics','Motion Graphics','Give the message movement.','Use motion to explain features, reveal brand elements or carry a campaign idea across formats.'),
 ('colour-grading','Colour Grading','Give every shot a consistent look.','Balance exposure and colour across the edit, then apply a look that supports the mood and delivery channel.')]),
 ('influencer-marketing','Influencer Marketing','Find the right voices for your brand.','Plan creator campaigns around audience fit, clear briefs, agreed content rights and measurable goals.',[
 ('creator-strategy','Creator Strategy','Choose creators with audience fit.','Assess content quality, audience alignment, engagement, brand safety and campaign fit before approving a shortlist.'),
 ('campaign-management','Creator Campaign Management','Keep every collaboration moving.','Coordinate outreach, creator briefs, approvals, sponsored disclosures, publication schedules and campaign reporting.')]),
 ('branding-and-design','Branding and Graphic Design','More Than a Logo. A Lasting Impression.','Translate your positioning into a visual and verbal identity that can carry across every customer touchpoint.',[
 ('brand-identity','Brand Identity','Build recognition with consistency.','Define a visual system for typography, colour, logo use and composition with practical templates for recurring work.')]),
 ('ai-and-automation','AI and Automation','Intelligence Meets Ambition.','Reduce repetitive work through workflows that are designed around human review, reliable data and measurable outcomes.',[
 ('ai-agents','AI Agents and Chatbots','Build around the tasks people actually repeat.','Scope a constrained workflow, connect approved knowledge and define where the system hands off to a person.'),
 ('workflow-automation','Business Workflow Automation','Keep routine work moving.','Map CRM, email or WhatsApp handoffs, document exceptions and make sure every automation has an owner.')]),
]
projects = [
 ('signal-house','Signal House','Branding','Hospitality','SIGNAL<br>HOUSE','lightposter','Make a boutique stay recognizable across its booking site, signage and guest materials.','Build the identity around a strong typographic mark, a limited colour palette and photography with a consistent point of view.'),
 ('form-and-field','Form & Field','Web','E-commerce','FORM<br>& FIELD','','Help shoppers compare furniture pieces and decide whether they fit their space.','Let scale and material information sit next to expressive imagery. Organize the collection around room and product type.'),
 ('afterimage','Afterimage','Motion','Video editing','AFTER<br>IMAGE','blue','Create a recognisable short-form launch film that reads clearly with the sound off.','Use high-contrast opening frames, a three-part edit and modular end cards for horizontal and vertical cuts.')
]
insights = [
 ('qualified-leads','Digital Marketing','What makes a lead worth measuring?','Separate form fills from meaningful opportunities by agreeing on three criteria with sales: fit, intent and whether a follow-up actually took place.','Track the first interaction and the point where sales qualifies a lead. Review examples together before changing campaign spend.'),
 ('conversion-pages','Website Design','What a landing page should answer first','Start with who the offer is for, what problem it solves and what happens after clicking. Show this in the opening section.','Use a specific promise and one clear next step. Keep supporting details close to the action they explain.'),
 ('automation-handoffs','Artificial Intelligence','Where automation should hand off to a person','Start by identifying decisions that require judgment or customer consent. Make those decisions explicit in a workflow map.','Keep a visible record of what the automation did, and give the reviewer enough context to continue without restarting the task.'),
]
brochure_service = 'Agency Brochure'
call_service = 'Discovery Call'
paths = []
copyright_year = datetime.now(timezone.utc).year
email = 'nexoraai.org@gmail.com'
phone = '+919112635335'
phone_display = '+91 91126 35335'

def direct_contact():
 return f'<a href="mailto:{email}">{email}</a><a href="tel:{phone}">{phone_display}</a>'

def footer_group(title, entries):
 links = ''.join(f'<a href="{url}">{name}</a>' for url,name in entries)
 return f'<nav class="footgroup" aria-label="{title}"><h2>{title}</h2>{links}</nav>'

base = 'https://nextlook-agency.paperybun64.chatgpt.site'

def wordmark():
 return '<a class="logo" href="/" aria-label="Nextlook home">next<em>look.</em></a>'

def btn(label, url, variant=''):
 return f'<a class="button {variant}" href="{url}">{label}</a>'

def art():
 return '<img class="chrome" src="/chrome.webp" width="900" height="900" alt="" loading="lazy" decoding="async">'

def html(path, title, desc, content, index=True):
 url = base + path
 crawl_metadata = f'<link rel="canonical" href="{url}">' if index else '<meta name="robots" content="noindex, follow">'
 nav_services = ''.join(f'<a href="/services/{slug}/">{name}</a>' for slug,name,*_ in services)
 nav_services = nav_services.replace('<a href="/services/video-editing/">Video Editing</a>', '<a href="/services/video-editing/">Video Editing</a><a class="subservice" href="/services/video-editing/short-form-editing/">Short-Form Editing</a>')
 footer = footer_group('Explore',[('/about/','About'),('/work/','Portfolio'),('/case-studies/','Case Studies'),('/insights/','Insights'),('/pricing/','Pricing')])
 footer += footer_group('Services',[(f'/services/{slug}/',name) for slug,name,*_ in services])
 footer += f'<div class="footgroup"><h2>Get in touch</h2>{direct_contact()}<a href="/contact/">Contact</a><a href="/brochure/">Request a brochure</a><a href="/book/">Discovery call</a></div>'
 metadata = json.dumps({'@context':'https://schema.org','@type':'Organization','name':'Nextlook','url':base,'description':'Independent digital growth, creative and technology agency.'})
 page_title = 'Nextlook — The Next Look of Digital' if path=='/' else f'{title} | Nextlook'
 source = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(page_title)}</title><meta name="description" content="{escape(desc)}">{crawl_metadata}<meta property="og:title" content="{escape(page_title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{base}/studio.webp"><meta property="og:type" content="website"><meta name="theme-color" content="#211043"><link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="stylesheet" href="/style.css"><script type="application/ld+json">{metadata}</script><script src="/site.js" defer></script></head>
 <body id="top"><a href="#main-content" class="skip-link">Skip to content</a><header class="header"><nav class="wrap nav" aria-label="Main navigation">{wordmark()}<button type="button" class="button menu" aria-controls="navigation" aria-expanded="false">Menu</button><div class="links" id="navigation"><a href="/about/">About</a><details><summary>Services</summary><div class="mega"><a href="/services/">All services</a>{nav_services}</div></details><a href="/work/">Work</a><a href="/insights/">Insights</a><a href="/pricing/">Pricing</a>{btn("Let’s Talk","/contact/","solid nav-cta")}</div></nav></header><main id="main-content" tabindex="-1">{content}</main>
 <footer class="footer"><div class="wrap"><div class="footer-grid"><div class="footer-lead"><p>Have a project in mind?</p>{btn("Start a Project","/contact/","light")}</div>{footer}</div><div class="footer-logo" aria-hidden="true">NEXTLOOK.</div><div class="footnote"><span>© <time class="copyright-year" datetime="{copyright_year}">{copyright_year}</time> Nextlook</span><div class="footer-legal"><a href="/privacy/">Privacy Policy</a><a href="/terms/">Terms and Conditions</a><a href="#top">Back to top</a></div></div></div></footer></body></html>"""
 target = dist / ('404.html' if path=='/404.html' else path.strip('/') + '/index.html' if path!='/' else 'index.html')
 target.parent.mkdir(parents=True,exist_ok=True)
 target.write_text(source)
 if index: paths.append(url)

def sub(label,title,description):
 return f'<section class="subhero"><div class="wrap"><div class="kicker">{label}</div><h1>{title}</h1><p>{description}</p></div></section>'

def section(body, theme=''):
 return f'<section class="section {theme}"><div class="wrap">{body}</div></section>'

def cta():
 return f'<section class="section dark cta"><div class="wrap">{art()}<div class="hero-copy"><h2>Ready for<br>Your Next Look?</h2><p>Let’s build something that gets noticed, makes an impact and moves your business forward.</p><div class="buttons">{btn("Start a Project","/contact/","light")}{btn("Request a Discovery Call","/book/")}</div></div></div></section>'

def row(number,title,copy,url):
 return f'<a class="row" href="{url}"><small>{number:02}</small><b>{title}</b><span>{copy}</span><span>Details</span></a>'

service_rows = '<div class="rows">' + ''.join(row(i,name,tag,'/services/'+slug+'/') for i,(slug,name,tag,*_) in enumerate(services,1)) + '</div>'
steps_data = [('Discover','Understand the business, audience and opportunity.'),('Strategize','Agree on priorities, scope and measures of success.'),('Create','Design and build the campaigns, assets or product.'),('Launch','Deliver the approved work and verify the release.'),('Evolve','Review performance and refine the next iteration.')]
steps = '<div class="steps">' + ''.join(f'<article><div class="kicker">{i:02}</div><h3>{name}</h3><p>{desc}</p></article>' for i,(name,desc) in enumerate(steps_data,1)) + '</div>'

def work(items):
 return '<div class="grid">' + ''.join(f'<a class="project" data-category="{category}" href="/work/{slug}/"><div class="poster {tone}">{art()}<span>{display}</span></div><h3>{escape(name)}</h3><p class="muted">Concept project · {industry} · {category}</p></a>' for slug,name,category,industry,display,tone,*_ in items) + '</div>'

def articles():
 return '<div class="rows">' + ''.join(row(i,title,category,f'/insights/{slug}/') for i,(slug,category,title,*_) in enumerate(insights,1)) + '</div>'

offers = [('Project-Based','A defined project with agreed deliverables, milestones and handover.'),('Monthly Growth','An ongoing partnership for campaign management, creative testing and performance reviews.'),('Custom Enterprise','A scoped engagement for multi-team websites, product work or integrated automation.')]
tiers = '<div class="tiers">' + ''.join(f'<article><h3>{name}</h3><p>{desc}</p>{btn("Request a Quote","/contact/")}</article>' for name,desc in offers) + '</div>'
hero = f"""<section class="hero"><div class="wrap composition"><figure class="hero-photo"><img src="/studio.webp" srcset="/studio-720.webp 720w, /studio.webp 1500w" sizes="(max-width: 680px) 90vw, (max-width: 1466px) 44vw, 640px" width="1500" height="844" alt="Design workspace with monitors and a camera" fetchpriority="high"><figcaption><a href="https://unsplash.com/photos/a-desk-with-two-monitors-and-a-camera-ryskX2eCKHc">Photo by Jaime Creixems</a></figcaption></figure><div class="hero-copy"><div class="kicker">Independent digital creative agency</div><h1>The Next Look<br>of <span class="metal">Digital.</span></h1><strong>We Don’t Follow Trends.<br>We Create What’s Next.</strong><p>Nextlook combines marketing, design and technology to build brands that stand out and businesses that move forward.</p><div class="buttons">{btn('Let’s Build What’s Next','/contact/','solid')}{btn('Explore Our Work','/work/')}</div></div><a class="scroll" href="#expertise">Explore Nextlook</a></div></section>"""
manifesto = section('<div class="split"><h2>Different by Design.<br>Driven by Results.</h2><p>We build brands with purpose, experiences with personality and strategies that can be measured.</p></div><div class="band">Strategy · Creativity · Technology · Growth</div>','dark')
expertise = section('<div id="expertise" class="kicker">Our expertise</div><h2>Everything You Need.<br>Nothing Ordinary.</h2><p class="intro">From the first impression to the final conversion, build a digital experience around your business goals.</p>'+service_rows)
portfolio = section('<div class="kicker">Selected work</div><h2>Work That Speaks.<br>Impact That Lasts.</h2>'+work(projects[:2])+'<div class="buttons">'+btn('Discover Our Work','/work/')+'</div>','lavender')
performance = section('<div class="split"><h2>Less Noise.<br>More Impact.</h2><div><p>Connect with the right audience and measure how campaigns contribute to your business. We map the path from attention to action, then test what improves it.</p><div class="buttons">'+btn('Let’s Talk Growth','/contact/','light')+'</div></div></div>','dark')
about = section('<div class="split"><h2>Built for Brands<br>That Think Bigger.</h2><div><p>Nextlook is an independent digital creative agency built around one belief: the best results happen when strategy, creativity and technology work together.</p><div class="buttons">'+btn('About Nextlook','/about/')+'</div></div></div>')
process = section('<div class="kicker">How we work</div><h2>From Vision<br>to What’s Next.</h2>'+steps,'lavender')
html('/','Nextlook','Independent digital growth, creative and technology agency.',hero+manifesto+expertise+portfolio+performance+about+process+section('<h2>Big Ideas.<br>Flexible Partnerships.</h2>'+tiers)+section('<div class="kicker">Nextlook Insights</div><h2>What’s Next<br>in Digital?</h2>'+articles(),'lavender')+cta())
html('/services/','Services','Explore marketing, websites, video editing, branding and automation.',sub('Our expertise','Everything You Need.<br>Nothing Ordinary.','Five disciplines working together, from the first impression to the final conversion.')+section(service_rows)+cta())
for slug,name,tag,description,children in services:
 child_rows = '<div class="rows">' + ''.join(row(i,n,t,f'/services/{slug}/{child}/') for i,(child,n,t,d) in enumerate(children,1)) + '</div>'
 html(f'/services/{slug}/',name,description,sub(name,tag,description)+section('<h2>Explore the services.</h2>'+child_rows)+cta())
 for child,n,t,d in children:
  html(f'/services/{slug}/{child}/',n,d,sub(n,t,d)+section('<h2>How We Work.</h2>'+steps+f'<div class="buttons">{btn("Explore "+name,f"/services/{slug}/")}</div>')+cta())

filters = '<div class="filters" aria-label="Filter projects">' + ''.join(f'<button class="button" data-filter="{c}" aria-pressed="{str(i==0).lower()}">{c}</button>' for i,c in enumerate(['All','Branding','Web','Motion'])) + '</div>'
html('/work/','Portfolio','Explore Nextlook’s branding, web and motion concepts.',sub('Selected work','Work That Speaks.<br>Impact That Lasts.','Explore concept projects across brand identity, digital design and motion.')+section(filters+work(projects))+cta())
html('/case-studies/','Case Studies','Explore the thinking behind Nextlook’s concept projects.',sub('Case studies','Creativity Gets Attention.<br>Results Earn Trust.','Read the objectives and creative decisions behind these illustrative projects.')+section(work(projects))+cta())
for slug,name,category,industry,display,tone,objective,approach in projects:
 html(f'/work/{slug}/',escape(name),objective,sub(f'Concept project · {industry} · {category}',escape(name),objective)+section(f'<div class="poster {tone}">{art()}<span>{display}</span></div><div class="article"><h3>Business objective</h3><p>{objective}</p><h3>Creative approach</h3><p>{approach}</p><h3>How we’d evaluate it</h3><p>Review the prototype with the intended audience, observe how they respond to the core experience and revise before launch.</p></div>')+cta())

intake = """<div class="article"><h3>What we need to get started</h3><ul class="list"><li><strong>Business and goals.</strong> Tell us what you sell, who you serve, where you operate, and what success looks like.</li><li><strong>Brand and audience.</strong> Share brand guidelines, your website and social links, customer segments, competitors and examples you like.</li><li><strong>Project scope.</strong> Share priorities, desired deliverables, budget range, target launch date and who can approve the work.</li><li><strong>Service-specific inputs.</strong> For ads, share an overview of channels and past performance. For editing, list footage, target lengths and formats. For creator campaigns, include audience, locations, creator preferences and content usage needs.</li><li><strong>After kickoff.</strong> We agree on reporting, permissions and asset handover. Invite us using the platform’s access controls and share sensitive information through an agreed secure channel.</li></ul></div>"""
html('/about/','About Nextlook','Meet the independent digital creative agency built for ambitious brands.',sub('About Nextlook','Built for Brands<br>That Think Bigger.','Nextlook brings strategy, creativity and technology together to build distinctive brands and digital experiences.')+section('<div class="article"><h3>Our focus</h3><p>We help ambitious businesses reach the right audience, improve their digital experience and build workflows that support their next stage of growth.</p></div><h2 class="about-services">What we do.</h2>'+service_rows)+section(intake,'lavender')+process+cta())
html('/team/','Our Team','Explore the disciplines behind Nextlook’s project teams.',sub('Our team','The disciplines behind the work.','Nextlook’s projects bring together strategy, design, development and video editing.')+section('<div class="rows">'+''.join(row(i,n,t,'/services/'+slug+'/') for i,(slug,n,t,*_) in enumerate(services,1))+'</div>')+cta())
html('/pricing/','Pricing','Explore three ways to work with Nextlook.',sub('Engagement','Big Ideas.<br>Flexible Partnerships.','Choose an engagement based on the scope and cadence your team needs.')+section(tiers)+cta())
html('/insights/','Insights','Read Nextlook’s notes on marketing, websites and AI.',sub('Nextlook Insights','What’s Next<br>in Digital?','Practical perspectives on advertising, web design and automation.')+section(articles())+cta())
for slug,category,title,*paragraphs in insights:
 html(f'/insights/{slug}/',title,paragraphs[0],sub(category,escape(title),paragraphs[0])+section('<article class="article"><h3>Put it into practice</h3><p>'+paragraphs[1]+'</p><p><a href="/insights/">All insights</a></p></article>')+cta())

from_fields = ''.join(f'<label>{label}<input name="{label}" type="{kind}" autocomplete="{autocomplete}" maxlength="150" required></label>' for label,kind,autocomplete in [('Name','text','name'),('Business name','text','organization'),('Email','email','email'),('Phone','tel','tel')])
options = ''.join(f'<option>{name}</option>' for _,name,*_ in services)
def inquiry_form(project_fields, submit_label, kind='project'):
 return f'''<form class="form" id="project-brief" data-kind="{kind}" action="/api/project-brief" method="post">{from_fields}{project_fields}<div class="form-trap" aria-hidden="true"><label>Leave blank<input name="website_check" tabindex="-1" autocomplete="off"></label></div><div class="full"><label class="consent"><input type="checkbox" name="consent" value="yes" required><span>I agree that Nextlook may store my details and contact me about this inquiry. Read the <a class="text-link" href="/privacy/">Privacy Policy</a>.</span></label><button class="button solid" type="submit">{submit_label}</button><p class="form-status" role="status" aria-live="polite" aria-atomic="true"></p></div></form>'''

project_fields = f'''<label>Required service<select name="Required service" required><option value="">Select a service</option>{options}<option>Multiple services</option></select></label><label>Estimated budget<input name="Estimated budget" aria-describedby="budget-hint" maxlength="100" required><span class="field-hint" id="budget-hint">Include the amount and currency.</span></label><label>Timeline<input name="Timeline" maxlength="100" required></label><label class="full">Project requirements<textarea name="Project requirements" maxlength="4000" required></textarea></label>'''
form = inquiry_form(project_fields, 'Submit Project Brief')
brochure_fields = f'''<input type="hidden" name="Required service" value="{brochure_service}"><input type="hidden" name="Estimated budget" value="Not requested"><input type="hidden" name="Timeline" value="Not requested"><label class="full">What would you like to learn about?<textarea name="Project requirements" maxlength="4000">Please send me the Nextlook agency brochure.</textarea></label>'''

html('/contact/','Contact','Send Nextlook your project brief for marketing, web development, design, video editing, or automation. You can also reach us by phone or email.',sub('Contact','Ready for<br>Your Next Look?','Tell us what you’re building and we’ll use your brief to discuss scope and next steps.')+section(f'<div class="contact-layout">{form}<aside class="contact-direct"><h2>Talk to Nextlook.</h2>{direct_contact()}</aside></div>'))
html('/brochure/','Request an Agency Brochure','Request a Nextlook agency brochure to learn about our services and engagement options.',sub('Agency brochure','Get the Nextlook brochure.','Leave your contact details and we’ll follow up with the brochure.')+section(inquiry_form(brochure_fields,'Request Brochure','brochure')))
call_fields = f'''<input type="hidden" name="Required service" value="{call_service}"><input type="hidden" name="Estimated budget" value="Not requested"><label>Preferred date<input name="preferred_date" type="date" required></label><label>Preferred time and time zone<input name="preferred_time" maxlength="80" required></label><label class="full">What would you like to discuss?<textarea name="Project requirements" maxlength="4000" required></textarea></label>'''
html('/book/','Discovery Call','Request a discovery call with Nextlook.',sub('Discovery call','Make time for what’s next.','Share when you’re available and what you’d like to discuss. We’ll contact you to confirm a time.')+section(inquiry_form(call_fields, 'Request a Discovery Call', 'call')))

for slug,title,description in [
 ('privacy','Privacy Policy','How Nextlook handles agency inquiries and personal information.'),
 ('terms','Terms and Conditions','Website terms and the topics covered in a written Nextlook engagement.')]:
 policy = Path(f'content/{slug}.html').read_text()
 html(f'/{slug}/',title,description,sub('Nextlook',title,description)+section(f'<div class="article policy"><p>Updated 6 December 2026</p>{policy}</div>'))
html('/404.html','Page Not Found','Return to the Nextlook homepage.',sub('Error 404','Page not found.','The address may be incomplete or the page may have moved.')+section('<div class="buttons recovery-links">'+btn('Back to Home','/','solid')+btn('Explore Services','/services/')+'</div>'),False)
(dist/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n')
(dist/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{url}</loc></url>' for url in paths)+'</urlset>')
