# LaTeX preamble

```latex
\usepackage{graphicx}
\usepackage{float}
\usepackage{microtype}
\usepackage{listings}
\usepackage{amsthm}
\newtheorem{theorem}{Theorem}
\newtheorem{remark}{Remark}
\newtheorem{example}{Example}
\usepackage{titlesec}
\usepackage{environ}
\usepackage{fancyhdr}
\usepackage{booktabs}
\usepackage{array}
\usepackage{enumitem}
\setmainfont{texgyrepagella}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
\setsansfont{texgyreheros}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic,Scale=0.96]
\definecolor{Ink}{HTML}{102C40}
\definecolor{Sea}{HTML}{007771}
\definecolor{Rust}{HTML}{AC4320}
\geometry{top=0.88in,bottom=0.85in,left=0.87in,right=0.87in,headheight=15pt,headsep=17pt,footskip=28pt}
\makeatletter
\setcounter{tocdepth}{1}
\hypersetup{bookmarksdepth=3,bookmarksnumbered=true}
\renewcommand{\tableofcontents}{%
  \setcounter{page}{7}\thispagestyle{fancy}
  \hypertarget{tocstart}{}\pdfbookmark[1]{Table of contents}{contents}
  {\sffamily\bfseries\fontsize{24}{27}\selectfont Table of contents\par}
  \vspace{4pt}{\color{Sea}\hrule height 1pt}\vspace{7pt}
  \begingroup\sffamily\fontsize{10.5}{12.5}\selectfont\setlength{\parskip}{0.4pt}
  \@starttoc{toc}\endgroup
  \vfill
  {\color{Sea}\hrule height 0.6pt}\vspace{7pt}
  {\sffamily\bfseries\color{Sea}Graphical abstracts\par}
  {\sffamily\small
   \hyperlink{plate1}{01\quad Study overview}\hfill
   \hyperlink{plate2}{02\quad Cohorts}\hfill
   \hyperlink{plate3}{03\quad Referrals}\par
   \hyperlink{plate4}{04\quad Source checks}\hfill
   \hyperlink{plate5}{05\quad Examples}\hfill
   \hyperlink{plate6}{06\quad Recalculations}\par}
  \vspace{6pt}
  {\sffamily\bfseries\color{Sea}How to follow a finding\par}
  Open a Results bookmark to reach a paper or issue. The E and M prefixes identify the entomology and multidisciplinary cohorts. Each minor L2 graphic names the source version and locates the evidence for each assessment.\par
}
\renewcommand*\l@subsection{\@dottedtocline{2}{1.5em}{3em}}
\makeatother
\newcommand{\StartProfiles}{%
  \addtocontents{toc}{\protect\setcounter{tocdepth}{2}}%
  \titleformat{\subsection}{\sffamily\bfseries\color{Ink}\fontsize{15}{18}\selectfont}{\textcolor{Sea}{\thesubsection}}{0.55em}{}%
  \titlespacing*{\subsection}{0pt}{0pt}{6pt}%
  \titleformat{\subsubsection}{\sffamily\bfseries\color{Sea}\fontsize{11}{13}\selectfont}{\thesubsubsection}{0.65em}{}%
  \titlespacing*{\subsubsection}{0pt}{5pt}{1pt}%
}
\newcommand{\RegisterGroup}[1]{%
  \addtocontents{toc}{\protect\setcounter{tocdepth}{2}}\phantomsection\addcontentsline{toc}{subsection}{#1}%
  \addtocontents{toc}{\protect\setcounter{tocdepth}{1}}%
  {\sffamily\bfseries\fontsize{16}{19}\selectfont #1\par}
  \fontsize{10}{12}\selectfont\setlength{\parskip}{2pt}%
  \titleformat{\subsection}{\sffamily\bfseries\color{Ink}\fontsize{11}{13}\selectfont}{\textcolor{Sea}{\thesubsection}}{0.6em}{}%
  \titlespacing*{\subsection}{0pt}{4pt}{0pt}%
  \titleformat{\subsubsection}[runin]{\sffamily\bfseries\color{Sea}\fontsize{10}{12}\selectfont}{\thesubsubsection}{0.55em}{}[.]%
  \titlespacing*{\subsubsection}{0pt}{0pt}{0.5em}%
}
\newcommand{\MinorStyle}{%
  \floatplacement{figure}{H}%
  \setlength{\intextsep}{3pt}%
  \captionsetup{font={footnotesize,sf},skip=2pt}%
  \titleformat{\subsection}{\sffamily\bfseries\color{Ink}\fontsize{12}{14}\selectfont}{\textcolor{Sea}{\thesubsection}}{0.6em}{}%
  \titlespacing*{\subsection}{0pt}{7pt}{0pt}%
}
\newcommand{\MinorBand}[1]{{\sffamily\bfseries\fontsize{13}{15}\selectfont #1\par}}
\newcommand{\EndRegister}{%
  \fontsize{10.5}{13.5}\selectfont\setlength{\parskip}{5pt}%
  \titleformat{\subsection}{\sffamily\bfseries\color{Sea}\fontsize{12}{14}\selectfont}{\thesubsection}{0.55em}{}%
  \titlespacing*{\subsection}{0pt}{8pt}{2pt}%
}
\AtBeginEnvironment{thebibliography}{\phantomsection\addcontentsline{toc}{section}{References and source notes}}
% Keep the page artwork in vector form, with searchable text and direct navigation.
\newcommand{\AuditPlate}[2]{%
  \thispagestyle{empty}%
  \hypertarget{plate#1}{}\pdfbookmark[1]{#2}{visual#1}%
  \AddToHookNext{shipout/background}{%
    \put(0,-\paperheight){\includegraphics[page=#1,width=\paperwidth,height=\paperheight]{../../docs/manuscript/assets/visual-abstracts.pdf}}}%
  \null\clearpage
}
\newcommand{\ResultJump}[2]{%
  \put(39bp,-#1bp){\hyperlink{subsection.7.#2}{\XeTeXLinkBox{\phantom{\rule{534bp}{15bp}}}}}}
\RenewEnviron{titlepage}{%
  \AuditPlate{1}{From screening signals to case review}
  \AuditPlate{2}{Two cohorts, one mark per entry}
  \AuditPlate{3}{Which signals became referrals?}
  \AuditPlate{4}{What the source checks established}
  \AddToHookNext{shipout/foreground}{\ResultJump{169}{3}\ResultJump{357}{5}\ResultJump{582}{21}}
  \AuditPlate{5}{Three ways to check a finding}
  \AddToHookNext{shipout/foreground}{\ResultJump{399}{226}\ResultJump{478}{187}\ResultJump{593}{144}\ResultJump{675}{354}}
  \AuditPlate{6}{When does the conclusion change?}
}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\sffamily\bfseries\small\color{Sea}\hyperlink{tocstart}{SCIENCE AUDIT\quad /\quad Contents}}
\fancyhead[R]{\sffamily\small\color{Ink}Computational reproducibility\quad /\quad December 2026}
\fancyfoot[L]{\sffamily\small\color{Ink}Tucker Chambers\quad /\quad Daniel Ari Friedman}
\fancyfoot[R]{\sffamily\bfseries\color{Sea}\thepage}
\renewcommand{\headrulewidth}{0.55pt}
\renewcommand{\footrulewidth}{0.35pt}
\titleformat{\section}{\sffamily\bfseries\color{Ink}\fontsize{20}{23}\selectfont}{\textcolor{Sea}{\thesection}}{0.55em}{}
\titleformat{\subsection}{\sffamily\bfseries\color{Sea}\fontsize{12}{14}\selectfont}{\thesubsection}{0.55em}{}
\titlespacing*{\section}{0pt}{0pt}{8pt}
\titlespacing*{\subsection}{0pt}{8pt}{2pt}
\renewcommand{\arraystretch}{1.12}
\setlength{\tabcolsep}{9pt}
\captionsetup{font={small,sf},labelfont={bf,color=Sea},justification=raggedright,singlelinecheck=false,skip=4pt}
\setlength{\intextsep}{7pt}
\setlength{\textfloatsep}{8pt}
\setlength{\bibsep}{6pt}
\renewcommand{\bibfont}{\fontsize{9.5}{12}\selectfont}
\AtBeginDocument{\renewcommand{\refname}{References and source notes}}
\providecommand{\doi}[1]{\href{https://doi.org/#1}{doi.org/#1}}
\setlist{nosep,leftmargin=1.3em}
\AtBeginDocument{\color{Ink}\hypersetup{allcolors=Sea}\fontsize{10.5}{13.5}\selectfont\setlength{\parskip}{5pt}}
```
