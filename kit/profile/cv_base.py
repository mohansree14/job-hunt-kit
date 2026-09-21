r"""The fixed parts of your CV, in LaTeX. Every tailored CV is built from this plus one role.py.

Everything here must be true and must also appear in cv-facts.md. Escape LaTeX: \&  \%  \#  \_
Name, phone, email and links come from profile.json, not from here.
"""

# Jobs, most recent first. A role.py can swap any job's bullets with experience={"key": [...]},
# or its header line with headers={"key": "..."}. optional=True jobs appear only when a role.py
# gives them bullets (e.g. an old internship that only matters for some roles).
JOBS = [
    dict(key="current",
         header=r"\textbf{Your Job Title | Employer | City, UK | Mon YYYY -- Present} \hfill",
         bullets=[
             r"What you built or changed, then how you did it.",
             r"A second achievement, in plain words.",
             r"A third one.",
         ]),
    dict(key="previous",
         header=r"\textbf{Job Title | Employer | City | Mon YYYY -- Mon YYYY} \hfill",
         bullets=[
             r"Achievement, with an honest metric only if you can defend it in interview.",
             r"Achievement.",
             r"Achievement.",
         ]),
    dict(key="older", optional=True,
         header=r"\textbf{Intern | Employer | City | Mon YYYY -- Mon YYYY} \hfill",
         bullets=[]),
]

# Whole sections placed straight after Professional Experience (e.g. Open Source). Leave empty if none.
AFTER_EXPERIENCE = [
    # r"""
    # \section{Open Source Contributions}
    # \begin{itemize}
    #     \item ...
    # \end{itemize}
    # """,
]

EDUCATION = r"""
\section{Education}
\textbf{Degree | University | YYYY -- YYYY} \hfill \\
\begin{itemize}
    \item \textbf{Dissertation:} Title.
    \item \textbf{Modules:} Module, Module, Module.
\end{itemize}
"""

TAIL = r"""
\section{Achievements}
\begin{itemize}
    \item Achievement.
\end{itemize}

\section{Certifications}
Certification | Certification
"""

# Reusable project paragraphs for role.py files: projects=[P_EXAMPLE].
P_EXAMPLE = r"\textbf{Project Name} (\href{https://github.com/you/project}{GitHub}): one or two lines on what it does and what you found."
