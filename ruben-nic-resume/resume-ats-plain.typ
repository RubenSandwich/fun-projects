#set page(paper: "us-letter", margin: (top: 76pt, bottom: 72pt, left: 72pt, right: 72pt))
#set text(font: "Palatino", size: 11pt, fill: rgb("#222222"), lang: "en")
#set par(spacing: 0pt)
#set list(indent: 15pt, body-indent: 4pt, spacing: 10pt)

#let blue = rgb("#31566D")
#let muted = rgb("#555555")
#let link-text(url, body) = link(url, underline(text(fill: blue, body)))
#let section-title(body) = text(font: "Helvetica Neue", size: 11pt, weight: "bold", body)
#let header-section-gap = 24pt
#let heading-gap = 10pt
#let section-gap = 28pt
#let role-company-gap = 8pt
#let company-bullets-gap = 12pt
#let job-gap = 36pt

#let job(role, dates, company, location, bullets) = [
  #text(size: 11.5pt, weight: "bold")[#role] #h(4pt) #text(size: 9.5pt, fill: muted)[| #dates] \
  #v(role-company-gap)
  #text(size: 10.5pt, weight: "bold", style: "italic")[#company] #h(4pt) #text(size: 10pt, fill: muted)[| #location] \
  #v(company-bullets-gap)
  #bullets
  #v(job-gap)
]

#align(left)[
  #text(size: 17pt, weight: "bold")[Ruben Nic] \
  #text(size: 10.5pt)[#text("ruben.niculcea@gmail.com")] #h(4pt) | #h(4pt) #link-text("http://rubennic.com")[rubennic.com]
]

#v(header-section-gap)
#section-title[Skills]
#v(heading-gap)
Design systems; accessibility; CMS; APIs; ETL; unit testing; CI/CD; iOS and Android.

#v(section-gap)
#section-title[Experience]
#v(heading-gap)

#job(
  [Senior Engineer I, Team Lead],
  [Nov 2023 - Present],
  [HashiCorp, an IBM company],
  [Pittsburgh, PA],
  [
    - Lead development of a documentation CMS, API, and ETL platform used across HashiCorp products, serving millions of monthly page views.
    - Lead technical discovery, planning, and delivery for a five-engineer team.
  ],
)

#job(
  [Senior Software Engineer],
  [Sep 2022 - May 2023 (#link-text("https://news.shopify.com/important-team-and-business-changes")[laid off])],
  [Shopify],
  [Pittsburgh, PA],
  [
    - Worked across four teams (Essentials, Wallets, Production Support, and Design System) to deliver Shopify’s one-page checkout on time and with high quality.
    - Prioritized and fixed accessibility issues in Shopify’s one-page checkout and design system.
  ],
)

#job(
  [Senior Software Engineer, Team Lead],
  [Nov 2019 - Aug 2022],
  [Webflow],
  [Pittsburgh, PA],
  [
    - Led development of an in-product accessibility #link-text("https://university.webflow.com/lesson/audit-panel")[Audit Panel] for Webflow Designer and CMS.
    - Shipped #link-text("https://webflow.com/updates/most-commonly-used-elements-now-keyboard-and-screen-reader-accessible")[backward-compatible accessibility fixes] to the Webflow Design System, used on 250,000+ websites.
  ],
)

#job(
  [Software Engineer],
  [Oct 2017 - Nov 2019],
  [ShowClix],
  [Pittsburgh, PA],
  [
    - Built New York Comic Con 2018 access-control software handling 700,000+ requests per day.
    - Introduced unit testing and CI/CD for ShowClix’s iOS and Android apps.
  ],
)

#section-title[Education]
#v(heading-gap)
#text(weight: "bold")[B.S. in Computer Science] #h(4pt) #text(size: 9.5pt, fill: muted)[| Sep 2012 - Aug 2015] \
Portland State University #h(4pt) #text(size: 10pt, fill: muted)[| Portland, OR]
