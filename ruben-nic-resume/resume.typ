#set page(
  paper: "us-letter",
  margin: (top: 76pt, bottom: 72pt, left: 72pt, right: 72pt),
)
#set text(font: "Helvetica Neue", size: 11pt, fill: rgb("#000000"), lang: "en")

#let blue = rgb("#000099")
#let bold(body) = text(weight: "bold", body)
#let italic-bold(body) = text(weight: "bold", style: "italic", body)
#let link-text(url, body) = link(url, underline(text(fill: blue, body)))
#let contact-text(body) = text(font: "Helvetica Neue", size: 11pt, body)
#let contact-link(url, body) = link(url, underline(text(font: "Helvetica Neue", size: 11pt, fill: blue, body)))
#let contact-gap = 5pt

#let section-gap = 20pt
#let role-company-gap = 8pt
#let company-bullets-gap = 12pt
#let bullet-gap = 13pt
#let job-gap = 20pt

#let experience(
  role,
  date,
  company,
  location,
  bullets,
  before: 0pt,
) = table(
  columns: (1fr,),
  inset: 0pt,
  column-gutter: 0pt,
  row-gutter: 0pt,
  stroke: none,

  [#v(before)],
  table.cell(inset: (bottom: role-company-gap))[
    #table(
      columns: (auto, 1fr),
      inset: 0pt,
      column-gutter: 0pt,
      row-gutter: 0pt,
      stroke: none,
      [#role],
      table.cell(align: top + right)[#date],
    )
  ],
  table.cell(inset: (bottom: company-bullets-gap))[
    #table(
      columns: (190pt, 221.5pt),
      inset: 0pt,
      column-gutter: 0pt,
      row-gutter: 0pt,
      stroke: none,
      [#company],
      table.cell(align: right)[#location],
    )
  ],
  table(
    columns: (148.8pt, 262.7pt),
    inset: 0pt,
    column-gutter: 0pt,
    row-gutter: 0pt,
    stroke: none,
    [Highlights],
    bullets,
  ),
  [#v(job-gap)],
)

#table(
  columns: (468pt,),
  inset: 0pt,
  column-gutter: 0pt,
  row-gutter: 0pt,
  stroke: none,

  table.cell(inset: (bottom: 23.2pt))[
    #table(
      columns: (1fr,),
      align: right,
      inset: 0pt,
      column-gutter: 0pt,
      row-gutter: 0pt,
      stroke: none,

      table.cell(inset: (bottom: 4pt))[#text(size: 14pt, weight: "bold")[Ruben Nic]],
      table(
        columns: (1fr,),
        align: right,
        inset: 0pt,
        column-gutter: 0pt,
        row-gutter: contact-gap,
        stroke: none,
        [#contact-text("ruben.niculcea@gmail.com")],
        [#contact-link("http://rubennic.com")[rubennic.com]],
      ),
    )
  ],

  table(
    columns: (54.5pt, 413.5pt),
    inset: 0pt,
    column-gutter: 0pt,
    row-gutter: 0pt,
    stroke: none,

    [#bold[Experience]],
    experience(
      [#bold[Senior Engineer I, Team Lead]],
      [Nov 2023 - Present],
      [#italic-bold[HashiCorp, an IBM company]],
      [Remote],
      table(
        columns: (9pt, 1fr),
        inset: 0pt,
        column-gutter: 0pt,
        row-gutter: bullet-gap,
        stroke: none,
        [•],
        [Lead development of a documentation CMS, API, and ETL platform used across HashiCorp products, serving millions of monthly page views.],
        [•],
        [Lead technical discovery, planning, and delivery for a five-engineer team.],
      ),
      before: section-gap,
    ),

    [],
    experience(
      [#bold[Senior Software Engineer]],
      [Sep 2022 - May 2023 (#link-text("https://news.shopify.com/important-team-and-business-changes")[laid off])],
      [#italic-bold[Shopify]],
      [Remote],
      table(
        columns: (9pt, 1fr),
        inset: 0pt,
        column-gutter: 0pt,
        row-gutter: bullet-gap,
        stroke: none,
        [•],
        [Worked across four teams (Essentials, Wallets, Production Support, and Design System) to deliver Shopify’s one-page checkout on time and with high quality.],
        [•],
        [Prioritized and fixed accessibility issues in Shopify’s one-page checkout and design system.],
      ),
    ),

    [],
    experience(
      [#bold[Senior Software Engineer, Team Lead]],
      [Nov 2019 - Aug 2022],
      [#italic-bold[Webflow]],
      [Remote],
      table(
        columns: (9pt, 1fr),
        inset: 0pt,
        column-gutter: 0pt,
        row-gutter: bullet-gap,
        stroke: none,
        [•],
        [Led development of an in-product accessibility #link-text("https://university.webflow.com/lesson/audit-panel")[Audit Panel] for Webflow Designer and CMS.],
        [•],
        [Shipped #link-text("https://webflow.com/updates/most-commonly-used-elements-now-keyboard-and-screen-reader-accessible")[backward-compatible accessibility fixes] to the Webflow Design System, used on 250,000+ websites.],
      ),
    ),

    [],
    experience(
      [#bold[Software Engineer]],
      [Oct 2017 - Nov 2019],
      [#italic-bold[ShowClix]],
      [Pittsburgh, PA],
      table(
        columns: (9pt, 1fr),
        inset: 0pt,
        column-gutter: 0pt,
        row-gutter: bullet-gap,
        stroke: none,
        [•],
        [Built New York Comic Con 2018 access-control software handling 700,000+ requests per day.],
        [•],
        [Introduced unit testing and CI/CD for ShowClix’s iOS and Android apps.],
      ),
    ),

    [#bold[Education]],
    table(
      columns: (148.8pt, 262.7pt),
      inset: 0pt,
      column-gutter: 0pt,
      row-gutter: 0pt,
      stroke: none,
      [#v(section-gap)],
      [],
      table.cell(inset: (bottom: role-company-gap))[#bold[B.S. in Computer Science]],
      table.cell(align: right, inset: (bottom: role-company-gap))[Sep 2012 - Aug 2015],
      [#text(style: "italic")[Portland State University]],
      table.cell(align: right)[Portland, OR],
    ),
  ),
)
