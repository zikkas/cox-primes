// =============================================================================
//  Landscape Two-Column Lecture & Seminar Notes Template for Typst
//  ---------------------------------------------------------------------------
//  Combines the modular structure, chapter-bound numbering, and review/index
//  tooling of `template.typ` with the landscape two-column layout and bright
//  OKLCH color system of `THR`.
//
//  Designed for research groups writing compact, collaborative lecture notes:
//
//      chapter / topic  >  lecture (or talk) banner  >  section  >  subsection
// =============================================================================

// -----------------------------------------------------------------------------
// 1. Document metadata and runtime options
// -----------------------------------------------------------------------------

#let course-meta = state("course-meta", (
  course: [],
  subtitle: none,
  lecturers: (),
  author: none,
  term: none,
  institution: none,
  department: none,
  date: none,
  description: none,
  lecture-label: "Lecture",
))

// A speaker/lecturer is either plain content (a name) or a dictionary with
// `name` and an optional `affiliation`:
//
//   lecturers: (
//     [A. Researcher],
//     (name: [B. Collaborator], affiliation: [Number Theory Group]),
//   )
#let _lecturer-name(lecturer) = {
  if type(lecturer) == dictionary {
    lecturer.at("name", default: [])
  } else {
    lecturer
  }
}

#let _lecturer-affiliation(lecturer) = {
  if type(lecturer) == dictionary {
    lecturer.at("affiliation", default: none)
  } else {
    none
  }
}

// Normalise `lecturer`, `lecturers`, `speaker`, and `speakers` into one array.
#let _lecturer-list(lecturer: none, lecturers: none, speaker: none, speakers: none) = {
  let raw = if speakers != none {
    speakers
  } else if lecturers != none {
    lecturers
  } else if speaker != none {
    speaker
  } else {
    lecturer
  }

  if raw == none {
    ()
  } else if type(raw) == array {
    raw
  } else {
    (raw,)
  }
}

// Resolve a 1-based index into the configured speaker/lecturer list, or pass
// direct content through unchanged.
#let _resolve-lecturer(value) = {
  if value == none { return none }
  if type(value) == int {
    let lecturers = course-meta.get().lecturers
    if value >= 1 and value <= lecturers.len() {
      _lecturer-name(lecturers.at(value - 1))
    } else {
      [Speaker #value]
    }
  } else {
    _lecturer-name(value)
  }
}

#let _config = state("lecture-notes-config", (
  show-solutions: true,
  show-review: true,
  draft: true,
))

// -----------------------------------------------------------------------------
// 2. Bright OKLCH Color System (from THR)
// -----------------------------------------------------------------------------

#let balanced-color(hue, chroma, brightness) = color.oklch(
  brightness,
  chroma,
  hue * 20deg,
  100%,
)

// Produces a bright, harmonious trio for each box category:
//   - `fill`:   soft, luminous tint (96% lightness, 10% chroma)
//   - `border`: vivid, saturated accent stripe (70% lightness, 40% chroma)
//   - `title`:  crisp, readable header text (55% lightness, 40% chroma)
#let indexed-colors(hue) = (
  fill: balanced-color(hue, 10%, 96%),
  border: balanced-color(hue, 40%, 70%),
  title: balanced-color(hue, 40%, 55%),
)

// Hue indices matching THR's bright palette across all mathematical blocks
#let _thm-hues = (
  "Theorem": 4,       // bright warm gold / amber
  "Definition": 7,    // bright emerald green
  "Lemma": 9,         // bright cyan / teal
  "Proposition": 16,  // bright magenta / rose-violet
  "Corollary": 0,     // bright coral / rose-red
  "Claim": 16,        // bright magenta
  "Question": 16,     // bright magenta
  "Conjecture": 3,    // bright marigold / orange
  "Axiom": 5,         // bright chartreuse-gold
  "Fact": 8,          // bright jade / seafoam
  "Observation": 14,  // bright violet
  "Notation": 12,     // bright sky / cobalt blue
  "Remark": 9,        // bright cyan / teal
  "Note": 9,          // bright cyan / teal
  "Example": 10.5,    // bright cerulean / azure
  "Exercise": 13,     // bright indigo / periwinkle
  "Problem": 13,      // bright indigo / periwinkle
  "Algorithm": 11,    // bright electric blue
  "Warning": 1,       // bright red-orange
)

#let _thm-palette(category) = {
  let hue = _thm-hues.at(category, default: 12)
  indexed-colors(hue)
}

#let _accent = balanced-color(12.5, 42%, 56%)
#let _accent-border = balanced-color(12.5, 40%, 70%)
#let _accent-fill = balanced-color(12.5, 10%, 96%)

#let _review-tags = ("TODO", "FIXME", "CHECK", "REVIEW", "ASK", "IDEA", "DRAFT")

#let _review-hues = (
  "TODO": 3.5,    // bright amber
  "FIXME": 1.0,   // bright coral-red
  "CHECK": 12.5,  // bright sky blue
  "REVIEW": 14.5, // bright violet
  "ASK": 9.0,     // bright teal
  "IDEA": 7.0,    // bright emerald
  "DRAFT": 11.0,  // bright slate-cyan
)

#let _review-palette(tag) = {
  let hue = _review-hues.at(tag, default: 11.0)
  indexed-colors(hue)
}

#let _status-hues = (
  "draft": 11.0,
  "review": 14.5,
  "revised": 9.0,
  "done": 7.0,
)

#let _status-palette(status) = {
  let hue = _status-hues.at(lower(status), default: 11.0)
  indexed-colors(hue)
}

// -----------------------------------------------------------------------------
// 3. Chapter-bound numbering
// -----------------------------------------------------------------------------

#let _chapter-base = 10000

#let _chaptered-numbering(n) = {
  let ch = calc.floor(n / _chapter-base)
  let item = calc.rem(n, _chapter-base)
  numbering("1.1", ch, item)
}

#let _reset-chapter-counters(ch) = {
  counter(figure.where(kind: "thm")).update(ch * _chapter-base)
  counter(figure.where(kind: "figure")).update(ch * _chapter-base)
  counter(figure.where(kind: "table")).update(ch * _chapter-base)
  counter(math.equation).update(ch * _chapter-base)
}

// -----------------------------------------------------------------------------
// 4. Main document function (Landscape + Two Columns)
// -----------------------------------------------------------------------------

#let lecture-notes(
  course: [],
  subtitle: none,
  lecturer: none,
  lecturers: none,
  speaker: none,
  speakers: none,
  author: none,
  term: none,
  institution: none,
  group: none,
  department: none,
  date: none,
  description: none,
  lecture-label: "Lecture",
  cols: 2,
  column-gutter: 1.4em,
  font-size: 10pt,
  pdf-title: none,
  pdf-author: none,
  pdf-keywords: none,
  show-solutions: true,
  show-review: true,
  draft: true,
  doc,
) = {
  let resolved-institution = if group != none { group } else { institution }

  course-meta.update((
    course: course,
    subtitle: subtitle,
    lecturers: _lecturer-list(
      lecturer: lecturer,
      lecturers: lecturers,
      speaker: speaker,
      speakers: speakers,
    ),
    author: author,
    term: term,
    institution: resolved-institution,
    department: department,
    date: date,
    description: description,
    lecture-label: lecture-label,
  ))

  _config.update((
    show-solutions: show-solutions,
    show-review: show-review,
    draft: draft,
  ))

  set document(
    title: pdf-title,
    author: if pdf-author == none { () } else { pdf-author },
    keywords: if pdf-keywords == none { () } else { pdf-keywords },
  )

  set page(
    paper: "a4",
    flipped: true,
    columns: cols,
    margin: (x: 1.45cm, top: 1.45cm, bottom: 1.55cm),
    numbering: "1 / 1",
    number-align: right,
  )

  set columns(gutter: column-gutter)

  set text(
    font: "New Computer Modern",
    size: font-size,
    lang: "en",
  )

  set par(
    justify: true,
    leading: 0.62em,
    spacing: 0.95em,
    first-line-indent: (amount: 1.2em, all: false),
  )

  set heading(numbering: "1.1")
  set footnote(numbering: "1")
  set table(stroke: 0.4pt + luma(170))

  // THR-inspired warm cream code blocks with bright coral left stripe
  set raw(block: true)
  show raw.where(block: true): set block(
    fill: rgb("#fdf6e3"),
    stroke: (left: 2.5pt + rgb("#f1706f")),
    radius: 2pt,
    inset: (left: 7pt, right: 6pt, top: 5pt, bottom: 5pt),
    width: 100%,
  )

  // Chapter-bound equations, figures, and tables
  set math.equation(
    numbering: n => "(" + _chaptered-numbering(n) + ")",
    supplement: none,
  )
  set figure(
    kind: "figure",
    supplement: [Figure],
    numbering: n => _chaptered-numbering(n),
  )

  show link: set text(fill: _accent)

  // -- Chapter / Topic headings ----------------------------------------------
  show heading.where(level: 1): it => {
    pagebreak(weak: true)
    context _reset-chapter-counters(counter(heading).get().first())

    if it.numbering == none {
      block(
        above: 0em,
        below: 0.9em,
        [
          #text(size: 1.45em, weight: "bold", it.body)
          #v(-0.4em)
          #line(length: 100%, stroke: 1.2pt + _accent-border)
        ],
      )
    } else {
      block(
        above: 0em,
        below: 1.1em,
        [
          #text(
            size: 0.8em,
            weight: "bold",
            fill: _accent,
            smallcaps[Chapter #context counter(heading).display("1")],
          )
          #linebreak()
          #text(size: 1.55em, weight: "bold", it.body)
          #v(-0.35em)
          #line(length: 100%, stroke: 1.2pt + _accent-border)
        ],
      )
    }
  }

  // -- Section and subsection headings ---------------------------------------
  show heading.where(level: 2): it => block(
    above: 1.15em,
    below: 0.5em,
    sticky: true,
    if it.numbering == none {
      text(size: 1.15em, weight: "bold", it.body)
    } else {
      text(
        size: 1.15em,
        weight: "bold",
        [
          #text(fill: _accent)[#context counter(heading).display()]
          #h(0.35em)
          #it.body
        ],
      )
    },
  )

  show heading.where(level: 3): it => block(
    above: 0.95em,
    below: 0.4em,
    sticky: true,
    if it.numbering == none {
      text(size: 1.02em, weight: "bold", style: "italic", it.body)
    } else {
      text(
        size: 1.02em,
        weight: "bold",
        style: "italic",
        [
          #text(fill: _accent)[#context counter(heading).display()]
          #h(0.35em)
          #it.body
        ],
      )
    },
  )

  // -- Figure and table captions ---------------------------------------------
  show figure.caption: it => block(
    above: 0.4em,
    below: 0.2em,
    text(size: 0.88em, it),
  )

  doc
}

// Convenience alias for research-group seminar notes
#let seminar-notes = lecture-notes

// -----------------------------------------------------------------------------
// 5. Front matter, main matter, and back matter
// -----------------------------------------------------------------------------

#let frontmatter(body) = {
  set page(numbering: "i")
  counter(page).update(1)
  body
}

#let mainmatter(body) = {
  pagebreak(weak: true)
  set page(numbering: "1 / 1")
  counter(page).update(1)
  counter(heading).update(0)
  body
}

#let backmatter(body) = {
  pagebreak(weak: true)
  body
}

#let matter-section(title, body) = {
  colbreak(weak: true)
  heading(level: 1, numbering: none, outlined: true)[#title]
  body
}

// Helper to place a wide diagram, table, or banner across both columns
#let wide(body, position: top) = place(
  position,
  scope: "parent",
  float: true,
  body,
)

// -----------------------------------------------------------------------------
// 6. Two-Column Landscape Title Spread (THR-inspired)
// -----------------------------------------------------------------------------
//
// Left column: Seminar / group title, subtitle, speakers/lecturers, term/date,
// and a THR-style left-bordered overview box.
// Right column: Optional table of contents (`show-toc: true`) so the cover
// spread immediately doubles as a compact navigation dashboard.

#let titlepage(
  show-toc: true,
  toc-title: [Contents],
) = context {
  let m = course-meta.get()

  page(numbering: none)[
    // --- Left column: Title & Group Metadata ---
    #set par(justify: false)
    #v(0.3cm)

    #if m.institution != none [
      #text(
        size: 0.9em,
        weight: "bold",
        fill: _accent,
        smallcaps(m.institution),
      )
      #if m.department != none [
        #linebreak()
        #text(size: 0.85em, fill: luma(85), m.department)
      ]
      #v(0.5cm)
    ]

    #text(size: 2.35em, weight: "bold", m.course)
    #if m.subtitle != none [
      #v(0.35em)
      #text(size: 1.15em, style: "italic", fill: luma(60), m.subtitle)
    ]

    #v(0.6cm)
    #line(length: 45%, stroke: 1.5pt + _accent-border)
    #v(0.6cm)

    #if m.lecturers.len() == 1 {
      let lecturer = m.lecturers.at(0)
      text(size: 0.98em)[
        #text(weight: "bold")[Speaker:] #_lecturer-name(lecturer)
      ]
      if _lecturer-affiliation(lecturer) != none [
        #linebreak()
        #text(size: 0.85em, fill: luma(90), _lecturer-affiliation(lecturer))
      ]
      v(0.35em)
    } else if m.lecturers.len() > 1 [
      #text(size: 0.98em, weight: "bold")[Speakers & Contributors:]
      #v(0.25em)
      #for lecturer in m.lecturers [
        #block(inset: (y: 0.08em))[
          #text(size: 0.95em)[• #_lecturer-name(lecturer)]
          #if _lecturer-affiliation(lecturer) != none [
            #text(size: 0.84em, fill: luma(90))[ — #_lecturer-affiliation(lecturer)]
          ]
        ]
      ]
      #v(0.35em)
    ]

    #if m.author != none [
      #text(size: 0.98em)[#text(weight: "bold")[Notes compiled by:] #m.author]
      #v(0.25em)
    ]

    #if m.term != none or m.date != none [
      #text(size: 0.9em, fill: luma(80))[
        #if m.term != none [#m.term]
        #if m.term != none and m.date != none [ · ]
        #if m.date != none [#m.date]
      ]
    ]

    #v(1fr)

    #if m.description != none [
      #block(
        width: 100%,
        stroke: (left: 2.5pt + _accent-border),
        fill: _accent-fill,
        inset: (left: 9pt, right: 8pt, top: 7pt, bottom: 7pt),
        radius: 2pt,
        [
          #set par(justify: true, first-line-indent: 0em)
          #text(size: 0.9em, m.description)
        ],
      )
    ]

    // --- Right column: Contents ---
    #if show-toc [
      #colbreak(weak: true)
      #v(0.3cm)
      #block(
        width: 100%,
        stroke: (left: 2.5pt + _accent-border),
        inset: (left: 10pt, right: 4pt, top: 2pt, bottom: 4pt),
        [
          #set par(justify: false)
          #text(size: 1.45em, weight: "bold", toc-title)
          #v(0.35em)
          #set par(justify: true)
          #outline(title: none, indent: 1.1em)
        ],
      )
    ]
  ]
}

// -----------------------------------------------------------------------------
// 7. Theorem-like environments (THR bright OKLCH boxes)
// -----------------------------------------------------------------------------

#let thm-env(
  category,
  body,
  name: none,
  style: "italic",
  hue: auto,
) = {
  let pal = if hue == auto {
    _thm-palette(category)
  } else {
    indexed-colors(hue)
  }

  figure(
    kind: "thm",
    supplement: category,
    numbering: n => _chaptered-numbering(n),
    outlined: false,
    {
      metadata((
        kind: "thm-entry",
        category: category,
        name: name,
      ))

      block(
        width: 100%,
        breakable: true,
        above: 0.8em,
        below: 0.8em,
        stroke: (left: 2.5pt + pal.border),
        fill: pal.fill,
        inset: (left: 8pt, right: 6pt, top: 5pt, bottom: 5pt),
        radius: 1.5pt,
        [
          #set par(first-line-indent: 0em, justify: true)
          #set align(left)
          #text(
            weight: "bold",
            fill: pal.title,
          )[#category #context _chaptered-numbering(
              counter(figure.where(kind: "thm")).get().first(),
            )#if name != none [ (#name)]:]#h(
            0.4em,
          )#text(style: style, body)
        ],
      )
    },
  )
}

// -- Short names --------------------------------------------------------------

#let thm(body, name: none, style: "italic", hue: auto) = thm-env(
  "Theorem",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let lem(body, name: none, style: "italic", hue: auto) = thm-env(
  "Lemma",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let prop(body, name: none, style: "italic", hue: auto) = thm-env(
  "Proposition",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let cor(body, name: none, style: "italic", hue: auto) = thm-env(
  "Corollary",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let def(body, name: none, style: "normal", hue: auto) = thm-env(
  "Definition",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let exm(body, name: none, style: "normal", hue: auto) = thm-env(
  "Example",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let rem(body, name: none, style: "normal", hue: auto) = thm-env(
  "Remark",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let nte(body, name: none, style: "normal", hue: auto) = thm-env(
  "Note",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let nota(body, name: none, style: "normal", hue: auto) = thm-env(
  "Notation",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let obs(body, name: none, style: "normal", hue: auto) = thm-env(
  "Observation",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let conj(body, name: none, style: "italic", hue: auto) = thm-env(
  "Conjecture",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let axm(body, name: none, style: "normal", hue: auto) = thm-env(
  "Axiom",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let clm(body, name: none, style: "normal", hue: auto) = thm-env(
  "Claim",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let fact(body, name: none, style: "normal", hue: auto) = thm-env(
  "Fact",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let exr(body, name: none, style: "normal", hue: auto) = thm-env(
  "Exercise",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let prob(body, name: none, style: "normal", hue: auto) = thm-env(
  "Problem",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let qst(body, name: none, style: "normal", hue: auto) = thm-env(
  "Question",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let wrn(body, name: none, style: "normal", hue: auto) = thm-env(
  "Warning",
  body,
  name: name,
  style: style,
  hue: hue,
)

#let algo(body, name: none, style: "normal", hue: auto) = thm-env(
  "Algorithm",
  body,
  name: name,
  style: style,
  hue: hue,
)

// -- Long aliases (covering both `template.typ` and `THR`) --------------------

#let theorem = thm
#let lemma = lem
#let proposition = prop
#let pro = prop
#let corollary = cor
#let definition = def
#let example = exm
#let remark = rem
#let rmk = rem
#let note = nte
#let notation = nota
#let ntt = nota
#let observation = obs
#let conjecture = conj
#let axiom = axm
#let claim = clm
#let exercise = exr
#let problem = prob
#let question = qst
#let warning = wrn
#let algorithm = algo
#let alg = algo

// -----------------------------------------------------------------------------
// 8. Proofs, Outlines, and Asides
// -----------------------------------------------------------------------------

#let proof(body, qed: true) = block(
  width: 100%,
  breakable: true,
  above: 0.45em,
  below: 0.75em,
  {
    set par(first-line-indent: 0em)
    [
      #text(style: "italic", weight: "bold")[Proof.]
      #h(0.45em)
      #body
      #if qed [#h(1fr) $square$]
    ]
  },
)

#let prf = proof

// Out-of-context / tangent / proof-outline aside (from `template.typ` & `THR`)
#let ooc(body) = block(
  width: 100%,
  breakable: true,
  above: 0.5em,
  below: 0.75em,
  stroke: (left: 2pt + luma(140)),
  inset: (left: 8pt, y: 2pt),
  body,
)

#let prfout(body) = ooc[
  #text(weight: "bold", style: "normal")[Proof Outline:]
  #h(0.35em)
  #body
]

// Informal calculation / discussion scratchpad box (from `THR`)
#let scratchpad(title: [Scratch Pad], body) = {
  let pal = indexed-colors(11)
  block(
    width: 100%,
    breakable: true,
    above: 0.7em,
    below: 0.8em,
    stroke: 0.8pt + pal.border,
    radius: 2pt,
    [
      #block(
        width: 100%,
        fill: pal.border,
        inset: (x: 6pt, y: 3.5pt),
        align(center + horizon, text(fill: white, weight: "bold", size: 0.88em, title)),
      )
      #block(
        width: 100%,
        fill: pal.fill,
        inset: (x: 7pt, y: 6pt),
        [
          #set par(first-line-indent: 0em)
          #set text(fill: luma(55))
          #body
        ],
      )
    ],
  )
}

// Dashed inline separator bar for discussion breaks or topic shifts (from `THR`)
#let follow-bar(message) = block(
  width: 100%,
  above: 0.7em,
  below: 0.7em,
  grid(
    columns: (1fr, auto, 1fr),
    column-gutter: 4pt,
    align: center + horizon,
    line(length: 100%, stroke: (paint: luma(150), dash: "densely-dashed")),
    text(size: 0.85em, fill: luma(110), message),
    line(length: 100%, stroke: (paint: luma(150), dash: "densely-dashed")),
  ),
)

// -----------------------------------------------------------------------------
// 9. Figures and tables
// -----------------------------------------------------------------------------

#let fig(body, caption: none) = figure(
  body,
  kind: "figure",
  supplement: [Figure],
  caption: caption,
)

#let tbl(body, caption: none) = figure(
  body,
  kind: "table",
  supplement: [Table],
  caption: caption,
)

// -----------------------------------------------------------------------------
// 10. Lecture / Talk banners & pedagogical callouts
// -----------------------------------------------------------------------------

#let lecture(
  number,
  title: none,
  date: none,
  status: none,
  new-page: false,
  new-col: false,
  lecturer: none,
  speaker: none,
  label: auto,
  body,
) = {
  if new-page {
    pagebreak(weak: true)
  } else if new-col {
    colbreak(weak: true)
  }

  let resolved-speaker = if speaker != none { speaker } else { lecturer }

  metadata((
    kind: "lecture",
    number: number,
    title: title,
    date: date,
    lecturer: resolved-speaker,
    status: status,
  ))

  context {
    let badge-label = if label == auto {
      upper(course-meta.get().lecture-label)
    } else {
      upper(label)
    }

    block(
      width: 100%,
      breakable: false,
      above: 1.1em,
      below: 0.8em,
      stroke: (left: 3pt + _accent-border),
      fill: _accent-fill,
      inset: (left: 8pt, right: 7pt, top: 5.5pt, bottom: 5.5pt),
      radius: 2pt,
      [
        #set par(first-line-indent: 0em)
        #grid(
          columns: (1fr, auto),
          column-gutter: 6pt,
          align: (left, right),
          [
            #text(
              size: 0.78em,
              weight: "bold",
              fill: _accent,
            )[#badge-label #number]
            #if title != none [
              #linebreak()
              #text(size: 1.2em, weight: "bold", title)
            ]
            #if resolved-speaker != none [
              #linebreak()
              #text(
                size: 0.85em,
                fill: luma(80),
                _resolve-lecturer(resolved-speaker),
              )
            ]
          ],
          [
            #if date != none [
              #text(size: 0.82em, fill: luma(85), date)
            ]
            #if status != none [
              #let sp = _status-palette(status)
              #if date != none { linebreak() }
              #box(
                fill: sp.fill,
                stroke: 0.5pt + sp.border,
                radius: 3pt,
                inset: (x: 4.5pt, y: 1.5pt),
                text(
                  size: 0.7em,
                  weight: "bold",
                  fill: sp.title,
                )[#upper(status)],
              )
            ]
          ],
        )
      ],
    )
  }

  body
}

#let lec = lecture
#let talk = lecture.with(label: "Talk")

// Compact box for the goals/agenda of a talk or lecture
#let goals(body) = {
  let pal = indexed-colors(9)
  block(
    width: 100%,
    breakable: true,
    above: 0.55em,
    below: 0.8em,
    stroke: (left: 2.5pt + pal.border),
    fill: pal.fill,
    inset: (left: 8pt, right: 6pt, top: 5pt, bottom: 5pt),
    radius: 1.5pt,
    [
      #set par(first-line-indent: 0em)
      #text(weight: "bold", fill: pal.title)[Goals:]
      #h(0.4em)
      #body
    ],
  )
}

#let objectives = goals
#let obj = goals

// Key takeaway box
#let key(body) = {
  let pal = indexed-colors(3)
  block(
    width: 100%,
    breakable: true,
    above: 0.65em,
    below: 0.8em,
    stroke: (left: 2.5pt + pal.border),
    fill: pal.fill,
    inset: (left: 8pt, right: 6pt, top: 5pt, bottom: 5pt),
    radius: 1.5pt,
    [
      #set par(first-line-indent: 0em)
      #text(weight: "bold", fill: pal.title)[Key idea:]
      #h(0.4em)
      #body
    ],
  )
}

#let takeaway = key

// Small hint box
#let hint(body) = {
  let pal = indexed-colors(12.5)
  block(
    width: 100%,
    breakable: true,
    above: 0.45em,
    below: 0.65em,
    stroke: (left: 2.5pt + pal.border),
    fill: pal.fill,
    inset: (left: 8pt, right: 6pt, top: 5pt, bottom: 5pt),
    radius: 1.5pt,
    [
      #set par(first-line-indent: 0em)
      #text(weight: "bold", fill: pal.title)[Hint:]
      #h(0.4em)
      #body
    ],
  )
}

// Solution block (toggleable via `show-solutions: false`)
#let solution(
  body,
  title: [Solution],
  hidden: [Solution omitted.],
) = context {
  let config = _config.get()
  let pal = indexed-colors(7)

  if config.show-solutions {
    block(
      width: 100%,
      breakable: true,
      above: 0.5em,
      below: 0.75em,
      stroke: (left: 2.5pt + pal.border),
      fill: pal.fill,
      inset: (left: 8pt, right: 6pt, top: 5pt, bottom: 5pt),
      radius: 1.5pt,
      [
        #set par(first-line-indent: 0em)
        #text(weight: "bold", fill: pal.title)[#title:]
        #h(0.4em)
        #body
      ],
    )
  } else if hidden != none {
    text(fill: luma(145), style: "italic", hidden)
  }
}

#let sol = solution

#let draft-only(body) = context {
  if _config.get().draft { body }
}

#let final-only(body) = context {
  if not _config.get().draft { body }
}

// -----------------------------------------------------------------------------
// 11. Review annotations / highlights (bright OKLCH tags)
// -----------------------------------------------------------------------------

#let _annotation(tag, hue, body) = context {
  if _config.get().show-review {
    let pal = indexed-colors(hue)
    metadata((
      kind: "annotation",
      tag: tag,
      hue: hue,
      body: body,
    ))

    highlight(
      fill: pal.border.lighten(55%),
      radius: 2pt,
      extent: 0.5pt,
      [
        #text(fill: pal.title.darken(15%), weight: "bold")[#tag]
        #h(0.3em)
        #body
      ],
    )
  }
}

#let todo(body) = _annotation("TODO", 3.5, body)
#let fix(body) = _annotation("FIXME", 1.0, body)
#let check(body) = _annotation("CHECK", 12.5, body)
#let review(body) = _annotation("REVIEW", 14.5, body)
#let ask(body) = _annotation("ASK", 9.0, body)
#let idea(body) = _annotation("IDEA", 7.0, body)
#let draft(body) = _annotation("DRAFT", 11.0, body)

#let flag(tag, hue, body) = _annotation(tag, hue, body)

#let hl(body) = highlight(fill: balanced-color(4.5, 35%, 88%), radius: 1.5pt, body)

// -----------------------------------------------------------------------------
// 12. Lists for the front and back matter
// -----------------------------------------------------------------------------

#let _page-number(loc) = counter(page).display(at: loc)

#let _numbered-figure(loc, kind) = {
  let ns = counter(figure.where(kind: kind)).at(loc)
  let n = if ns.len() > 0 { ns.first() } else { 0 }
  _chaptered-numbering(n)
}

#let _thm-number(loc) = _numbered-figure(loc, "thm")

#let _footnote-number(loc) = counter(footnote).display(at: loc)

#let _entry-table(header, rows) = table(
  columns: (auto, 1fr, auto),
  align: (left, left, right),
  stroke: none,
  inset: (x: 3.5pt, y: 2.5pt),
  table.header(..header),
  table.hline(stroke: 0.6pt + _accent-border),
  ..rows.flatten(),
)

#let list-of-lectures(
  title: [Lectures & Talks],
  show-status: true,
  show-lecturer: auto,
) = {
  heading(level: 1, numbering: none, outlined: true)[#title]

  context {
    let label-name = course-meta.get().lecture-label
    let entries = query(metadata).filter(m => (
      type(m.value) == dictionary
        and m.value.at("kind", default: none) == "lecture"
    ))

    if entries.len() == 0 {
      text(style: "italic")[No lectures.]
    } else {
      let include-lecturer = if show-lecturer == auto {
        entries
          .filter(m => m.value.at("lecturer", default: none) != none)
          .len() > 0
      } else {
        show-lecturer
      }

      let rows = entries.map(m => {
        let v = m.value
        let loc = m.location()
        let row = (
          link(loc)[#label-name #v.number],
          if v.date != none { v.date } else { [—] },
          if v.title != none { v.title } else { [—] },
        )
        if include-lecturer {
          row = row + (
            if v.at("lecturer", default: none) != none {
              _resolve-lecturer(v.lecturer)
            } else {
              [—]
            },
          )
        }
        if show-status {
          row = row + (
            if v.status != none {
              let sp = _status-palette(v.status)
              text(
                fill: sp.title,
                weight: "bold",
                size: 0.82em,
              )[#upper(v.status)]
            } else {
              [—]
            },
          )
        }
        row + (link(loc)[#_page-number(loc)],)
      })

      let header = ([*#label-name*], [*Date*], [*Topic*])
      if include-lecturer { header = header + ([*Speaker*],) }
      if show-status { header = header + ([*Status*],) }
      header = header + ([*Page*],)

      let cols = (auto, auto, 1fr)
      if include-lecturer { cols = cols + (auto,) }
      if show-status { cols = cols + (auto,) }
      cols = cols + (auto,)

      let alignment = (left, left, left)
      if include-lecturer { alignment = alignment + (left,) }
      if show-status { alignment = alignment + (right,) }
      alignment = alignment + (right,)

      table(
        columns: cols,
        align: alignment,
        stroke: none,
        inset: (x: 3.5pt, y: 2.5pt),
        table.header(..header),
        table.hline(stroke: 0.6pt + _accent-border),
        ..rows.flatten(),
      )
    }
  }
}

#let list-of-definitions(
  title: [List of Definitions],
  only-named: false,
) = {
  heading(level: 1, numbering: none, outlined: true)[#title]

  context {
    let entries = query(metadata).filter(m => (
      type(m.value) == dictionary
        and m.value.at("kind", default: none) == "thm-entry"
        and m.value.category == "Definition"
    ))

    if only-named {
      entries = entries.filter(m => m.value.name != none)
    }

    if entries.len() == 0 {
      text(style: "italic")[No definitions.]
    } else {
      let rows = entries.map(m => {
        let v = m.value
        let loc = m.location()
        (
          link(loc)[#_thm-number(loc)],
          if v.name != none { v.name } else { [—] },
          link(loc)[#_page-number(loc)],
        )
      })
      _entry-table(([*Definition*], [*Name*], [*Page*]), rows)
    }
  }
}

#let list-of-theorems(
  title: [List of Theorems and Results],
  only: none,
  exclude: (
    "Definition",
    "Example",
    "Algorithm",
    "Exercise",
    "Problem",
    "Question",
  ),
) = {
  heading(level: 1, numbering: none, outlined: true)[#title]

  context {
    let entries = query(metadata).filter(m => (
      type(m.value) == dictionary
        and m.value.at("kind", default: none) == "thm-entry"
    ))

    if only != none {
      entries = entries.filter(m => m.value.category in only)
    } else if exclude != none {
      entries = entries.filter(m => m.value.category not in exclude)
    }

    if entries.len() == 0 {
      text(style: "italic")[No entries.]
    } else {
      let rows = entries.map(m => {
        let v = m.value
        let loc = m.location()
        (
          link(loc)[#v.category #_thm-number(loc)],
          if v.name != none { v.name } else { [—] },
          link(loc)[#_page-number(loc)],
        )
      })
      _entry-table(([*Statement*], [*Name*], [*Page*]), rows)
    }
  }
}

#let list-of-exercises(
  title: [List of Exercises & Open Questions],
  only: ("Exercise", "Problem", "Question"),
) = {
  heading(level: 1, numbering: none, outlined: true)[#title]

  context {
    let entries = query(metadata).filter(m => (
      type(m.value) == dictionary
        and m.value.at("kind", default: none) == "thm-entry"
        and m.value.category in only
    ))

    if entries.len() == 0 {
      text(style: "italic")[No exercises.]
    } else {
      let rows = entries.map(m => {
        let v = m.value
        let loc = m.location()
        (
          link(loc)[#v.category #_thm-number(loc)],
          if v.name != none { v.name } else { [—] },
          link(loc)[#_page-number(loc)],
        )
      })
      _entry-table(([*Item*], [*Name*], [*Page*]), rows)
    }
  }
}

#let list-of-algorithms(
  title: [List of Algorithms],
  show-if-empty: false,
) = context {
  let entries = query(metadata).filter(m => (
    type(m.value) == dictionary
      and m.value.at("kind", default: none) == "thm-entry"
      and m.value.category == "Algorithm"
  ))

  if entries.len() > 0 or show-if-empty {
    heading(level: 1, numbering: none, outlined: true)[#title]

    if entries.len() == 0 {
      text(style: "italic")[No algorithms.]
    } else {
      let rows = entries.map(m => {
        let v = m.value
        let loc = m.location()
        (
          link(loc)[#_thm-number(loc)],
          if v.name != none { v.name } else { [—] },
          link(loc)[#_page-number(loc)],
        )
      })
      _entry-table(([*Algorithm*], [*Name*], [*Page*]), rows)
    }
  }
}

#let list-of-footnotes(title: [List of Footnotes]) = {
  heading(level: 1, numbering: none, outlined: true)[#title]

  context {
    let notes = query(footnote)

    if notes.len() == 0 {
      text(style: "italic")[No footnotes.]
    } else {
      grid(
        columns: (auto, 1fr, auto),
        column-gutter: 0.6em,
        row-gutter: 0.4em,
        align: (left, left, right),
        ..notes
          .map(n => {
            let loc = n.location()
            (
              text(weight: "bold")[#_footnote-number(loc).],
              n.body,
              link(loc)[#_page-number(loc)],
            )
          })
          .flatten(),
      )
    }
  }
}

#let review-summary(
  title: [Review Summary],
  tags: _review-tags,
) = {
  heading(level: 1, numbering: none, outlined: true)[#title]

  context {
    let items = query(metadata).filter(m => (
      type(m.value) == dictionary
        and m.value.at("kind", default: none) == "annotation"
    ))

    if items.len() == 0 {
      text(style: "italic")[No review items.]
    } else {
      block(
        below: 0.8em,
        text(size: 0.9em, fill: luma(85))[
          #items.len() open review items across #tags.len() tags.
        ],
      )

      let cells = tags.map(tag => {
        let n = items.filter(m => m.value.tag == tag).len()
        let pal = _review-palette(tag)
        block(
          width: 100%,
          fill: pal.fill,
          stroke: (left: 2pt + pal.border),
          radius: 2pt,
          inset: 6pt,
          [
            #text(
              size: 1.25em,
              weight: "bold",
              fill: pal.title,
            )[#n]
            #linebreak()
            #text(
              size: 0.75em,
              weight: "bold",
              fill: pal.title,
            )[#tag]
          ],
        )
      })

      grid(
        columns: (1fr, 1fr, 1fr, 1fr),
        column-gutter: 6pt,
        row-gutter: 6pt,
        ..cells,
      )
    }
  }
}

#let list-of-review(
  title: [Review Items],
  only: none,
  group: true,
) = {
  heading(level: 1, numbering: none, outlined: true)[#title]

  context {
    let items = query(metadata).filter(m => (
      type(m.value) == dictionary
        and m.value.at("kind", default: none) == "annotation"
    ))

    if only != none {
      items = items.filter(m => m.value.tag in only)
    }

    if items.len() == 0 {
      text(style: "italic")[No review items.]
    } else if group {
      let custom-tags = items.fold((), (acc, m) => {
        let tag = m.value.tag
        if tag in _review-tags or tag in acc { acc } else { acc + (tag,) }
      })

      for tag in _review-tags + custom-tags {
        let tagged = items.filter(m => m.value.tag == tag)
        let pal = _review-palette(tag)
        if tagged.len() > 0 {
          block(
            above: 0.85em,
            below: 0.35em,
            [
              #text(
                weight: "bold",
                fill: pal.title,
              )[#tag]
              #text(size: 0.8em, fill: luma(90))[(#tagged.len())]
            ],
          )
          grid(
            columns: (auto, 1fr, auto),
            column-gutter: 0.6em,
            row-gutter: 0.4em,
            align: (left, left, right),
            ..tagged
              .map(m => {
                let v = m.value
                let loc = m.location()
                (
                  text(fill: pal.title)[•],
                  v.body,
                  link(loc)[#_page-number(loc)],
                )
              })
              .flatten(),
          )
        }
      }
    } else {
      grid(
        columns: (auto, 1fr, auto),
        column-gutter: 0.6em,
        row-gutter: 0.4em,
        align: (left, left, right),
        ..items
          .map(m => {
            let v = m.value
            let loc = m.location()
            let pal = indexed-colors(v.hue)
            (
              text(
                fill: pal.title,
                weight: "bold",
                size: 0.8em,
              )[#v.tag],
              v.body,
              link(loc)[#_page-number(loc)],
            )
          })
          .flatten(),
      )
    }
  }
}

#let list-of-figures(title: [List of Figures]) = {
  heading(level: 1, numbering: none, outlined: true)[#title]
  outline(title: none, target: figure.where(kind: "figure"))
}

#let list-of-tables(title: [List of Tables]) = {
  heading(level: 1, numbering: none, outlined: true)[#title]
  outline(title: none, target: figure.where(kind: "table"))
}
