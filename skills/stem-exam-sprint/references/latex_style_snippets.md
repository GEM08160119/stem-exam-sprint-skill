# Eye-Friendly LaTeX Style Snippets (Subject-Adaptive Reference)

> These are **modular reference snippets**, not a rigid lock-in template. Adapt colors, author text, cards, and domain packages freely to fit any STEM course.

## 1. Soft Eye-Friendly Color Palette

```latex
\usepackage[UTF8,heading=false,scheme=plain]{ctex}
\usepackage[a4paper,left=1.55cm,right=1.55cm,top=1.85cm,bottom=1.85cm,headheight=14pt]{geometry}
\usepackage{amsmath,amssymb,mathtools,graphicx}
\usepackage[dvipsnames,svgnames,table]{xcolor}
\usepackage{tcolorbox}
\tcbuselibrary{skins,breakable}
\usepackage{booktabs,array,tabularx,fancyhdr,hyperref,enumitem,needspace}

% Primary brand & neutral reading tones
\definecolor{BrandBlue}{HTML}{1F4E79}
\definecolor{BrandLight}{HTML}{EEF4FA}
\definecolor{BrandMid}{HTML}{3B73A8}

% Author badge accent (Wisteria Purple — feel free to customize)
\definecolor{AuthorDark}{HTML}{8E74BC}
\definecolor{AuthorBorder}{HTML}{B9A5D8}
\definecolor{AuthorBg}{HTML}{F7F3FC}

% 3-tier exam-frequency tags (Red: Must-Master / Amber: High-Freq / Teal: Foundation)
\definecolor{HighRed}{HTML}{C0392B}
\definecolor{HighRedBg}{HTML}{FDEDEC}
\definecolor{MidAmber}{HTML}{B9770E}
\definecolor{MidAmberBg}{HTML}{FEF5E7}
\definecolor{BaseTeal}{HTML}{1E7E5A}
\definecolor{BaseTealBg}{HTML}{EAFAF1}

% Solution callout & card surfaces
\definecolor{AnsBg}{HTML}{F4F8F6}
\definecolor{AnsLine}{HTML}{2E8B57}
\definecolor{CardBorder}{HTML}{D2DCE6}
\definecolor{ImgBorder}{HTML}{CBD5E1}
\definecolor{MutedText}{HTML}{566573}
\definecolor{DarkText}{HTML}{1F2933}
```

## 2. Cover Author Box & Running Header / Footer

```latex
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\footnotesize\color{MutedText} <Course Name> $\cdot$ Final Exam Sprint Handbook}
\fancyhead[R]{\footnotesize\color{BrandBlue}\leftmark}
\fancyfoot[L]{\footnotesize\color{AuthorDark}\textbf{Author: <Your Name>}}
\fancyfoot[R]{\footnotesize\color{MutedText} Page \thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.3pt}
\renewcommand{\headrule}{\hbox to\headwidth{\color{CardBorder}\leaders\hrule height \headrulewidth\hfill}}
\renewcommand{\footrule}{\hbox to\headwidth{\color{CardBorder}\leaders\hrule height \footrulewidth\hfill}}

% Cover author badge
\begin{center}
\begin{tcolorbox}[
  enhanced,
  width=0.62\linewidth,
  colback=AuthorBg,
  colframe=AuthorBorder,
  boxrule=1pt,
  arc=4pt,
  halign=center,
  top=5pt,bottom=5pt
]
  {\normalsize\bfseries\color{AuthorDark} Author: <Your Name>}
\end{tcolorbox}
\end{center}
```

## 3. Exam-Frequency Badges & Intact Single-Page Question Card (`QCard`)

```latex
\newcommand{\BadgeHigh}{\tcbox[on line,boxsep=1.2pt,left=4pt,right=4pt,top=1pt,bottom=1pt,colback=HighRed,colframe=HighRed,arc=2pt,fontupper=\bfseries\scriptsize\color{white}]{期末高危必考}}
\newcommand{\BadgeMid}{\tcbox[on line,boxsep=1.2pt,left=4pt,right=4pt,top=1pt,bottom=1pt,colback=MidAmberBg,colframe=MidAmber,boxrule=0.6pt,arc=2pt,fontupper=\bfseries\scriptsize\color{MidAmber}]{高频客观考点}}
\newcommand{\BadgeBase}{\tcbox[on line,boxsep=1.2pt,left=4pt,right=4pt,top=1pt,bottom=1pt,colback=BaseTealBg,colframe=BaseTeal,boxrule=0.6pt,arc=2pt,fontupper=\bfseries\scriptsize\color{BaseTeal}]{基础巩固必会}}

% Omit `breakable` so stem, figure, options, and solution never split across pages.
% For multi-page worked calculation problems, define a separate `breakable` card.
\newtcolorbox{QCard}[4]{%
  enhanced,
  colback=white,
  colframe=CardBorder,
  colbacktitle=BrandLight,
  coltitle=BrandBlue,
  boxrule=0.65pt,
  arc=3pt,
  left=7.5pt,right=7.5pt,top=5pt,bottom=5pt,
  toptitle=3pt,bottomtitle=3pt,
  before skip=4pt,after skip=4pt,
  title={\textbf{#1}\enspace{\footnotesize\color{MutedText}[#2]} \hfill #3},
  borderline west={2.5pt}{0pt}{#4}
}

\newcommand{\AnsBox}[2]{%
  \par\vspace{3.5pt}
  \begin{tcolorbox}[
    enhanced,
    colback=AnsBg,
    colframe=AnsLine!35!white,
    boxrule=0.4pt,
    borderline west={2pt}{0pt}{AnsLine},
    arc=2pt,
    left=6.5pt,right=6.5pt,top=3.5pt,bottom=3.5pt,
    before skip=1.5pt,after skip=0pt
  ]
    {\small\textbf{\color{AnsLine}【标准答案】}\enspace \textbf{#1}}\\[1.5pt]
    {\small\textbf{\color{BrandBlue}【保姆级解析】}\enspace #2}
  \end{tcolorbox}
}
```

## 4. Recommended Domain Packages (Mix & Match)

- **Mechanics / Mechanical Engineering**: `tikz` + `\usetikzlibrary{arrows.meta,patterns,calc,decorations.pathmorphing}` (free-body diagrams, shear/moment diagrams, stress elements, linkages).
- **Electrical / Electronics / Control**: `circuitikz`, `siunitx`.
- **Calculus / Linear Algebra / Probability**: `pgfplots`, `bm`.
- **Chemistry / Materials**: `mhchem`.
- **CS / Algorithms**: `listings` or styled `tcolorbox` code blocks (avoid raw backticks in prose).

## 5. Pre-Compile Hygiene Checklist

- **Zero missing glyphs**: Never emit raw Emoji, circled digits (`①②③④` -> use `（1）（2）`), or backticks.
- **Macro spacing**: Always keep a space after `\enspace` before another token or command.
- **Figure height cap**: Constrain both `width=...` and `height=2.45cm..3.5cm,keepaspectratio` inside `QCard` so tall figures do not push entire cards onto the next page leaving large whitespace.
- **Proof-sheet first**: For documents exceeding 15 pages, build and visually inspect a 1-2 page sample via `tex_build_check.py preview` before batch-generating the entire book.
