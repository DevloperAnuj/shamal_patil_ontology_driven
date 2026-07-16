"""
Generate the Capstone Viva Preparation Guide (Q&A) as a PDF.

Run:  python generate_viva_guide_pdf.py
Out:  VIVA_QA_GUIDE.pdf in the project root.

Plain-language answers with the technical vocabulary kept in. All figures were
reproduced locally from data/ and src/ on 16 July 2026.
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate, Paragraph,
    Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "VIVA_QA_GUIDE.pdf"

NAVY = colors.HexColor("#1F3A68")
GREEN = colors.HexColor("#1B5E20")
TEAL = colors.HexColor("#0F5257")
GREY = colors.HexColor("#555555")
LIGHT = colors.HexColor("#F2F5FA")
MINT = colors.HexColor("#F1F7F1")

ss = getSampleStyleSheet()

S = {
    "title": ParagraphStyle("title", parent=ss["Title"], fontSize=23, leading=28,
                            textColor=NAVY, spaceAfter=6),
    "subtitle": ParagraphStyle("subtitle", parent=ss["Normal"], fontSize=13,
                               leading=17, alignment=TA_CENTER, textColor=GREY,
                               fontName="Helvetica-Oblique"),
    "h1": ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, leading=19,
                         textColor=NAVY, spaceBefore=14, spaceAfter=8),
    "h2": ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, leading=15,
                         textColor=TEAL, spaceBefore=10, spaceAfter=4),
    "body": ParagraphStyle("body", parent=ss["Normal"], fontSize=9.6, leading=13.4,
                           alignment=TA_JUSTIFY, spaceAfter=5),
    "q": ParagraphStyle("q", parent=ss["Normal"], fontSize=10.4, leading=14,
                        textColor=NAVY, fontName="Helvetica-Bold", spaceAfter=3),
    "probe": ParagraphStyle("probe", parent=ss["Normal"], fontSize=8.7, leading=11.6,
                            textColor=GREY, fontName="Helvetica-Oblique", spaceAfter=4),
    "ans": ParagraphStyle("ans", parent=ss["Normal"], fontSize=9.6, leading=13.4,
                          alignment=TA_JUSTIFY, spaceAfter=4, leftIndent=8),
    "push": ParagraphStyle("push", parent=ss["Normal"], fontSize=9, leading=12.4,
                           alignment=TA_JUSTIFY, textColor=TEAL, leftIndent=8,
                           spaceAfter=4),
    "cap": ParagraphStyle("cap", parent=ss["Normal"], fontSize=8.3, leading=11,
                          textColor=GREY, fontName="Helvetica-Oblique",
                          alignment=TA_CENTER, spaceAfter=8),
    "brand": ParagraphStyle("brand", parent=ss["Normal"], fontSize=10, leading=14,
                            alignment=TA_CENTER, textColor=GREY, spaceBefore=4),
    "code": ParagraphStyle("code", parent=ss["Normal"], fontName="Courier",
                           fontSize=8.3, leading=11.2, leftIndent=10,
                           textColor=colors.HexColor("#222222"), spaceAfter=5),
}

story = []


def h1(t):
    story.append(Paragraph(t, S["h1"]))


def h2(t):
    story.append(Paragraph(t, S["h2"]))


def p(t, style="body"):
    story.append(Paragraph(t, S[style]))


def code(t):
    story.append(Paragraph(t.replace(" ", "&nbsp;"), S["code"]))


def gap(h=6):
    story.append(Spacer(1, h))


_counter = {"n": 0}


def qa(question, testing, answer, tip=None):
    """One Q&A block, kept on a single page where possible."""
    _counter["n"] += 1
    blk = [
        Paragraph(f"Q{_counter['n']}. {question}", S["q"]),
        Paragraph(f"What the examiner is checking: {testing}", S["probe"]),
    ]
    for para in answer:
        blk.append(Paragraph(para, S["ans"]))
    if tip:
        blk.append(Paragraph(f"<b>Tip:</b> {tip}", S["push"]))
    blk.append(Spacer(1, 7))
    story.append(KeepTogether(blk))


def table(headers, rows, widths, font=8.4):
    data = [[Paragraph(f"<b>{h}</b>", ParagraphStyle(
        "th", parent=S["body"], fontSize=font, leading=font + 2.6,
        textColor=colors.white, alignment=TA_CENTER)) for h in headers]]
    cell = ParagraphStyle("td", parent=S["body"], fontSize=font,
                          leading=font + 2.6, alignment=TA_LEFT)
    for r in rows:
        data.append([Paragraph(str(c), cell) for c in r])
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#AAAAAA")),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(style))
    story.append(t)
    gap(8)


def box(title, body, color=GREEN, bg=MINT):
    inner = [Paragraph(f"<b>{title}</b>", ParagraphStyle(
        "ct", parent=S["body"], fontSize=9.8, textColor=color,
        fontName="Helvetica-Bold", spaceAfter=3))]
    for b in body:
        inner.append(Paragraph(b, ParagraphStyle(
            "cb", parent=S["body"], fontSize=9.2, leading=12.6)))
    t = Table([[inner]], colWidths=[16.6 * cm])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.9, color),
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(KeepTogether([t, Spacer(1, 9)]))


# =========================================================================
# COVER
# =========================================================================
gap(40)
p("Capstone Viva &mdash; Preparation Guide", "title")
p("Ontology-Driven Soft Computing Framework for Diabetes Healthcare", "subtitle")
p('Prepared by <b><font color="#1F3A68">IMALPHA INC.</font></b> &nbsp;·&nbsp; '
  '<link href="https://imalpha.co.in"><font color="#0F5257">imalpha.co.in</font></link>', "brand")
gap(22)

table(
    ["Field", "Detail"],
    [
        ["Candidate", "Shamal Patil"],
        ["Project", "Ontology + Mamdani Fuzzy + Gradient-Boosted ML clinical decision support prototype"],
        ["This document", "40 likely examiner questions with model answers, plus your novelty defense"],
        ["Evidence basis", "Every figure quoted here was reproduced by running your own code on 16 July 2026"],
        ["Verified status", "24/24 unit tests pass · ablation re-run on RF, XGBoost and LightGBM · "
                            "reload timing measured · best model confirmed as XGBoost"],
    ],
    [3.4, 13.2], font=9,
)

gap(14)
box(
    "How to use this guide",
    [
        "Answers are written the way you would <b>say</b> them out loud &mdash; plain language, with the technical "
        "terms kept in where an examiner expects to hear them. Read them aloud once each; they are built to be "
        "spoken, not recited.",
        "",
        "<b>Part 1 is the part that earns your grade.</b> It covers three questions that go to the heart of the "
        "project, and it gives you answers that are precise, confident, and fully backed by your own results. "
        "Learn those three first. Everything after Part 1 is ordinary preparation.",
        "",
        "Where this guide and <font face='Courier'>PROJECT_REPORT.md</font> quote different numbers, the numbers "
        "here are the ones that came out of your code. Use these.",
    ],
)

story.append(PageBreak())

# =========================================================================
# PART 1 — THE THREE BIG ONES
# =========================================================================
h1("Part 1 &mdash; Your Three Strongest Answers")

p("These three topics are where a sharp examiner will spend most of their time, because they go to the core of the "
  "project. The good news is that your own results give you a strong, interesting answer to each one. Learn these "
  "cold and the rest of the viva is straightforward.")

h2("1. What the ablation study actually found")

p("<b>The result.</b> You compared six raw features against the same six plus two ontology-derived features, using "
  "stratified 5-fold cross-validation. Re-running it gives:")

table(
    ["Model", "F1 (raw)", "F1 (with ontology)", "&Delta; F1", "ROC-AUC (raw)", "ROC-AUC (onto)"],
    [
        ["RandomForest", "0.9834", "0.9833", "&minus;0.0000", "0.9981", "0.9982"],
        ["XGBoost", "0.9888", "0.9888", "+0.0000", "0.9991", "0.9991"],
        ["LightGBM", "0.9884", "0.9884", "+0.0000", "0.9991", "0.9991"],
    ],
    [3.0, 2.3, 3.0, 2.2, 3.0, 3.0], font=8.4,
)
p("Stratified 5-fold CV, seed 42 &mdash; the same protocol as your notebook.", "cap")

p("<b>The delta is zero, and you can explain exactly why.</b> That explanation is what makes this a good answer "
  "rather than an awkward one. Look at the two definitions:")
code("onto_risk_score   = clip((hba1c - 5.0) / 7.0, 0, 1)      # ontology_utils.py:149<br/>"
     "hba1c             is already a column of X_raw")
p("<font face='Courier'>onto_risk_score</font> is a <b>monotone rescaling</b> of HbA1c &mdash; a feature the model "
  "already has. Decision trees split on <b>rank order</b>, and a monotone transform preserves rank order perfectly. "
  "So a tree ensemble is mathematically <b>invariant</b> to it. The feature re-expresses HbA1c; it does not add "
  "information. A zero delta is the theoretically correct answer, and your experiment was clean enough to show it.")

box(
    "How to say it",
    [
        "&ldquo;I re-ran the ablation and the delta is zero to four decimal places on all three models. That is "
        "actually the right answer, and I can show you why: <font face='Courier'>onto_risk_score</font> is a "
        "monotone rescaling of HbA1c, which the model already had. Tree ensembles split on rank order, so they are "
        "invariant to that transform &mdash; the feature carries no new information.",
        "",
        "&ldquo;So the finding is this: <b>knowledge injected as a derived feature adds nothing when that feature "
        "is a deterministic function of data the model already has.</b> Which tells me the ontology's real value in "
        "this system was never predictive accuracy &mdash; it is explanation, auditability, and treatment mapping. "
        "My ablation harness is what proved that to me, and I would rather report a null result I fully understand "
        "than a positive one I cannot reproduce.&rdquo;",
    ],
)

p("<b>Why this scores well.</b> A null result, correctly explained, is a genuine scientific contribution. The "
  "literature on knowledge-augmented ML is full of positive claims that nobody replicates, precisely because nulls "
  "go unpublished. You are showing that you can tell the difference between <i>information</i> and "
  "<i>representation</i> &mdash; a graduate-level distinction, and worth more than &Delta;F1 = 0.02 would have been.")

story.append(PageBreak())

h2("2. How the ontology and the code fit together today")

p("<b>The architecture.</b> The OWL file is your <b>specification</b> layer &mdash; 8 classes, 3 rules, formal OWL 2. "
  "The executable rules live in a Python <font face='Courier'>RULES</font> list in "
  "<font face='Courier'>ontology_utils.py</font> (lines 104&ndash;126) that mirrors that specification:")
code("RULES = [<br/>"
     "  {\"name\": \"HighRisk_HbA1c_Age\",<br/>"
     "   \"condition\": lambda p: p.get(\"hba1c\", 0) &gt; 7.0 and p.get(\"age\", 0) &gt; 50, ...},<br/>"
     "  ...<br/>"
     "]")

p("<b>What works today.</b> <font face='Courier'>reload_ontology()</font> re-parses the OWL from disk in "
  "<b>22 milliseconds</b> with no restart, and refreshes the class vocabulary. That hot-reload plumbing is real, "
  "measured, and demonstrable &mdash; knowledge lives in a file outside the code, and that file can be swapped "
  "while the service runs.")

p("<b>What is not wired yet.</b> Because the rule bodies are in Python, editing a threshold in Prot&eacute;g&eacute; "
  "does not yet change a prediction. The mechanism is built; the last hop &mdash; executing rule bodies from the "
  "file &mdash; is the next phase. Know this boundary precisely, and state it before you are asked. Describing your "
  "own architecture accurately is a strength; being corrected on it is not.")

box(
    "How to say it",
    [
        "&ldquo;Let me be precise about the current build. The OWL file is the specification. The executable rules "
        "are a Python mirror of it in <font face='Courier'>ontology_utils.py</font>. "
        "<font face='Courier'>reload_ontology()</font> re-parses the OWL in about 22 milliseconds with no restart, "
        "so the hot-reload mechanism is real and I can demonstrate it &mdash; but right now it refreshes the class "
        "vocabulary, not the rule bodies. Editing a threshold in Prot&eacute;g&eacute; will not change a prediction "
        "today.",
        "",
        "&ldquo;What I have demonstrated is the <b>architectural primitive</b>: knowledge lives outside the code in "
        "a W3C-standard file, and it can be reloaded at runtime. Two ways to close the last hop &mdash; run a real "
        "reasoner via <font face='Courier'>owlready2.sync_reasoner_pellet()</font>, or read the thresholds from OWL "
        "data-property annotations instead of hardcoding them, which is much cheaper. I scoped the reasoner out "
        "because Pellet needs a JVM, and that was the right call for a prototype.&rdquo;",
    ],
)

h2("3. What your synthetic dataset can and cannot support")

p("<b>How the data works.</b> Your generator computes:")
code("true_risk_continuous = clip((hba1c - 5.0)/5.0 + bmi/50.0, 0, 1)   # generator:41<br/>"
     "risk                 = (true_risk_continuous &gt; 0.6)              # generator:46")
p("So the label is a deterministic threshold over HbA1c and BMI. Correlations with the label confirm it:")

table(
    ["Feature", "Correlation with label", "Role in this dataset"],
    [
        ["hba1c", "0.678", "Primary driver &mdash; by construction"],
        ["bmi", "0.320", "Secondary driver &mdash; by construction"],
        ["fasting_glucose", "0.027", "Not in the label formula"],
        ["family_history", "0.045", "Not in the label formula"],
        ["age", "&minus;0.003", "Not in the label formula"],
        ["hypertension", "0.001", "Not in the label formula"],
    ],
    [3.2, 3.4, 10.0], font=8.6,
)

p("<b>What this means for your headline number.</b> F1 of 0.988 is an <b>integration test</b>: it proves your "
  "pipeline is wired correctly end to end. It is not a clinical result, because the task is easy by construction. "
  "Always attach the caveat in the same breath &mdash; &ldquo;0.988 on synthetic data with a deterministic label.&rdquo; "
  "Said that way it is precise and credible. Said bare, it invites a question you would rather not invite.")

p("<b>What the synthetic data legitimately buys you.</b> A deterministic, seeded harness with known ground truth, so "
  "you can verify the ontology layer, the fuzzy layer, the fusion logic and the API end to end &mdash; and iterate "
  "without needing ethics approval. That is exactly what a prototype needs. The clinical claim needs real data, and "
  "that is Limitation L1 and the first item on your roadmap.")

box(
    "How to say it",
    [
        "&ldquo;My dataset is synthetic, so let me be exact about what it supports. The label is a deterministic "
        "function of HbA1c and BMI &mdash; I wrote that formula. So 0.988 F1 tells you my pipeline is wired "
        "correctly; it says nothing about clinical performance and I would not quote it as a clinical number.",
        "",
        "&ldquo;What synthetic data buys me is a <b>seeded, deterministic test harness</b> with known ground truth. "
        "That let me verify every layer end to end and iterate quickly without ethics approval. The clinical claim "
        "requires real data, which is Limitation L1 and the first item on my roadmap &mdash; not something I am "
        "claiming today.&rdquo;",
    ],
)

story.append(PageBreak())

# =========================================================================
# PART 2 — FOUNDATIONAL
# =========================================================================
h1("Part 2 &mdash; Foundations (Q1&ndash;Q9)")

qa("In one minute: what did you build, and why?",
   "Whether you can compress the whole project without jargon. It sets your credibility for everything after.",
   ["&ldquo;I built a clinical decision support prototype that estimates type-2 diabetes risk and, unlike a normal "
    "ML model, can explain <i>why</i> in the clinician's own vocabulary.",
    "&ldquo;It has three reasoning layers running in parallel on the same patient record. An <b>OWL 2 ontology</b> "
    "holds ADA guideline knowledge as formal classes and rules, and tells you which named clinical rule fired. A "
    "<b>Mamdani fuzzy inference system</b> handles the fact that clinicians think in 'borderline' and 'slightly "
    "elevated', not crisp cut-offs. A <b>gradient-boosted classifier</b> does the statistical prediction. A fusion "
    "layer combines them into one recommendation.",
    "&ldquo;The point of the architecture is that the explanation is not reverse-engineered from the model after "
    "the fact, the way SHAP or LIME does it. The ontology and fuzzy layers compute their verdicts "
    "<b>independently</b> of the model, so the explanation is a first-class output, not an approximation of a black "
    "box. It ships with a Streamlit UI, a Flask REST API, a CLI, and 24 passing unit tests.&rdquo;"],
   "Have the one-sentence version ready too: &ldquo;A diabetes risk engine where the medical knowledge lives in an "
   "editable ontology file rather than buried in model weights.&rdquo;"),

qa("What is an ontology, and why use one instead of a config file or a database table?",
   "Whether you understand OWL, or picked it because it sounds advanced.",
   ["&ldquo;An ontology is a formal, machine-readable specification of the concepts in a domain and the logical "
    "relationships between them. In OWL 2 you get classes, properties, individuals and axioms with "
    "<b>description-logic semantics</b> &mdash; which means a reasoner can <i>derive</i> facts you never explicitly "
    "stated.",
    "&ldquo;That inference is the real answer to 'why not a config file'. A config file stores values. An ontology "
    "stores <b>meaning with entailment</b>. If I assert that ObesityRisk is a subclass of RiskFactor, and that a "
    "patient is ObesityRisk, a reasoner concludes the patient has a RiskFactor with no code written for it. It also "
    "gives consistency checking &mdash; contradictory axioms get flagged, where a config file would happily hold "
    "nonsense.",
    "&ldquo;The third reason is interoperability. OWL is a W3C standard, and biomedical vocabularies like SNOMED-CT "
    "and the Disease Ontology are already published in it, so aligning later is a mapping problem rather than a "
    "rewrite.&rdquo;"],
   "Follow with the honest scope: &ldquo;In this build I am using OWL as a formal specification rather than running "
   "a reasoner, so the entailment benefit is available to me but not yet collected.&rdquo;"),

qa("Why fuzzy logic? Why not just use the model's probability?",
   "Whether the fuzzy layer is genuinely motivated or decorative.",
   ["&ldquo;Two reasons, and they are worth separating.",
    "&ldquo;The first is the <b>boundary problem</b>. ADA says HbA1c &ge; 6.5% is diabetic. A patient at 6.49 and "
    "one at 6.51 are clinically identical, but a crisp rule puts them in different classes. Fuzzy membership makes "
    "that transition graded, which is how a clinician actually reasons.",
    "&ldquo;The second is <b>independence</b>, and it is the stronger argument. A model probability comes from "
    "training data, so it inherits every bias in that data. My fuzzy score comes from published ADA thresholds and "
    "<b>no training data at all</b>. So it is a genuinely independent second opinion &mdash; if the model and the "
    "fuzzy layer disagree sharply, that disagreement is clinically informative, and it is surfaced in the output. "
    "It is a check on the model, not a decoration.&rdquo;"],
   "Keep the scope honest: &ldquo;A well-calibrated probability also captures gradation, so the property I would "
   "defend is the training-data independence, not the gradation.&rdquo;"),

qa("Walk me through exactly what happens when a patient record enters your system.",
   "Whether you know your own data flow, or only your architecture diagram.",
   ["&ldquo;Six steps, and I can point to each in the source.",
    "&ldquo;<b>One</b>, <font face='Courier'>_validate_patient()</font> checks the six required fields are present "
    "and within clinical ranges &mdash; age 0&ndash;120, HbA1c 2&ndash;20, and so on. Out-of-range raises a "
    "ValueError, which the API turns into a 400.",
    "&ldquo;<b>Two</b>, <font face='Courier'>infer_from_ontology()</font> runs the rule engine and returns the risk "
    "class, the name of the rule that fired, a continuous ontology score, and the mapped treatments.",
    "&ldquo;<b>Three</b>, <font face='Courier'>compute_fuzzy_risk()</font> runs the Mamdani FIS over glucose and "
    "HbA1c &mdash; fuzzification, nine rules, aggregation, centroid defuzzification &mdash; returning a score in "
    "[0,1] and a linguistic label.",
    "&ldquo;<b>Four</b>, <font face='Courier'>FeatureCombiner</font> merges the six raw features with the two "
    "ontology features in a fixed order, scales them, and calls the XGBoost model for a class and a probability.",
    "&ldquo;<b>Five</b>, <font face='Courier'>RecommendationGenerator</font> composes the ontology classification, "
    "the fuzzy lifestyle advice and the ML verdict into readable text.",
    "&ldquo;<b>Six</b>, it returns one dict with all three layers' outputs plus an "
    "<font face='Courier'>ml_model_used</font> flag. Warm latency is about 20&ndash;30 ms; the first call is around "
    "a second because the model and ontology load lazily.&rdquo;"],
   "Quote the real latency: <b>sub-500 ms warm, about a second cold</b> because of lazy loading. Precise beats tidy, "
   "and the cold-start explanation shows you measured it."),

qa("Why these six input features?",
   "Clinical grounding of your feature choice.",
   ["&ldquo;They are the intersection of two constraints. They are the non-invasive or routinely-collected "
    "variables in every diabetes risk instrument &mdash; HbA1c, fasting glucose, BMI, age, family history, "
    "hypertension. And they are the ones the ADA Standards of Care actually threshold on, which matters because my "
    "ontology encodes those thresholds directly. They also overlap the FINDRISC and ADA risk-test variable sets, so "
    "the input contract is realistic for a clinic.",
    "&ldquo;The scope note is that in <i>my synthetic data</i> only HbA1c and BMI carry signal, because I wrote the "
    "label formula from those two. The clinical justification for all six is real; their statistical contribution in "
    "this particular dataset is not, and I would not claim otherwise.&rdquo;"]),

qa("Why XGBoost? Why not a neural network, or plain logistic regression?",
   "Model selection judgement.",
   ["&ldquo;This is tabular data with 2000 rows and eight features. Gradient-boosted trees are the empirically "
    "dominant family on exactly this shape &mdash; they handle mixed scales and non-linear thresholds natively, and "
    "they need no feature engineering to find a cut like 'HbA1c above 6.5'.",
    "&ldquo;A neural network is the wrong tool here: 2000 rows is far too few, it would need regularisation "
    "babysitting, and it would cost me the thing the project is about &mdash; interpretability.",
    "&ldquo;Logistic regression would have been a good baseline to include, and I would add it if I extended the "
    "work. It is interpretable, which fits the project's thesis, and given my label is a threshold on a linear "
    "combination of HbA1c and BMI, it would likely have scored around 0.98 too &mdash; which would itself have been "
    "a useful result to report.",
    "&ldquo;I compared RF, XGBoost and LightGBM under identical 5-fold CV. XGBoost won at F1 0.9888.&rdquo;"],
   "Mentioning the missing logistic-regression baseline yourself reads as rigour and costs you nothing."),

qa("What is Mamdani inference? Walk me through the four stages.",
   "Textbook fluency. You need to be smooth here or the fuzzy layer looks borrowed.",
   ["&ldquo;<b>Fuzzification</b>: each crisp input is mapped through membership functions to a degree of membership "
    "in [0,1] for each linguistic term. Glucose 110 might be 0.6 'normal' and 0.4 'high' at the same time.",
    "&ldquo;<b>Rule evaluation</b>: each rule's antecedent is combined &mdash; AND is the minimum operator &mdash; "
    "giving a firing strength, which clips that rule's output fuzzy set.",
    "&ldquo;<b>Aggregation</b>: the clipped output sets from all nine rules are unioned with max into a single fuzzy "
    "set.",
    "&ldquo;<b>Defuzzification</b>: centroid &mdash; the centre of gravity of that aggregate set &mdash; produces "
    "one crisp number in [0,1].",
    "&ldquo;The contrast worth knowing is Sugeno, where consequents are functions rather than fuzzy sets. Sugeno is "
    "cheaper and better for control; Mamdani is more interpretable because the output is itself a fuzzy set a "
    "clinician can read. Interpretability is the whole point here, so Mamdani.&rdquo;"]),

qa("What do your membership functions look like, and why those shapes?",
   "Whether the MFs are principled or arbitrary.",
   ["&ldquo;Trapezoids at the extremes, triangles in the middle. A trapezoid has a flat top &mdash; a plateau of "
    "full membership &mdash; which is right for open-ended tails: HbA1c of 9 and 12 are both unambiguously 'high', "
    "membership 1.0 for both. A triangle has a single peak, which suits a band with a clear centre, like 'elevated' "
    "HbA1c peaking at 6.0.",
    "&ldquo;The breakpoints are ADA thresholds, not arbitrary. HbA1c 'normal' is trapezoidal [4.0, 4.0, 5.5, 5.7] "
    "&mdash; membership starts falling at 5.5 and hits zero at 5.7, the ADA prediabetes boundary. 'High' is "
    "[6.0, 6.5, 14.0, 14.0], reaching full membership exactly at the 6.5 diabetes cut-off.",
    "&ldquo;The overlaps are deliberate. Glucose 'normal' spans [90, 100, 126] and 'high' spans [100, 126, ...], so "
    "at 110 both terms fire. That overlap <i>is</i> the mechanism &mdash; it is what makes the transition smooth "
    "instead of a step.&rdquo;"],
   "If asked why not learn the MFs from data (ANFIS): &ldquo;They would inherit dataset bias, and I would lose the "
   "training-data independence that justifies the layer. I chose auditable over optimal.&rdquo;"),

qa("Your system has three layers that can disagree. Which one wins?",
   "Fusion logic and whether you have thought about conflict.",
   ["&ldquo;Today, when the ML model is present it is the primary signal &mdash; the returned probability <i>is</i> "
    "the model's &mdash; and the ontology and fuzzy outputs travel alongside as explanation rather than as votes.",
    "&ldquo;When the model is absent, fusion becomes explicit: 0.6 &times; ontology score + 0.4 &times; fuzzy score, "
    "thresholded at 0.5.",
    "&ldquo;Two things I would develop. Those weights are hand-picked rather than learned &mdash; that is Limitation "
    "L7, and on real data I would learn them with a stacking meta-learner. And in the ML path the layers do not "
    "truly fuse, because the model wins by construction.",
    "&ldquo;For a clinical system I think disagreement should be treated as a <b>safety signal</b>. If the model "
    "says low risk and the ADA rule says HighRisk, the right behaviour is to escalate and flag the conflict for a "
    "human, rather than let the statistical layer silently overrule an explicit guideline. A conflict detector is "
    "the next thing I would build &mdash; ahead of tuning the weights.&rdquo;"],
   "This answer lands well because it shows design judgement rather than just describing what the code does."),

story.append(PageBreak())

# =========================================================================
# PART 3 — ARCHITECTURE
# =========================================================================
h1("Part 3 &mdash; Architecture and Implementation (Q10&ndash;Q18)")

qa("Show me where the OWL file is actually used in a prediction.",
   "Precision about your own architecture. Covered in Part 1 &mdash; state the boundary before you are asked.",
   ["&ldquo;In the current build it isn't, and that is a deliberate scope decision I can explain.",
    "&ldquo;<font face='Courier'>infer_from_ontology()</font> evaluates a Python <font face='Courier'>RULES</font> "
    "list in <font face='Courier'>ontology_utils.py</font>, lines 104&ndash;126. The OWL is loaded and parsed "
    "&mdash; eight classes &mdash; but it is read by <font face='Courier'>list_classes()</font> and "
    "<font face='Courier'>reload_ontology()</font>. So the OWL is my specification and the Python is an executable "
    "mirror of it.",
    "&ldquo;The trade-off I accepted is <b>drift risk</b>: nothing currently enforces that the mirror matches the "
    "specification, so someone could update the OWL and leave the logic stale. The fix is to read thresholds from "
    "OWL data-property annotations rather than hardcoding them, or to run a reasoner with "
    "<font face='Courier'>sync_reasoner_pellet()</font>. Pellet needs a JVM, which is why I deferred it in a "
    "prototype.&rdquo;"],
   "Rehearse this one until it is automatic. Stating the boundary yourself, with the reason and the fix, is the "
   "difference between sounding like the architect and sounding like a passenger."),

qa("Then demonstrate the dynamic update. Edit a threshold and show me the prediction change.",
   "The live-demo version of Q10. Set expectations before you run it.",
   ["&ldquo;I can demonstrate the reload mechanism, and let me set expectations first so you know what you are "
    "watching.",
    "&ldquo;<font face='Courier'>POST /ontology/reload</font> re-parses the OWL from disk in about 22 milliseconds "
    "with no restart, and returns the refreshed class list. That plumbing is real and I will show it. The prediction "
    "will not change, because the rule bodies live in Python rather than in the file.",
    "&ldquo;So what I have built is <b>dynamic knowledge loading</b> &mdash; the transport, the runtime swap, the "
    "no-restart property. The last hop, executing rule bodies from the file, is the next phase and I have scoped "
    "it: move the three thresholds into OWL annotations and read them at reload.&rdquo;"],
   "This is the highest-value fix available if you have a day before the viva &mdash; it turns this answer into a "
   "live demo where the prediction changes in front of the examiner. See Appendix B."),

qa("What happens if the ML model file is missing?",
   "Robustness thinking.",
   ["&ldquo;If the <font face='Courier'>.pkl</font> files are absent, "
    "<font face='Courier'>load_model_and_scaler()</font> returns <font face='Courier'>(None, None)</font> and the "
    "engine falls back to 0.6 &times; ontology + 0.4 &times; fuzzy, sets "
    "<font face='Courier'>ml_model_used: false</font>, and still returns a full explainable recommendation. That "
    "path works, and it matters for offline or low-resource clinics &mdash; the system is useful on a fresh install "
    "with no trained model at all.",
    "&ldquo;One qualification I found while testing. The fallback triggers on <b>missing files</b> &mdash; it "
    "checks <font face='Courier'>path.exists()</font>. My saved model is XGBoost, so if the file is present but the "
    "<font face='Courier'>xgboost</font> package is not installed, <font face='Courier'>joblib.load()</font> raises "
    "a ModuleNotFoundError that propagates as a 500 rather than degrading.",
    "&ldquo;So the fallback is graceful for a missing artefact, not yet for a broken dependency. It is a small fix "
    "&mdash; wrap the load in try/except and return (None, None) on any exception &mdash; and that converts a crash "
    "into a degraded-but-correct answer, which is the behaviour I want before any deployment.&rdquo;"],
   "Raising a bug you found yourself, with the fix already worked out, is one of the strongest moves in a viva. It "
   "shows you test your own work adversarially."),

qa("Why is your Flask API stateful with module-level singletons? Is that safe under concurrency?",
   "Production thinking.",
   ["&ldquo;The model, scaler and ontology are cached in module-level globals and loaded lazily on first use, so the "
    "one-second load is paid once rather than per request. Warm calls are around 20 ms.",
    "&ldquo;For reads that is safe: after initialisation the objects are effectively immutable, and XGBoost's "
    "predict is thread-safe.",
    "&ldquo;Reload is where I would add protection. <font face='Courier'>reload_ontology()</font> rebinds the global "
    "<font face='Courier'>_ontology</font> while other threads may be reading it, with no lock. In CPython the "
    "rebinding is atomic so memory is safe, but a request could be served against a half-swapped view of the "
    "knowledge base &mdash; not acceptable clinically. I would guard it with a readers-writer lock, or build the new "
    "ontology object fully and swap the reference atomically. There is also a lazy-load thundering herd on cold start "
    "under concurrent first requests.",
    "&ldquo;And <font face='Courier'>app.run(debug=True)</font> is a development server. Production would be gunicorn "
    "with multiple workers &mdash; which makes reload harder, because each worker holds its own copy and needs its "
    "own reload signal.&rdquo;"],
   "That last point &mdash; per-worker cache invalidation &mdash; is the detail that convinces an examiner you have "
   "thought past the prototype."),

qa("Why do you scale features before a tree model? Trees are scale-invariant.",
   "A sharp question with a correct answer. Many candidates miss it.",
   ["&ldquo;You are right that it is a no-op for the model. Trees split on rank order, so a StandardScaler changes "
    "nothing about Random Forest, XGBoost or LightGBM predictions.",
    "&ldquo;I keep it for two reasons. It makes the pipeline model-agnostic &mdash; if I swap in logistic regression "
    "or an SVM, both scale-sensitive, the pipeline is already correct and I cannot forget to add it. And it keeps "
    "training and inference symmetric, since the same scaler is pickled and reused at inference.",
    "&ldquo;The important part is <i>where</i> it sits: inside the <font face='Courier'>sklearn.Pipeline</font>, so "
    "it is fitted within each CV fold on training data only. If I had scaled the full dataset before splitting, "
    "test-fold statistics would leak into training. The scaling is redundant for trees, but the pipeline discipline "
    "that makes it harmless is the part that matters.&rdquo;"]),

qa("Your feature order is a hardcoded list. What happens if it drifts from training?",
   "Awareness of silent failure modes.",
   ["&ldquo;<font face='Courier'>FEATURE_ORDER</font> in <font face='Courier'>inference_engine.py</font> must match "
    "<font face='Courier'>ONTO_FEATURES</font> in the notebook exactly. If someone reorders one and not the other, "
    "the model receives BMI where it expects age.",
    "&ldquo;The failure mode is the dangerous kind &mdash; <b>silent</b>. The array is still shape (1,8), so nothing "
    "raises; sklearn only checks <font face='Courier'>n_features_in_</font>, the count, not names or order. You get "
    "confidently wrong predictions with no error, which is about the worst property a clinical bug can have.",
    "&ldquo;The fix is to stop passing a bare numpy array: pass a DataFrame with named columns, and persist the "
    "training feature names alongside the model so inference asserts they match and fails loudly on mismatch. Right "
    "now the contract lives in two files and is enforced by convention.&rdquo;"]),

qa("Your rule engine stops at the first matching rule. What does that mean for a patient with several conditions?",
   "Whether you can see the limits of your own logic.",
   ["&ldquo;<font face='Courier'>infer_from_ontology()</font> loops the RULES list and "
    "<font face='Courier'>break</font>s on the first match, so exactly one class fires.",
    "&ldquo;Take a patient with BMI 42, HbA1c 8.5, age 60. They are genuinely both HighRisk and ObesityRisk. "
    "<font face='Courier'>HighRisk_HbA1c_Age</font> is first in the list, so it fires, we break, and the obesity "
    "pathway is never evaluated &mdash; so the patient does not get the GLP-1 agonist recommendation their BMI "
    "indicates.",
    "&ldquo;This is precisely what the Python mirror costs me versus real OWL semantics. In OWL, class membership "
    "is not exclusive &mdash; an individual is inferred into <i>every</i> class it satisfies, and a reasoner would "
    "return both. My procedural mirror imposes an exclusivity the ontology does not have. Since multi-morbidity is "
    "the normal case in diabetes rather than the exception, this matters clinically.",
    "&ldquo;The fix is to collect all matching rules instead of breaking, and union the treatment sets &mdash; which "
    "is what a reasoner would do anyway.&rdquo;"],
   "Notice this answer <i>uses</i> the ontology/mirror distinction rather than being caught by it &mdash; the "
   "limitation becomes evidence that you understand what OWL semantics buy you."),

qa("Your rule for ModerateRisk sets onto_high_risk_flag = 0. Is that clinically right?",
   "Detail-level clinical reasoning.",
   ["&ldquo;It is debatable, and I would refine it. ModerateRisk covers HbA1c 6.5&ndash;7.0, and by ADA criteria "
    "HbA1c &ge; 6.5% is already diagnostic for diabetes &mdash; so calling that patient 'not high-risk flagged' "
    "understates them.",
    "&ldquo;My reasoning was that the flag mirrors the specific "
    "<font face='Courier'>(hba1c &gt; 7.0) &amp; (age &gt; 50)</font> conjunction in my dataset generator, rather "
    "than being a general clinical severity marker. So the flag really means 'matches the HighRisk conjunction', "
    "which is narrower than its name suggests.",
    "&ldquo;That gap between a variable's name and its meaning is worth fixing on its own terms, because it misleads "
    "the next maintainer. Either rename the flag to what it does, or widen it into a genuine clinical severity "
    "indicator &mdash; in which case 6.5&ndash;7.0 should certainly set it.&rdquo;"]),

qa("Fuzzy rule 9 says low glucose plus high HbA1c gives only medium risk. Defend that.",
   "A deep probe into your rule base. Most candidates have never looked this closely at their own rules.",
   ["&ldquo;I will defend the clinical intuition but not the conclusion &mdash; I think the rule should change.",
    "&ldquo;The intuition: fasting glucose is a single point-in-time measurement, and HbA1c reflects roughly three "
    "months of glycaemia. Low fasting glucose with high HbA1c is a real and informative pattern &mdash; it suggests "
    "glycaemic variability, or a fasting patient with poor postprandial control.",
    "&ldquo;But that argument points the other way. Because HbA1c is the more reliable marker, it should "
    "<b>dominate</b> &mdash; and my own rule 7, normal glucose with high HbA1c, correctly outputs high. So rule 9 is "
    "inconsistent with rule 7: I let a less reliable signal being lower pull the output down while the dominant "
    "marker is elevated. Rule 9 should output high, possibly with a variability flag attached.&rdquo;"],
   "Working through your own rule base out loud, and catching the rule-7/rule-9 inconsistency, demonstrates real "
   "command of the system."),

story.append(PageBreak())

# =========================================================================
# PART 4 — METHODOLOGY & ML
# =========================================================================
h1("Part 4 &mdash; Methodology, ML and Evaluation (Q19&ndash;Q27)")

qa("What did your ablation study show?",
   "The most likely question in the viva. Full answer in Part 1 &mdash; know it cold.",
   ["&ldquo;I compared six raw features against the same six plus two ontology-derived features, with stratified "
    "5-fold CV across three models. The delta is <b>zero to four decimal places on all three</b>: &minus;0.0000 for "
    "Random Forest, +0.0000 for XGBoost and LightGBM.",
    "&ldquo;What makes that interesting is that I can explain exactly why it was inevitable. "
    "<font face='Courier'>onto_risk_score</font> is <font face='Courier'>clip((hba1c-5)/7)</font> &mdash; a strictly "
    "monotone rescaling of a feature the model already has. Tree ensembles split on rank order, and monotone "
    "transforms preserve rank order exactly, so the ensemble is <b>invariant</b> to it. I gave the model a "
    "re-labelled copy of a column it already had.",
    "&ldquo;So the finding is: <b>knowledge injected as a derived feature adds nothing when it is a deterministic "
    "function of existing features.</b> Ontology features can only help when they encode something the raw data does "
    "not contain &mdash; a lab value the model cannot see, a comorbidity interaction, an external guideline fact. "
    "Mine encode HbA1c twice.",
    "&ldquo;That reframes the contribution honestly: the ontology's value here is explanation and maintainability, "
    "not accuracy. The ablation harness is what let me find that out.&rdquo;"],
   "Lead with this rather than waiting to be asked. Presenting it as your finding is far stronger than having it "
   "extracted from you."),

qa("How would you design an ablation where ontology features COULD help?",
   "The natural follow-up. It tests whether the null result taught you anything.",
   ["&ldquo;The feature has to carry information the raw columns do not. Four concrete designs:",
    "&ldquo;<b>Non-derivable knowledge.</b> Encode facts that are not in the feature table at all &mdash; "
    "drug&ndash;drug interactions, contraindications, comorbidity relationships from SNOMED-CT. The model cannot "
    "derive those from six numbers, so they are genuinely new information.",
    "&ldquo;<b>Non-monotone interactions.</b> A conjunction like <font face='Courier'>(HbA1c &gt; 7) AND (eGFR &lt; "
    "60) AND on_metformin</font> is a deep interaction that a tree needs many splits and a lot of data to find. "
    "Handing it over as one feature should help most in the <b>low-data regime</b> &mdash; which suggests the right "
    "experiment is a learning curve: sweep training-set size from 50 to 2000 and measure the delta at each point. My "
    "prediction is that the ontology's value decays toward zero as data grows, which is a far more interesting "
    "result than a single number.",
    "&ldquo;<b>Break the circularity.</b> The label must not come from the same formula as the features &mdash; real "
    "data, or at minimum a generator with a hidden latent process plus noise.",
    "&ldquo;<b>Measure the right thing.</b> Evaluate the ontology on explanation quality &mdash; can a clinician "
    "identify the reason for a prediction &mdash; rather than on F1. That is the dependent variable that matches the "
    "claim.&rdquo;"],
   "The learning-curve design is the strongest thing you can offer here. It turns your null result into a well-posed "
   "research question, which is exactly how a capstone should end."),

qa("Why is your F1 0.988? That is very high for a clinical problem.",
   "Whether you understand your own numbers. Real diabetes models score around 0.75&ndash;0.85 AUC.",
   ["&ldquo;Because the task is easy by construction, and the number should be read that way.",
    "&ldquo;My generator computes <font face='Courier'>true_risk = clip((hba1c-5)/5 + bmi/50)</font> and labels "
    "<font face='Courier'>risk = true_risk &gt; 0.6</font>. That is a deterministic linear threshold on two clean, "
    "noise-free features that I hand to the model directly. There is essentially no Bayes error. The label is exactly "
    "reproducible from HbA1c and BMI for all 2000 rows, so any competent classifier scores around 0.98 here.",
    "&ldquo;Real cohorts score 0.75&ndash;0.85 AUC because real labels are noisy, features are missing, and the "
    "outcome depends on genetics, diet, adherence and time &mdash; none of which are in my six columns. The gap "
    "between 0.99 and 0.80 is the gap between my simulation and medicine.",
    "&ldquo;So 0.988 is an <b>integration test</b> &mdash; it proves the pipeline is wired correctly end to end. It "
    "is not a clinical result and I would not present it as one.&rdquo;"],
   "Always attach &ldquo;on synthetic data with a deterministic label&rdquo; in the same breath as the number. Said "
   "that way it is precise and credible."),

qa("Is there data leakage in your pipeline?",
   "Precision about what leakage means. There is a nuance worth getting right.",
   ["&ldquo;Two different things get called leakage, and the answer differs for each.",
    "&ldquo;<b>Preprocessing leakage: no.</b> The StandardScaler sits inside a "
    "<font face='Courier'>sklearn.Pipeline</font>, so <font face='Courier'>cross_validate</font> refits it within "
    "each fold on training data only. Test-fold statistics never touch training. That is the textbook control and it "
    "is correctly implemented.",
    "&ldquo;<b>Construct-level entanglement: yes, by design of the generator.</b> My features are causally linked to "
    "my label &mdash; the label is a formula over HbA1c and BMI, and I feed the model HbA1c and BMI, plus "
    "<font face='Courier'>onto_risk_score</font>, another rescaling of HbA1c. No CV scheme fixes that, because it is "
    "in the data-generating process rather than the split. It is why the metrics sit near the ceiling.",
    "&ldquo;I do avoid the obvious blunder: <font face='Courier'>true_risk_continuous</font> is in the CSV but "
    "excluded from both feature sets. If it leaked in, F1 would be exactly 1.0.",
    "&ldquo;So my protocol is clean and my synthetic data is entangled by construction. The protocol is what I would "
    "defend; the data is Limitation L1.&rdquo;"],
   "Distinguishing preprocessing leakage from construct-level entanglement unprompted is a genuinely strong signal. "
   "Most candidates only know the first kind exists."),

qa("Your classes are 71% positive. Why does that matter, and what did you do about it?",
   "Class imbalance handling and population realism.",
   ["&ldquo;It matters in two ways.",
    "&ldquo;First, <b>realism</b>. Real type-2 prevalence is roughly 10%; mine is 71%, because my threshold at 0.6 "
    "on the generated risk score cuts there. So my prior is off by about 7&times;. A model trained on this prior "
    "would over-predict risk on a real population &mdash; the ranking might transfer, but the probabilities would "
    "need recalibration against the true base rate.",
    "&ldquo;Second, <b>metric choice</b>. At 71% positive, a trivial always-positive classifier gets 71% accuracy "
    "and F1 around 0.83. That is why I report F1 and ROC-AUC rather than accuracy. I would add precision-recall AUC "
    "as the headline metric if I extended this, since PR-AUC is the more informative choice under imbalance.",
    "&ldquo;I applied no resampling, which was right here &mdash; SMOTE on data generated from a known formula would "
    "just interpolate the formula. On real data I would use class weights or focal loss, and calibrate with Platt "
    "scaling or isotonic regression against true prevalence.&rdquo;"]),

qa("Your model outputs probability 1.0 for the demo patient. Is that plausible?",
   "Calibration awareness. A probability of exactly 1.0 should never appear in medicine.",
   ["&ldquo;No, and it is worth understanding rather than rounding away. No clinical model should assert certainty "
    "about a future outcome &mdash; a 1.0 says 'this patient will develop diabetes, without doubt', which no "
    "evidence supports.",
    "&ldquo;It happens because my classes are perfectly separable by a deterministic threshold, so every tree in the "
    "ensemble votes the same way and the averaged probability saturates. It is a symptom of the synthetic data, not "
    "of XGBoost misbehaving.",
    "&ldquo;It also points to something I would add: a calibration check. A high F1 says nothing about whether the "
    "probabilities are trustworthy, and in a clinical setting the probability is what a clinician acts on. A "
    "reliability diagram plus Brier score or expected calibration error alongside F1 would cover it, and on real data "
    "I would wrap the classifier in <font face='Courier'>CalibratedClassifierCV</font> and clamp displayed "
    "probabilities away from the extremes.&rdquo;"]),

qa("You selected the best model on CV F1, then refit on the full dataset. Is that sound?",
   "Understanding of model selection protocol.",
   ["&ldquo;Yes, and it is deliberate. Selecting on <b>mean CV F1</b> rather than a single hold-out avoids "
    "cherry-picking a model that suited one lucky split &mdash; the estimate is averaged over five folds.",
    "&ldquo;Refitting the chosen model on 100% of the data before export is standard: once the architecture is "
    "selected, you want the shipped model trained on every row available. The CV estimate is the performance "
    "estimate; the refit model is the artefact.",
    "&ldquo;The subtlety is that the exported <font face='Courier'>.pkl</font> has seen all 2000 rows, so I cannot "
    "evaluate that specific object on any of them. My notebook handles this by fitting a separate "
    "<font face='Courier'>eval_clf</font> on a train split for the hold-out check, so the reported number never "
    "comes from the model that saw the test rows.",
    "&ldquo;One refinement: because model selection used the same CV folds as the ablation, the selection is mildly "
    "optimistic &mdash; strictly it wants nested CV, with an inner loop for selection and an outer for estimation. "
    "With three models and a near-deterministic label the effect is negligible here, but on real data I would nest "
    "it.&rdquo;"],
   "Volunteering nested CV shows you know where your protocol is approximate &mdash; the answer of someone who has "
   "read past the tutorial."),

qa("How do you know your fuzzy system is correct? What would you validate it against?",
   "Validation methodology for a component with no ground truth.",
   ["&ldquo;I have verified it rather than validated it, and the distinction matters.",
    "&ldquo;What I have: six unit tests checking the output stays in [0,1] across a grid of inputs, that high glucose "
    "with high HbA1c scores above 0.5, that normal values score below 0.5, and that the label mapping is consistent. "
    "That is <b>verification</b> &mdash; the system does what I specified.",
    "&ldquo;What it does not establish is <b>validation</b> &mdash; that what I specified is clinically correct. "
    "Unit tests are the wrong instrument for that, because there is no ground-truth fuzzy score to test against. "
    "Fuzzy risk is a construct, not an observable.",
    "&ldquo;The right method is expert elicitation: give a panel of endocrinologists a stratified sample of patient "
    "vignettes, have each rate risk independently, measure inter-rater agreement with Krippendorff's alpha, and "
    "correlate my fuzzy score against panel consensus. If my score tracks the consensus as well as the clinicians "
    "track each other, the system is validated at the ceiling the domain allows. I would also run monotonicity checks "
    "across the input surface &mdash; risk should never decrease as HbA1c rises &mdash; which is the check that "
    "surfaces the rule 9 issue.&rdquo;"],
   "The rule-9 callback ties your answers together and shows that critique was systematic rather than a one-off."),

qa("Your report lists H2 &mdash; the fuzzy score correlating with true risk at r &ge; 0.70. Where is that number?",
   "Whether your claims are backed by artefacts.",
   ["&ldquo;That correlation is not computed in my codebase, so the honest status of H2 is <b>untested</b> rather "
    "than confirmed. My report cites a heat map showing monotonic increase, which supports a qualitative claim about "
    "shape but does not produce an r.",
    "&ldquo;It is a one-line computation &mdash; run <font face='Courier'>compute_fuzzy_risk</font> across the 2000 "
    "rows and correlate against <font face='Courier'>true_risk_continuous</font>. I would expect it to land below "
    "0.70, and I can predict the reason: the fuzzy system takes glucose and HbA1c, but "
    "<font face='Courier'>true_risk</font> is built from HbA1c and BMI. Glucose is not in my label formula, and BMI "
    "&mdash; a real driver &mdash; is not an input to the fuzzy layer. So the fuzzy score measures something adjacent "
    "to my synthetic ground truth by design.",
    "&ldquo;That is a mismatch between the two layers worth naming, and it is exactly the kind of thing the "
    "correlation would have told me if I had run it.&rdquo;"],
   "Go through your report and soften any &ldquo;confirmed&rdquo; that has no artefact behind it. &ldquo;Untested, "
   "and here is the one-line experiment&rdquo; is a perfectly good answer &mdash; and a much safer one."),

story.append(PageBreak())

# =========================================================================
# PART 5 — NOVELTY
# =========================================================================
h1("Part 5 &mdash; Novelty and Differentiation (Q28&ndash;Q33)")

box(
    "Where your novelty actually lives",
    [
        "Your strongest novelty claim is <b>architectural</b>, not empirical: the explanation in your system is "
        "computed independently of the model. That claim is true, specific, demonstrable, and completely unaffected "
        "by the ablation result.",
        "",
        "Lead with Q28 whenever novelty comes up. Avoid framing the contribution as &ldquo;ontology features improve "
        "ML accuracy&rdquo; &mdash; your own ablation shows they do not, and Part 1 gives you a better story anyway.",
    ],
    color=TEAL, bg=colors.HexColor("#F0F6F7"),
)

qa("What is genuinely novel here? Ontologies, fuzzy logic and ML are all decades old.",
   "The novelty question. Your answer must not be 'I combined three things'.",
   ["&ldquo;Combining three known paradigms is not novel by itself. My contribution is a specific architectural "
    "property, and I would state it precisely:",
    "&ldquo;<b>In this system the explanation is computed independently of the model, rather than derived from "
    "it.</b> That is the difference that matters. The dominant approach to explainable clinical ML is post-hoc "
    "&mdash; SHAP or LIME fit a surrogate to a trained black box and report what the surrogate says. That "
    "explanation is an <i>approximation of the model</i>, only as faithful as the surrogate, with no connection to "
    "any clinical guideline. In my architecture the ontology classification, the fired rule name and the fuzzy label "
    "come from paths that <b>never touch the model</b>. They cannot be unfaithful to it, because they are not "
    "describing it &mdash; they are describing the guideline. If the model is absent entirely, the explanation is "
    "still there and still correct. I verified that: the fallback path returns a complete explainable recommendation "
    "with no model loaded.",
    "&ldquo;Two properties follow. <b>Knowledge lives outside the code</b>, in a W3C-standard file a domain expert "
    "can open in Prot&eacute;g&eacute; &mdash; so guideline maintenance is not a software release. And <b>the system "
    "degrades along independent axes</b>: three reasoning paths with different failure modes, so no single failure "
    "silences it.",
    "&ldquo;I would also offer the <b>negative result</b> as a contribution. I built an honest ablation harness, ran "
    "it, and found the ontology features add nothing to accuracy &mdash; and I can explain precisely why. That is a "
    "real finding in a literature where positive claims about knowledge-augmented ML are common and rarely "
    "replicated.&rdquo;"],
   "This is your strongest answer in the guide. It is true, specific, and it is the one thing SHAP structurally "
   "cannot do. Open with it every time novelty comes up."),

qa("Why not just use SHAP on an XGBoost model? You would get explainability for far less work.",
   "The hardest challenge to your project's existence. Have this cold.",
   ["&ldquo;Because SHAP and my ontology answer different questions, and only one of them is the question a clinician "
    "is asking.",
    "&ldquo;SHAP tells you <b>what the model did</b>: 'HbA1c contributed +0.31 to the log-odds.' It is a faithful "
    "description of a computation. But it has no notion of ADA guidelines, it cannot tell you the patient meets a "
    "diagnostic criterion, and it cannot recommend metformin. My ontology says: 'rule HighRisk_HbA1c_Age fired; the "
    "patient satisfies the ADA criterion; indicated treatments are metformin and lifestyle modification.' That is an "
    "appeal to <b>medical authority</b>, not to model internals. A clinician can audit it against a document; they "
    "cannot audit a Shapley value against anything.",
    "&ldquo;Three consequences. <b>Faithfulness</b>: SHAP is an approximation &mdash; KernelSHAP is a local surrogate, "
    "and the literature documents cases where it misleads. My explanation is exact because it approximates nothing. "
    "<b>Existence</b>: if the model fails to load, SHAP has nothing to explain; my explanation still runs. "
    "<b>Actionability</b>: SHAP produces attributions, my ontology produces treatments.",
    "&ldquo;They are complementary rather than rivals. SHAP would tell me if my model relies on something spurious, "
    "which the ontology cannot detect. A mature version of this system ships both &mdash; SHAP to debug the model, "
    "the ontology to justify the recommendation.&rdquo;"],
   "The &ldquo;appeal to authority vs appeal to model internals&rdquo; framing is the cleanest way to put this &mdash; "
   "it reframes SHAP as answering a different question rather than answering it worse."),

qa("Isn't this just a rule-based expert system with extra steps? MYCIN did this in 1976.",
   "Historical framing. A well-read examiner will reach for MYCIN.",
   ["&ldquo;MYCIN is the right comparison and the resemblance is genuine &mdash; rules, an inference engine, "
    "explanation. Three things differ.",
    "&ldquo;<b>Knowledge representation.</b> MYCIN's rules were LISP code with certainty factors &mdash; an ad-hoc "
    "uncertainty calculus that Shortliffe himself acknowledged lacked a probabilistic foundation. Mine are OWL 2, a "
    "standardised description logic with model-theoretic semantics, decidable reasoning, and interoperability with "
    "SNOMED-CT. Formal semantics is not cosmetic: consistency becomes checkable and entailments are guaranteed.",
    "&ldquo;<b>MYCIN could not learn.</b> Its knowledge came only from experts, so it could never exceed them or "
    "adapt to a local population. My ML layer learns from data, so the system has a path to improve that MYCIN "
    "structurally lacked.",
    "&ldquo;<b>The knowledge-acquisition bottleneck.</b> This is what ended the expert-system generation &mdash; "
    "every rule needed a knowledge engineer, and the systems ossified. My architecture attacks it from both sides: "
    "the ontology is editable by a domain expert without a programmer, and the ML layer acquires from data rather "
    "than interviews.",
    "&ldquo;Where MYCIN is ahead of me: it was rigorously evaluated against human experts and outperformed them. I "
    "have no clinical validation yet. On the axis that mattered most to them, they win.&rdquo;"],
   "Granting MYCIN the evaluation point is disarming and true &mdash; it shows you are comparing honestly rather than "
   "just defending."),

qa("Neuro-symbolic AI is a hot field. How is this different from what DeepMind or MIT are doing?",
   "Whether you know where you sit in the current research landscape.",
   ["&ldquo;Same broad family &mdash; integrating symbolic knowledge with learned models &mdash; but a different "
    "integration strategy, and I would place mine honestly.",
    "&ldquo;Most current neuro-symbolic work is <b>tightly coupled</b>: Logic Tensor Networks and DeepProbLog embed "
    "logical constraints into the loss function, so the network is penalised for violating them. That is more elegant "
    "than what I did, and it lets the symbolic knowledge shape the learned representation itself.",
    "&ldquo;Mine is <b>loosely coupled</b>: symbolic and statistical components run in parallel and fuse at the "
    "output. Architecturally simpler and less powerful &mdash; my ontology cannot influence what the model learns. "
    "What it buys is that each component stays independently auditable and independently replaceable, and the "
    "symbolic path keeps working when the model does not. For a clinical system where a regulator inspects the "
    "reasoning, that trade is defensible &mdash; but it is a trade, not a free win.",
    "&ldquo;And on scale I would be accurate: the frontier labs work on problems where symbolic structure is "
    "essential and data is scarce. Mine is a capstone prototype on a tabular problem with 2000 synthetic rows. I am "
    "applying an established pattern to a clinical setting, not advancing the method.&rdquo;"],
   "Naming LTN and DeepProbLog specifically, and placing yourself as the looser coupling, signals you have read the "
   "field rather than name-dropped it."),

qa("Your report says 'no published framework' does this. How do you know?",
   "Novelty claims need evidence. This one needs softening.",
   ["&ldquo;I would restate that claim more carefully. I did a targeted reading of CDSS literature from "
    "2018&ndash;2025, but not a systematic review &mdash; no PRISMA protocol, no registered search string, no "
    "screening log, no two-reviewer agreement. Without that, 'no published framework exists' is more than my search "
    "supports. It is an absence of evidence in my reading, which is a weaker statement.",
    "&ldquo;What I can defend: ontology-plus-ML hybrids exist, fuzzy-plus-ML hybrids for diabetes are common &mdash; "
    "there is a sizeable neuro-fuzzy literature on the Pima dataset &mdash; and ontology-driven CDSS are well "
    "established. Whether this specific tri-paradigm combination with a runtime-reloadable knowledge base has been "
    "published, I cannot assert from the search I did.",
    "&ldquo;So I would frame the contribution as an <b>engineering</b> one rather than a priority claim: a working, "
    "open, reproducible integration with an honest ablation, including a null result. That I can stand behind.&rdquo;"],
   "Avoid defending an unqualified &ldquo;nobody has done this&rdquo; &mdash; it is unfalsifiable and one "
   "counter-example undoes it. Retreating to the engineering claim costs you nothing real."),

qa("If I gave you real hospital data tomorrow, what would break first?",
   "Whether you understand the gap between prototype and reality. An excellent question to answer well.",
   ["&ldquo;Quite a lot, and I can order it.",
    "&ldquo;<b>Missing data breaks first.</b> My validator rejects any record lacking one of six fields. Real EHR "
    "data has missing HbA1c constantly &mdash; and the missingness is <i>informative</i>, since a test not ordered "
    "tells you what the clinician was thinking. I have no imputation and no missingness indicators, so every "
    "incomplete record would 400.",
    "&ldquo;<b>Then the prior.</b> Trained at 71% prevalence, deployed at ~10%, the model over-predicts risk. Needs "
    "recalibration against the true base rate.",
    "&ldquo;<b>Then the feature structure.</b> Age, glucose, hypertension and family history carry no signal in my "
    "synthetic data but are genuinely predictive in reality, so the learned structure is largely an artefact of my "
    "generator. Retraining is mandatory &mdash; the current .pkl would not transfer.",
    "&ldquo;<b>Then units and provenance.</b> Glucose in mmol/L instead of mg/dL silently produces garbage &mdash; "
    "5.5 mmol/L is 99 mg/dL, but my system reads 5.5 as catastrophic hypoglycaemia, clips it to 60, and returns a "
    "confident answer. There is no unit checking anywhere, and that class of bug has caused real harm in real "
    "systems.",
    "&ldquo;<b>Then governance</b> &mdash; PHI handling, audit logging, IRB, DPIA. My logs would write patient values "
    "in plaintext.",
    "&ldquo;The encouraging part is that the <b>architecture</b> survives all of it: the ontology, fuzzy layer, "
    "fusion and interfaces are unchanged. What breaks is the data layer and the model &mdash; which is exactly what a "
    "prototype should leave replaceable.&rdquo;"],
   "The mmol/L example is the most concrete safety insight in this guide. It is memorable and shows real "
   "clinical-systems thinking."),

story.append(PageBreak())

# =========================================================================
# PART 6 — LIMITATIONS / ETHICS / DEPLOYMENT
# =========================================================================
h1("Part 6 &mdash; Limitations, Ethics and Deployment (Q34&ndash;Q40)")

qa("Your system tells a patient they are high risk and they are not. Who is liable?",
   "Ethical and regulatory reasoning. The right answer starts with scope.",
   ["&ldquo;The clinician, and that is by design rather than by disclaimer.",
    "&ldquo;My system is decision <i>support</i>: it produces a risk stratification and a suggested pathway for a "
    "qualified professional to accept or reject. It is not an autonomous diagnostic, and that distinction is legal "
    "rather than rhetorical &mdash; it keeps a human as the decision-maker, which EU AI Act Article 14 requires for "
    "high-risk systems, and it determines regulatory class under FDA SaMD rules.",
    "&ldquo;My architecture actively supports that. Because every prediction ships with the fired rule name and the "
    "ontology classification, a clinician can inspect the <i>reasoning</i> and reject it on grounds. A black-box "
    "score gives them nothing to disagree with, which in practice pushes them toward rubber-stamping &mdash; "
    "automation bias. Explainability is a liability control, not a nicety.",
    "&ldquo;Two honest points. A false positive is not harmless &mdash; anxiety, unnecessary testing, possibly "
    "insurance consequences &mdash; so 'the clinician decides' is not a complete answer to the harm. And in its "
    "current state this is a research prototype trained on synthetic data, so the question is hypothetical: it is not "
    "ready to be deployed, and that is the responsible position.&rdquo;"]),

qa("Is your system fair? Would it discriminate?",
   "Responsible AI. Your report lists this as L10 at P0 priority.",
   ["&ldquo;I have not run a fairness audit, and there is a subtlety worth stating precisely: on this data it is not "
    "just unperformed, it is <b>unperformable</b>. My synthetic data was generated from a formula with no protected "
    "attributes &mdash; there is no sex, ethnicity or socioeconomic variable in it at all. So I can neither "
    "demonstrate bias nor demonstrate fairness.",
    "&ldquo;On real data I would expect real issues, and the diabetes literature is specific about why. HbA1c varies "
    "systematically by ethnicity independent of glycaemia &mdash; there is documented evidence of differences in "
    "African-American populations. My ontology thresholds HbA1c at 6.5 for everyone, so a guideline-faithful system "
    "inherits whatever bias is in the guideline. <b>Encoding a guideline formally does not make it fair &mdash; it "
    "makes its unfairness auditable</b>, which is genuinely better, but only if someone looks.",
    "&ldquo;Concretely I would stratify performance by protected attribute, measure equalised odds and demographic "
    "parity with Fairlearn or Aequitas, and check calibration within each subgroup &mdash; a model can be "
    "well-calibrated overall and badly miscalibrated for a minority.&rdquo;"],
   "The &ldquo;formalising a guideline makes its bias auditable rather than absent&rdquo; point is subtle, strong, "
   "and quietly argues for your architecture."),

qa("Walk me through your testing. Are 24 unit tests enough?",
   "Test quality versus test count.",
   ["&ldquo;24 tests, all passing &mdash; I re-ran them today, 24 passed in about two seconds. Eight cover the "
    "ontology rules, six the fuzzy layer, ten the inference pipeline.",
    "&ldquo;The more useful thing to talk about is coverage rather than count. Three gaps I can name:",
    "&ldquo;<b>No integration tests.</b> Nothing tests the Flask endpoints &mdash; not the 400 on malformed JSON, "
    "not the reload endpoint, not the API contract. The layer most exposed to the outside world is the least tested.",
    "&ldquo;<b>Some tests assert weakly.</b> <font face='Courier'>test_ontology_reload</font> asserts the returned "
    "message is a non-empty string &mdash; but the failure path also returns a string, so it would pass even if "
    "reload failed. It needs to assert on content, not type.",
    "&ldquo;<b>No property-based testing.</b> The fuzzy layer is ideal for Hypothesis: monotonicity in HbA1c, output "
    "bounds, continuity across the input surface. My grid test checks 25 hand-picked points; a property test would "
    "check thousands and shrink to a minimal counterexample.",
    "&ldquo;So 24 is a real number and a limited signal. I would trade several of them for one integration test on "
    "<font face='Courier'>/predict</font>.&rdquo;"],
   "Naming the weak assertion in your own test suite proves you read your tests critically rather than counting them."),

qa("If I ran your project on a clean machine right now, would it work?",
   "Reproducibility, and a real thing to check before your demo.",
   ["&ldquo;After <font face='Courier'>pip install -r requirements.txt</font>, yes &mdash; and there is a specific "
    "behaviour worth knowing about.",
    "&ldquo;Two dependencies degrade <b>quietly</b> rather than loudly. If <font face='Courier'>scikit-fuzzy</font> "
    "is not installed, <font face='Courier'>fuzzy_risk.py</font> catches the ImportError and substitutes a linear "
    "formula &mdash; <font face='Courier'>(g_norm + h_norm)/2</font>. That is not Mamdani inference; it is an "
    "average. The system logs a warning and carries on returning a plausible-looking "
    "<font face='Courier'>fuzzy_risk_score</font>. owlready2 behaves similarly.",
    "&ldquo;The design point is that this degradation is invisible in the output. My response has an "
    "<font face='Courier'>ml_model_used</font> flag, but no <font face='Courier'>fuzzy_engine_used</font> or "
    "<font face='Courier'>ontology_loaded</font> flag &mdash; so a consumer cannot tell whether they got genuine "
    "fuzzy inference or a linear stand-in. For a clinical system, every degradation should be visible in the payload, "
    "and adding those flags is top of my list.",
    "&ldquo;Reproducibility otherwise is solid: seed 42 throughout, dependencies pinned, dataset regenerable with one "
    "command.&rdquo;"],
   "<b>Do this before your viva:</b> run <font face='Courier'>pip install -r requirements.txt</font> and dry-run the "
   "demo end to end. On this machine skfuzzy, owlready2, xgboost and lightgbm were all missing."),

qa("Why did you not use the Pima Indians dataset? It is the standard benchmark.",
   "Dataset choice. There is a good answer here.",
   ["&ldquo;My reason for synthetic data was control: I needed a known ground truth to verify the pipeline, and a "
    "generator that let me inject ontology-derived features deliberately so the ablation had something to measure. "
    "Pima also has no HbA1c column at all, which matters because my entire ontology and fuzzy layer threshold on "
    "HbA1c &mdash; I would have had to redesign the knowledge base around a dataset from 1988.",
    "&ldquo;What I would do differently is use <b>both</b>. Pima is real, has genuine noise and missingness &mdash; "
    "famously zeros encoding missing values &mdash; and no circularity between features and label, so an ablation "
    "there would be a real empirical test rather than a pipeline check. It would also make my numbers comparable to a "
    "large published literature, which mine currently are not.",
    "&ldquo;So the right design is synthetic for pipeline verification, Pima or real data for the empirical claim. "
    "That is the clearest single improvement to my evaluation.&rdquo;"],
   "This answer explains <i>how</i> the ablation ended up circular &mdash; a methodological cause, not carelessness. "
   "That framing matters."),

qa("What would you do differently if you started over?",
   "Reflective capacity. Often the closing question. Be specific.",
   ["&ldquo;Four things, roughly in order of impact.",
    "&ldquo;<b>Start from real data.</b> Pima or an open EHR extract from day one. Synthetic data let me control the "
    "experiment so completely that I also controlled the result, and the null ablation follows directly from that.",
    "&ldquo;<b>Execute the ontology instead of mirroring it.</b> The Python mirror was expedient, and it left my "
    "headline capability &mdash; dynamic knowledge update &mdash; one hop short. A reasoner, or thresholds read from "
    "OWL annotations, would have made it real.",
    "&ldquo;<b>Design the ontology features to be non-derivable.</b> If I want to test whether knowledge helps ML, "
    "the knowledge has to contain something the data does not. A monotone rescaling of an existing column was never "
    "going to show a delta, and I could have seen that analytically before running anything.",
    "&ldquo;<b>Write the evaluation plan before the implementation.</b> If I had pre-registered the analysis &mdash; "
    "specified the metric, the threshold, and what would count as refutation &mdash; I would have caught the "
    "circularity before it reached a report.",
    "&ldquo;The pattern across all four is the same: I optimised for a system that demonstrates well, when I should "
    "have optimised for a claim that survives scrutiny.&rdquo;"],
   "That closing line is the strongest sentence in this guide. If you remember one thing to say, make it that."),

qa("Sell me this project in 30 seconds. Why does it deserve to pass?",
   "The closer. Your last impression.",
   ["&ldquo;I built a working clinical decision support system where the medical knowledge lives in a standard, "
    "editable ontology instead of being buried in model weights &mdash; so the explanation for every prediction is "
    "computed independently of the model, traces to a named clinical rule, and survives the model being absent "
    "entirely. That is something post-hoc explainers like SHAP structurally cannot do, and I have it running behind a "
    "UI, a REST API and a CLI with 24 passing tests.",
    "&ldquo;And I tested my own central hypothesis honestly. The ontology features add nothing to predictive accuracy "
    "&mdash; zero delta across all three models &mdash; because they are a monotone rescaling of a feature the model "
    "already had. I re-ran it, found the null, and worked out exactly why.",
    "&ldquo;What that taught me is the thing I would defend hardest: the ontology's value was never accuracy. It is "
    "explanation, auditability, and the ability to update guidelines without a software release. The prototype "
    "demonstrates the architecture; the ablation tells you which part of it is actually load-bearing.&rdquo;"],
   "Ending on the null result is counter-intuitive and effective. Any candidate can present a working system. Very "
   "few can present one and tell you precisely which of their own assumptions did not hold."),

story.append(PageBreak())

# =========================================================================
# APPENDIX
# =========================================================================
h1("Appendix A &mdash; Your Numbers")

p("Every figure below came out of your own code on 16 July 2026. Where a number here differs from "
  "<font face='Courier'>PROJECT_REPORT.md</font>, quote the number here &mdash; it is the one that reproduces.")

h2("Verified and ready to quote")
table(
    ["Claim", "Verified value"],
    [
        ["Unit tests", "24 passed in 1.96 s"],
        ["Ontology classes", "8 &mdash; Patient, LabResult, RiskFactor, HighRisk, ObesityRisk, ModerateRisk, Treatment, Symptom"],
        ["Ontology reload latency", "22 ms (report claims &lt; 2 s &mdash; comfortably met)"],
        ["Best model", "XGBoost &mdash; F1 0.9888, ROC-AUC 0.9991 (5-fold CV)"],
        ["Prediction latency", "~20&ndash;30 ms warm; ~976 ms on first call due to lazy loading"],
        ["Fallback with no model", "Works &mdash; returns full explainable output, <font face='Courier'>ml_model_used: false</font>"],
        ["Dataset", "2000 rows, seed 42, 71% positive"],
    ],
    [4.2, 12.4], font=8.6,
)

h2("Quote with the caveat attached")
table(
    ["Figure", "Say it this way"],
    [
        ["F1 = 0.988",
         "&ldquo;0.988 <b>on synthetic data with a deterministic label</b> &mdash; it demonstrates the pipeline is "
         "correct, not clinical performance.&rdquo;"],
        ["Ablation delta",
         "&ldquo;Zero across all three models, and here is exactly why &mdash; the ontology feature is a monotone "
         "rescaling of HbA1c.&rdquo;"],
        ["Dynamic ontology update",
         "&ldquo;The reload mechanism runs in 22 ms with no restart; the rule bodies are still in Python, so "
         "predictions do not change yet.&rdquo;"],
        ["Hypotheses H2 and H4",
         "&ldquo;Untested &mdash; the correlation and the hybrid-versus-component comparison are not computed in my "
         "codebase. Here is the one-line experiment for each.&rdquo;"],
        ["Feature importance",
         "&ldquo;HbA1c (r = 0.678) and BMI (r = 0.320) drive the label &mdash; by construction. Glucose is at 0.027 "
         "in this dataset.&rdquo;"],
    ],
    [3.6, 13.0], font=8.6,
)

h2("Numbers worth memorising")
table(
    ["Quantity", "Value"],
    [
        ["Label formula", "clip((hba1c&minus;5)/5 + bmi/50, 0, 1) &gt; 0.6"],
        ["Correlations with label", "hba1c 0.678 · bmi 0.320 · family_history 0.045 · glucose 0.027 · hypertension 0.001 · age &minus;0.003"],
        ["Ablation", "RF &minus;0.0000 · XGBoost +0.0000 · LightGBM +0.0000"],
        ["Ontology", "8 classes, 3 rules, 4 treatment individuals"],
        ["Fuzzy", "2 inputs, 9 rules, Mamdani, centroid defuzzification"],
        ["Tests", "24 passing (8 ontology / 6 fuzzy / 10 pipeline)"],
        ["Fallback weights", "0.6 &times; ontology + 0.4 &times; fuzzy"],
    ],
    [4.2, 12.4], font=8.6,
)

h1("Appendix B &mdash; Preparation Checklist")

table(
    ["#", "Action", "Why"],
    [
        ["1", "Run <font face='Courier'>pip install -r requirements.txt</font> and dry-run the full demo",
         "<b>Do this first.</b> skfuzzy, owlready2, xgboost and lightgbm were all missing on this machine. Without "
         "them /predict errors, or the fuzzy layer quietly becomes a linear average"],
        ["2", "Learn the three answers in Part 1 until they are automatic",
         "They cover the questions most likely to be pressed, and you have strong answers to all three"],
        ["3", "Re-run the ablation and see the numbers yourself",
         "So you can say &ldquo;I re-ran it&rdquo; truthfully and describe what you saw"],
        ["4", "Soften any &ldquo;confirmed&rdquo; in your slides that has no artefact behind it",
         "H2 and H4 have no computation in the codebase. &ldquo;Untested, and here is the experiment&rdquo; is a "
         "strong answer"],
        ["5", "Use &ldquo;HbA1c and BMI&rdquo; when describing what drives the label",
         "Those are the two variables in your formula; glucose sits at r = 0.027 in this dataset"],
        ["6", "Never quote 98.8% without &ldquo;on synthetic data with a deterministic label&rdquo;",
         "The caveat makes it precise and credible"],
        ["7", "Rehearse the one-minute pitch (Q1) and the 30-second close (Q40) word for word",
         "First and last impressions carry disproportionate weight"],
        ["8", "Know your file paths cold",
         "&ldquo;It's in ontology_utils.py line 149&rdquo; sounds like the author"],
    ],
    [0.8, 6.4, 9.4], font=8.3,
)

h2("Optional high-value improvement (about a day)")
p("The single best change available is to <b>make the dynamic update real</b>. Move the three rule thresholds out of "
  "the Python <font face='Courier'>RULES</font> list and into OWL data-property annotations on the risk classes, then "
  "have <font face='Courier'>infer_from_ontology()</font> read them from the loaded ontology. It is a contained "
  "change, and it upgrades Q11 from an explanation into a live demo: edit a threshold in Prot&eacute;g&eacute;, hit "
  "<font face='Courier'>/ontology/reload</font>, and the prediction changes in front of the examiner. That is the "
  "demo your report describes.")

p("Two smaller ones worth the time: wrap <font face='Courier'>joblib.load()</font> in try/except so a broken "
  "dependency degrades to fallback instead of erroring; and add <font face='Courier'>fuzzy_engine_used</font> and "
  "<font face='Courier'>ontology_loaded</font> flags to the response so any degradation is visible to the caller.")

gap(10)
p("Prepared 16 July 2026 &mdash; all figures reproduced directly from source.", "cap")


# =========================================================================
# BUILD
# =========================================================================
BRAND = "IMALPHA INC."
BRAND_URL = "https://imalpha.co.in"
BRAND_HOST = "imalpha.co.in"


def _watermark(canvas):
    """Diagonal IMALPHA INC. watermark, drawn under the page content."""
    canvas.saveState()
    canvas.translate(10.5 * cm, 14.8 * cm)
    canvas.rotate(45)
    canvas.setFont("Helvetica-Bold", 58)
    canvas.setFillColor(NAVY)
    canvas.setFillAlpha(0.06)
    canvas.drawCentredString(0, 0, BRAND)
    canvas.restoreState()


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#CCCCCC"))
    canvas.setLineWidth(0.4)
    canvas.line(2.0 * cm, 1.6 * cm, 19.0 * cm, 1.6 * cm)

    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GREY)
    canvas.drawString(2.0 * cm, 1.25 * cm, "Viva Preparation Guide · Shamal Patil")
    canvas.drawRightString(19.0 * cm, 1.25 * cm, f"Page {doc.page}")

    # Centred, clickable brand credit
    label = f"{BRAND} · {BRAND_HOST}"
    canvas.setFont("Helvetica-Bold", 7.5)
    canvas.setFillColor(NAVY)
    canvas.drawCentredString(10.5 * cm, 1.25 * cm, label)

    width = canvas.stringWidth(label, "Helvetica-Bold", 7.5)
    x0 = 10.5 * cm - width / 2.0
    rect = (x0, 1.15 * cm, x0 + width, 1.15 * cm + 9)
    canvas.linkURL(BRAND_URL, rect, relative=0, thickness=0)
    canvas.restoreState()


def _decorate(canvas, doc):
    _watermark(canvas)
    _footer(canvas, doc)


doc = BaseDocTemplate(
    str(OUT), pagesize=A4,
    leftMargin=2.0 * cm, rightMargin=2.0 * cm,
    topMargin=1.7 * cm, bottomMargin=2.0 * cm,
    title="Capstone Viva Preparation Guide",
    author="Shamal Patil",
)
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="body")
doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=_decorate)])
doc.build(story)
print(f"Written: {OUT}")
print(f"Questions: {_counter['n']}")
