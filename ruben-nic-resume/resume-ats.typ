#set document(title: "Ruben Nic - Resume", author: "Ruben Nic")
#set page(paper: "us-letter", margin: (x: 70pt, y: 56pt))
#set text(font: "Palatino", size: 11.5pt, fill: rgb("#171717"), lang: "en")
#set par(leading: 0.7em)
#set list(indent: 11pt, body-indent: 5pt, spacing: 7pt)
#show heading.where(level: 1): set text(size: 25pt, weight: "regular")
#show heading.where(level: 1): set block(above: 0pt, below: 5pt)
#show heading.where(level: 2): set text(size: 14pt, style: "italic", weight: "regular")
#show heading.where(level: 2): set block(above: 25pt, below: 7pt)
#show link: underline
#let metadata(body) = text(size: 10.8pt, fill: rgb("#444444"), body)

= Ruben Nic
#text(size: 12pt, style: "italic")[Senior Software Engineer | Technical Lead] \
#link("mailto:ruben.niculcea@gmail.com")[#text("ruben.niculcea@gmail.com")] | #link("https://rubennic.com")[rubennic.com]

== Technical Skills
*Platforms:* Content management systems (CMS), APIs, extract, transform, and load (ETL) \
*Design systems:* Reusable web elements, backward-compatible changes, accessibility \
*Accessibility:* Web accessibility, keyboard navigation, screen readers, accessibility auditing \
*Engineering:* Technical leadership, unit testing, CI/CD, iOS and Android app testing

== Experience
*Senior Engineer I, Team Lead* \
#metadata[HashiCorp, an IBM company | Pittsburgh, PA | Nov 2023 - Present]

- Lead development of a documentation CMS, API, and ETL platform used across HashiCorp products, serving millions of monthly page views.
- Lead technical discovery, planning, and delivery for a team of five engineers.

*Senior Software Engineer* \
#metadata[Shopify | Pittsburgh, PA | Sep 2022 - May 2023]

- Worked across the Essentials, Wallets, Production Support, and Design System teams to deliver Shopify’s one-page checkout on time.
- Prioritized and fixed accessibility issues across Shopify’s design system and one-page checkout.

*Senior Software Engineer, Team Lead* \
#metadata[Webflow | Pittsburgh, PA | Nov 2019 - Aug 2022]

- Led development of an in-product accessibility #link("https://university.webflow.com/lesson/audit-panel")[Audit Panel] for Webflow Designer and CMS, helping users identify accessibility issues.
- Shipped #link("https://webflow.com/updates/most-commonly-used-elements-now-keyboard-and-screen-reader-accessible")[backward-compatible accessibility fixes] to Webflow’s design system, used on 250,000+ websites. The release improved keyboard and screen-reader access to elements including tabs, dropdowns, and navigation.

*Software Engineer* \
#metadata[ShowClix | Pittsburgh, PA | Oct 2017 - Nov 2019]

- Built access-control software for New York Comic Con 2018, handling 700,000+ requests per day.
- Introduced unit testing and CI/CD for ShowClix’s iOS and Android apps.

== Education
*B.S. in Computer Science* \
#metadata[Portland State University | Portland, OR | Sep 2012 - Aug 2015]
