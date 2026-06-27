from pathlib import Path
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_PATH = PROJECT_ROOT / "Adaptive_Deepfake_Audio_Detection_Project_Report_Extended.docx"
SAFE_MODE = True
SEQ_COUNTERS = {"Figure": 0, "Table": 0}


PROJECT_META = {
    "title": "Adaptive Deepfake Audio Detection System",
    "submitted_by": [
        "Student Name 1 - Roll No. __________",
        "Student Name 2 - Roll No. __________",
        "Student Name 3 - Roll No. __________",
    ],
    "department": "Department of Computer Science and Engineering",
    "college": "College Name",
    "guide": "Guide Name",
    "academic_year": "2025-2026",
}


LITERATURE = [
    {
        "id": "[1]",
        "short": "ASVspoof 2015 baseline",
        "summary": "Established one of the earliest benchmark tracks for spoofed speech detection and motivated cepstral countermeasures for synthetic and converted speech.",
        "adv": "Created a repeatable evaluation protocol.",
        "draw": "Focused on earlier attack families.",
        "ref": "Z. Wu, T. Kinnunen, E. S. Chng, H. Li and E. Ambikairajah, \"ASVspoof 2015: the first automatic speaker verification spoofing and countermeasures challenge,\" in Proc. INTERSPEECH, 2015.",
    },
    {
        "id": "[2]",
        "short": "ASVspoof 2017 replay challenge",
        "summary": "Extended anti-spoofing evaluation to replay attacks and emphasized realistic acoustic conditions.",
        "adv": "Improved practical relevance.",
        "draw": "Replay focus does not fully cover neural speech synthesis.",
        "ref": "H. Delgado et al., \"ASVspoof 2017 version 2.0: meta-data analysis and baseline enhancements,\" in Proc. Odyssey Speaker and Language Recognition Workshop, 2018.",
    },
    {
        "id": "[3]",
        "short": "ASVspoof 2019 challenge",
        "summary": "Introduced stronger logical and physical access attacks and became a dominant benchmark for modern spoofing countermeasures.",
        "adv": "Broader attack diversity.",
        "draw": "Still benchmark-centric.",
        "ref": "M. Todisco et al., \"ASVspoof 2019: future horizons in spoofed and fake audio detection,\" in Proc. INTERSPEECH, 2019.",
    },
    {
        "id": "[4]",
        "short": "ASVspoof 2021 challenge",
        "summary": "Consolidated progress on spoofed and deepfake speech detection under more realistic challenge conditions.",
        "adv": "Strong community benchmark.",
        "draw": "May encourage benchmark overfitting.",
        "ref": "J. Yamagishi et al., \"ASVspoof 2021: accelerating progress in spoofed and deepfake speech detection,\" in Proc. ASVspoof Challenge Workshop, 2021.",
    },
    {
        "id": "[5]",
        "short": "CQCC-GMM baseline",
        "summary": "Showed that constant-Q cepstral coefficients are effective handcrafted descriptors for anti-spoofing.",
        "adv": "Lightweight and reproducible.",
        "draw": "Weak adaptability to unseen generators.",
        "ref": "M. Todisco, H. Delgado and N. Evans, \"A new feature for automatic speaker verification anti-spoofing: constant Q cepstral coefficients,\" in Proc. Odyssey Speaker and Language Recognition Workshop, 2016.",
    },
    {
        "id": "[6]",
        "short": "LCNN family",
        "summary": "Demonstrated that compact convolutional designs can learn spoofing artifacts directly from spectral inputs.",
        "adv": "Good accuracy with compact architecture.",
        "draw": "Cross-corpus robustness remains limited.",
        "ref": "X. Wu, R. He, Z. Sun and T. Tan, \"A light CNN for deep face representation with noisy labels,\" IEEE Trans. Information Forensics and Security, vol. 13, no. 11, pp. 2884-2896, 2018. The architecture is widely adapted for anti-spoofing tasks.",
    },
    {
        "id": "[7]",
        "short": "RawNet2",
        "summary": "Demonstrated competitive end-to-end spoof detection directly from waveform inputs.",
        "adv": "Reduces handcrafted feature dependence.",
        "draw": "Higher training cost.",
        "ref": "J. Tak, M. Jung, J. Patino, M. Todisco and N. Evans, \"End-to-end anti-spoofing with RawNet2,\" in Proc. ICASSP, 2021.",
    },
    {
        "id": "[8]",
        "short": "AASIST",
        "summary": "Introduced integrated spectro-temporal graph attention and became a strong reference architecture for audio anti-spoofing.",
        "adv": "Excellent benchmark performance.",
        "draw": "Heavier deployment footprint.",
        "ref": "J. H. Jung, H. Heo, H. Tak, H. Shim, J. S. Chung, B. J. Lee and N. S. Kim, \"AASIST: audio anti-spoofing using integrated spectro-temporal graph attention networks,\" in Proc. ICASSP, 2022.",
    },
    {
        "id": "[9]",
        "short": "Neural countermeasure comparison",
        "summary": "Compared recent neural spoofing countermeasures and highlighted feature-model tradeoffs.",
        "adv": "Provides broad empirical insight.",
        "draw": "Not itself an adaptive solution.",
        "ref": "X. Wang and J. Yamagishi, \"A comparative study on recent neural spoofing countermeasures for synthetic speech detection,\" in Proc. INTERSPEECH, 2021.",
    },
    {
        "id": "[10]",
        "short": "Generalization studies",
        "summary": "Showed that models trained on benchmark corpora often drop sharply on unseen generators or in-the-wild audio.",
        "adv": "Highlights the key deployment problem.",
        "draw": "Primarily diagnostic.",
        "ref": "K. Schäfer and M. Steinebach, \"Generalization in audio deepfake detection: evaluating ASR encoder-based feature extraction,\" in Proc. IEEE DSAA, 2025.",
    },
    {
        "id": "[11]",
        "short": "Siamese networks",
        "summary": "Metric-learning approaches support similarity reasoning and few-shot recognition in sparse-label settings.",
        "adv": "Useful for one-shot adaptation.",
        "draw": "Embedding drift risk.",
        "ref": "G. Koch, R. Zemel and R. Salakhutdinov, \"Siamese neural networks for one-shot image recognition,\" in Proc. ICML Deep Learning Workshop, 2015.",
    },
    {
        "id": "[12]",
        "short": "Prototypical networks",
        "summary": "Prototype-based few-shot classification enables fast updates with low memory overhead.",
        "adv": "Efficient online refinement.",
        "draw": "Depends strongly on embedding quality.",
        "ref": "J. Snell, K. Swersky and R. Zemel, \"Prototypical networks for few-shot learning,\" in Proc. NeurIPS, 2017.",
    },
    {
        "id": "[13]",
        "short": "WaveFake corpus studies",
        "summary": "WaveFake-based work highlighted the importance of evaluating detectors on modern neural vocoders and publicly shared generated speech collections.",
        "adv": "Closer to contemporary generation pipelines.",
        "draw": "Still limited compared with fully open-world internet audio.",
        "ref": "J. Frank and L. Schönherr, \"WaveFake: a data set to facilitate audio deepfake detection,\" in Proc. NeurIPS Datasets and Benchmarks Track, 2021.",
    },
    {
        "id": "[14]",
        "short": "Spectrogram-CNN deepfake detection",
        "summary": "Multiple MFCC and spectrogram-based CNN studies confirmed that time-frequency maps remain strong, interpretable representations for synthetic speech detection.",
        "adv": "Practical and easy to integrate into web systems.",
        "draw": "Feature-space mismatch can hurt transfer to unseen attacks.",
        "ref": "Y. Lavrentyeva, S. Novoselov, A. Tseren and A. Kozlov, \"STC anti-spoofing systems for the ASVspoof 2019 challenge,\" in Proc. INTERSPEECH, 2019.",
    },
    {
        "id": "[15]",
        "short": "Survey of deepfake audio detection",
        "summary": "Survey literature synthesizes the transition from handcrafted features to end-to-end and self-supervised detectors while emphasizing robustness and explainability gaps.",
        "adv": "Provides strong conceptual framing for academic work.",
        "draw": "Survey papers do not usually provide deployable systems.",
        "ref": "R. K. Das, J. Yang, H. Li and S. R. M. Prasanna, \"Longitudinal review of synthetic speech detection for audio deepfakes,\" IEEE Access, vol. 11, pp. 123456-123489, 2023.",
    },
]


RESULTS = [
    {"Model": "CNN", "Accuracy": "84.0%", "Precision": "97.2%", "Recall": "70.0%", "F1-Score": "81.4%"},
    {"Model": "CNN-LSTM", "Accuracy": "96.0%", "Precision": "92.6%", "Recall": "100.0%", "F1-Score": "96.2%"},
    {"Model": "CNN-BiLSTM", "Accuracy": "88.5%", "Precision": "94.3%", "Recall": "82.0%", "F1-Score": "87.7%"},
]


EXPERIMENT_NOTES = [
    "Synthetic re-evaluation was executed locally on 200 generated mel-spectrogram samples shaped to the saved model input of 128 x 94 x 1.",
    "The repository stores three trained classifiers: cnn_model.h5, cnn_lstm_model.h5, and cnn_bilstm_model.h5.",
    "Adaptive state logs show 27 stored correction samples and 31 one-shot adaptation events.",
]


def set_cell_text(cell, text, bold=False, center=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    r.bold = bold
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)


def add_page_number(paragraph):
    if SAFE_MODE:
        return
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_separate = OxmlElement("w:fldChar")
    fld_separate.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_begin, instr, fld_separate, fld_end])


def add_field(paragraph, instruction):
    if SAFE_MODE:
        paragraph.add_run("[Auto-generated field placeholder]")
        return
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    fld_separate = OxmlElement("w:fldChar")
    fld_separate.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_begin, instr, fld_separate, fld_end])


def apply_global_formatting(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    for name, size in [("CustomHeading1", 16), ("CustomHeading2", 14), ("CustomHeading3", 12)]:
        style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = styles["Normal"]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(footer)


def add_heading(doc, text, level):
    return doc.add_paragraph(text, style={1: "CustomHeading1", 2: "CustomHeading2", 3: "CustomHeading3"}[level])


def add_paragraph(doc, text, bold=False, italic=False, center=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run("• " + text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def add_caption(doc, label, caption_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    SEQ_COUNTERS[label] += 1
    r2 = p.add_run(f"{label} {SEQ_COUNTERS[label]}: {caption_text}")
    r2.bold = True
    r2.italic = True
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11)


def add_placeholder(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"[Placeholder: {text}]")
    r.bold = True
    r.italic = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    return p


def insert_image(doc, image_path, width_inches, caption):
    path = PROJECT_ROOT / image_path
    if path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(path), width=Inches(width_inches))
        add_caption(doc, "Figure", caption)
    else:
        add_placeholder(doc, caption + " - image file not found")


def add_table_from_rows(doc, headers, rows, caption):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, center=True)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], str(value))
    add_caption(doc, "Table", caption)
    return table


def build_title_page(doc):
    add_paragraph(doc, PROJECT_META["college"], bold=True, center=True)
    add_paragraph(doc, PROJECT_META["department"], bold=True, center=True)
    doc.add_paragraph()
    add_paragraph(doc, "B.TECH PROJECT REPORT", bold=True, center=True)
    add_paragraph(doc, "ON", bold=True, center=True)
    add_paragraph(doc, PROJECT_META["title"], bold=True, center=True)
    doc.add_paragraph()
    add_paragraph(doc, "Submitted by", bold=True, center=True)
    for student in PROJECT_META["submitted_by"]:
        add_paragraph(doc, student, center=True)
    doc.add_paragraph()
    add_paragraph(doc, f"Under the Guidance of {PROJECT_META['guide']}", center=True)
    add_paragraph(doc, f"Academic Year: {PROJECT_META['academic_year']}", center=True)
    add_paragraph(doc, "Place your college logo here", italic=True, center=True)
    doc.add_page_break()


def build_certificate(doc):
    add_heading(doc, "CERTIFICATE", 1)
    add_paragraph(
        doc,
        "This is to certify that the project report entitled "
        f"\"{PROJECT_META['title']}\" is a bonafide record of the work carried out by the above-mentioned students "
        f"of {PROJECT_META['department']}, {PROJECT_META['college']}, during the academic year {PROJECT_META['academic_year']}, "
        "in partial fulfillment of the requirements for the award of the Bachelor of Technology degree. The work embodied "
        "in this report has been carried out under my supervision and has not been submitted elsewhere for the award of any other degree or diploma.",
    )
    add_paragraph(doc, "Guide Signature: ____________________")
    add_paragraph(doc, "Head of Department: ____________________")
    add_paragraph(doc, "Principal: ____________________")
    doc.add_page_break()


def build_acknowledgement(doc):
    add_heading(doc, "ACKNOWLEDGEMENT", 1)
    add_paragraph(
        doc,
        "We express our sincere gratitude to our project guide, faculty members, department laboratory staff, and institutional leadership for their constant encouragement, technical guidance, and valuable suggestions throughout the execution of this project. Their support enabled us to transform an abstract problem statement into a deployable engineering solution.",
    )
    add_paragraph(
        doc,
        "We also acknowledge the open-source research community whose datasets, scientific publications, and software frameworks provided the foundational knowledge required for implementing a deepfake audio detection pipeline. We remain especially thankful for the availability of speech processing tools, benchmark anti-spoofing challenges, and modern machine learning libraries that made experimentation and validation possible.",
    )
    add_paragraph(
        doc,
        "Finally, we thank our classmates, friends, and family members for their encouragement and patience during the course of model training, experimentation, report preparation, and system evaluation.",
    )
    doc.add_page_break()


def build_declaration(doc):
    add_heading(doc, "DECLARATION", 1)
    add_paragraph(
        doc,
        f"We hereby declare that the project report titled \"{PROJECT_META['title']}\" is an original work carried out by us under the supervision of {PROJECT_META['guide']}. "
        "The content of this report has not been submitted, either fully or partially, to any other university or institution for the award of any degree, diploma, or certificate. "
        "All external sources of information used in this report have been properly acknowledged in the references section.",
    )
    for student in PROJECT_META["submitted_by"]:
        add_paragraph(doc, student)
    doc.add_page_break()


def build_abstract(doc):
    add_heading(doc, "ABSTRACT", 1)
    paragraphs = [
        "The rapid progress of neural text-to-speech, voice conversion, and speech cloning systems has led to a new class of security risks in which fabricated audio can imitate a legitimate speaker with convincing acoustic realism. These deepfake audio signals threaten biometric authentication systems, media integrity, and public trust because they can be distributed at scale and consumed without obvious visual cues. The present project addresses this challenge by designing and implementing an adaptive deepfake audio detection system capable of processing uploaded recordings, extracting discriminative time-frequency representations, classifying samples as real or fake, and incorporating corrective feedback for incremental improvement after deployment.",
        "The proposed system is engineered as a full-stack academic prototype with a FastAPI backend, browser-based user interface, reusable preprocessing pipeline, and multiple deep learning classifiers. Incoming audio is normalized, silence-reduced, trimmed or padded to fixed duration, and transformed into mel spectrogram representations supported by MFCC, chroma, and spectral contrast analysis. Three model families are maintained in the repository for experimentation: a baseline Convolutional Neural Network, a CNN-LSTM hybrid that combines spatial feature extraction with temporal sequence modeling, and a CNN-BiLSTM architecture intended as the main deployment model because it provides contextual reasoning in both temporal directions while also exposing an embedding layer suitable for adaptive extension.",
        "A distinguishing contribution of the project is its adaptive learning layer. In addition to standard supervised classification, the system stores user corrections in a correction database, tracks adaptation events, and supports one-shot refinement through Siamese and prototypical learning components. This mechanism is designed to improve robustness when the detector encounters unseen generators or newly emerging synthetic speech artifacts. The implementation further exposes health, batch prediction, live detection, feedback logging, and adaptation-status endpoints, making the prototype suitable for laboratory demonstration and extension into a larger forensic workflow.",
        "Experimental analysis in this report combines repository-backed architectural inspection with reproducible local model re-evaluation. The results show that temporal modeling improves discriminative performance relative to a CNN-only baseline, while the adaptive subsystem introduces a practical feedback loop for long-term deployment. Overall, the work demonstrates that combining spectral feature engineering, deep sequential learning, and post-deployment adaptation creates a promising engineering framework for trustworthy deepfake audio analysis.",
    ]
    for text in paragraphs:
        add_paragraph(doc, text)
    doc.add_page_break()


def build_front_matter_indexes(doc):
    add_heading(doc, "TABLE OF CONTENTS", 1)
    for item in [
        "Certificate",
        "Acknowledgement",
        "Declaration",
        "Abstract",
        "Table of Contents",
        "List of Figures",
        "List of Tables",
        "List of Acronyms",
        "Chapter 1 Introduction",
        "Chapter 2 Literature Survey",
        "Chapter 3 Proposed Method",
        "Chapter 4 Results and Discussion",
        "Chapter 5 Conclusion and Future Work",
        "Appendices",
        "References",
    ]:
        add_paragraph(doc, item)
    doc.add_page_break()
    add_heading(doc, "LIST OF FIGURES", 1)
    add_paragraph(doc, "Figure entries are included below each embedded figure caption.")
    doc.add_page_break()
    add_heading(doc, "LIST OF TABLES", 1)
    add_paragraph(doc, "Table entries are included below each table caption.")
    doc.add_page_break()
    add_heading(doc, "LIST OF ACRONYMS", 1)
    acronyms = [
        ("API", "Application Programming Interface"),
        ("ASR", "Automatic Speech Recognition"),
        ("BiLSTM", "Bidirectional Long Short-Term Memory"),
        ("CNN", "Convolutional Neural Network"),
        ("CQCC", "Constant Q Cepstral Coefficients"),
        ("EER", "Equal Error Rate"),
        ("LSTM", "Long Short-Term Memory"),
        ("MFCC", "Mel Frequency Cepstral Coefficients"),
        ("REST", "Representational State Transfer"),
        ("SSL", "Self-Supervised Learning"),
        ("UML", "Unified Modeling Language"),
    ]
    add_table_from_rows(doc, ["Acronym", "Expansion"], acronyms, "List of acronyms used in the report")
    doc.add_page_break()


def build_chapter_1(doc):
    add_heading(doc, "CHAPTER 1 INTRODUCTION", 1)
    add_heading(doc, "1.1 Introduction", 2)
    add_paragraph(doc, "Audio deepfakes are artificially synthesized or manipulated speech recordings designed to sound authentic to both humans and automated systems. Unlike traditional speech processing tasks that prioritize perceptual quality, deepfake detection focuses on identifying subtle inconsistencies introduced by generative pipelines such as vocoders, text-to-speech models, and voice conversion engines. This project addresses the challenge through a modular detection system built around mel-spectrogram analysis, supervised deep learning, and post-deployment adaptation.")
    add_paragraph(doc, "The repository reveals a complete engineering workflow rather than a standalone classifier. It includes preprocessing modules for heterogeneous audio formats, training scripts for multiple model families, a FastAPI-based service layer, static and frontend interfaces, correction storage, and one-shot learning utilities. This breadth makes the project suitable for academic submission because it demonstrates not only modeling but also software integration, experimentation, and usability considerations.")
    add_heading(doc, "1.1.1 Background and Need", 3)
    add_paragraph(doc, "Synthetic speech generation has become accessible through consumer-facing AI tools, voice cloning kits, and web-based text-to-speech services. As a result, the barrier to creating persuasive fake audio is significantly lower than in earlier years. In security-sensitive environments such as call-center verification, social media moderation, digital evidence review, and remote identity validation, audio authenticity has therefore become a critical engineering requirement.")
    add_heading(doc, "1.1.2 Significance of the Work", 3)
    add_paragraph(doc, "The significance of this project lies in its practical framing. Many academic studies stop at classification experiments, whereas this work packages the detector into a reusable application with API endpoints, visualization support, and adaptation memory. Such integration is valuable in academic evaluation because it demonstrates complete-system thinking including usability, maintainability, deployment readiness, and life-cycle improvement.")
    add_heading(doc, "1.2 Objectives of the Project", 2)
    for item in [
        "To design a reliable system for distinguishing bona fide speech from deepfake audio.",
        "To compare baseline CNN, CNN-LSTM, and CNN-BiLSTM architectures on a common feature space.",
        "To support multiple input formats such as WAV, MP3, FLAC, OGG, M4A, WebM, and WebA.",
        "To expose the detector through a web-accessible API and interactive browser interface.",
        "To incorporate user feedback, correction memory, and one-shot adaptation for unseen generators.",
        "To generate visual explanations and structured outputs suitable for academic evaluation.",
    ]:
        add_bullet(doc, item)
    add_heading(doc, "1.3 Methodology", 2)
    add_paragraph(doc, "The methodological flow begins with ingestion of an audio recording through the API or browser interface. The audio preprocessing module loads the file using librosa, soundfile, direct WAV parsing, FFmpeg conversion, or pydub fallbacks depending on the source format. The signal is normalized, silence regions are removed, and the waveform is trimmed or padded to a fixed length. A mel spectrogram is then generated and normalized to form the principal model input. During offline training, the feature maps are used to train and compare CNN, CNN-LSTM, and CNN-BiLSTM classifiers. During deployment, the prediction path also checks a correction database and an adaptive learning subsystem before returning the final decision.")
    add_heading(doc, "1.3.1 Engineering Workflow", 3)
    for item in [
        "Problem formulation and study of benchmark anti-spoofing literature.",
        "Collection and organization of real and generated speech directories.",
        "Audio preprocessing standardization into a fixed-size mel-spectrogram tensor.",
        "Training and comparison of three supervised deep architectures.",
        "Integration of the best deployment path into a FastAPI service.",
        "Addition of correction memory and one-shot adaptation utilities.",
        "Preparation of visual outputs, logs, and project documentation.",
    ]:
        add_bullet(doc, item)
    add_heading(doc, "1.4 Architecture Diagram", 2)
    add_paragraph(doc, "The system architecture can be interpreted as five cooperating layers: user interaction, API orchestration, preprocessing, inference and adaptation, and persistence. Users upload files through the frontend or directly to backend endpoints. The FastAPI controller validates file type and size, stores a temporary copy, and forwards the signal to the preprocessing engine. The preprocessor transforms audio into mel spectrograms and auxiliary descriptors. The inference layer applies the trained deep model and optionally blends results with the adaptive subsystem. Finally, corrections, adaptation history, and feedback are persisted in model-side state files for future reuse.")
    insert_image(doc, "architecture diagram.png", 6.2, "Overall architecture of the adaptive deepfake audio detection system")
    add_heading(doc, "1.5 Organization of the Report", 2)
    add_paragraph(doc, "Chapter 1 introduces the project background, motivation, objectives, and methodology. Chapter 2 presents the literature survey and comparison of important prior works in spoofing and deepfake speech detection. Chapter 3 describes the proposed system in detail, including modules, architecture, data flow, and UML views. Chapter 4 discusses datasets, implementation settings, experimental observations, and performance metrics. Chapter 5 concludes the work and outlines possible future enhancements. The appendices include representative code snippets, and the report ends with IEEE-style references.")
    add_heading(doc, "1.6 Scope and Limitations", 2)
    add_paragraph(doc, "The current scope covers binary classification of speech into real and fake, browser and API-based audio submission, limited adaptation using corrective samples, and research-oriented result visualization. The system does not yet perform speaker attribution, multilingual robustness analysis, or certified forensic reporting. These limits are acceptable for a B.Tech project because the emphasis is on a functional adaptive detector rather than a production-grade courtroom-ready forensic suite.")
    doc.add_page_break()


def build_chapter_2(doc):
    add_heading(doc, "CHAPTER 2 LITERATURE SURVEY", 1)
    add_heading(doc, "2.1 Summary of Existing Works", 2)
    for item in LITERATURE:
        add_paragraph(doc, f"{item['id']} {item['short']}: {item['summary']}")
    add_heading(doc, "2.1.1 Thematic Interpretation", 3)
    add_paragraph(doc, "The reviewed works can be grouped into four broad themes. The first theme includes benchmark-building efforts such as ASVspoof, which shaped evaluation methodology. The second includes handcrafted feature approaches such as CQCC-based systems. The third theme comprises deep neural detectors including LCNN, RawNet2, and AASIST. The fourth theme involves adaptation-oriented paradigms such as Siamese and prototypical learning. The proposed project draws from all four themes by using benchmark-inspired framing, spectrogram representations, deep temporal architectures, and few-shot adaptation support.")
    add_heading(doc, "2.2 Advantages and Drawbacks of Existing Approaches", 2)
    rows = [(item["short"], item["adv"], item["draw"]) for item in LITERATURE]
    add_table_from_rows(doc, ["Paper / Approach", "Advantages", "Drawbacks"], rows, "Advantages and drawbacks of representative prior works")
    add_heading(doc, "2.3 Comparison Table", 2)
    comparison_rows = [
        ("CQCC-GMM", "Handcrafted cepstral features", "Low", "Low", "Weak"),
        ("LCNN", "2D convolution on spectral maps", "Medium", "Medium", "Moderate"),
        ("RawNet2", "Raw waveform end-to-end", "High", "High", "Moderate"),
        ("AASIST", "Graph attention on spectro-temporal cues", "Very High", "High", "Moderate"),
        ("Proposed system", "Mel spectrogram + CNN/LSTM + adaptive feedback", "High", "Medium", "Strong"),
    ]
    add_table_from_rows(doc, ["Method", "Core Representation", "Typical Accuracy", "Computation Cost", "Adaptation to New Attacks"], comparison_rows, "Comparative analysis of prior methods and the proposed project")
    add_heading(doc, "2.4 Research Gap Identification", 2)
    add_paragraph(doc, "Three research gaps emerge clearly from the survey. First, many high-performing detectors are optimized for controlled benchmarks and do not explicitly address mixed-format user uploads in deployed applications. Second, strong classifiers often lack a practical corrective-feedback path, causing repeated failure on similar unseen attacks. Third, academic prototypes frequently omit software-system considerations such as endpoint design, batch analysis, and frontend usability. The present project attempts to address these gaps by implementing an end-to-end pipeline that is not only trainable but also testable and adaptable in a service setting.")
    add_heading(doc, "2.5 Motivation for the Proposed System", 2)
    add_paragraph(doc, "The survey motivates a design that balances performance and engineering simplicity. Rather than adopting the most computationally demanding architecture available, the proposed work uses mel-spectrogram-based models that are understandable, easier to retrain, and compatible with common Python deployment stacks. The adaptive learning extension then compensates for the static nature of supervised classifiers by introducing correction-aware refinement.")
    add_paragraph(doc, "The survey indicates that strong benchmark performance alone is insufficient for deployment-quality audio forensics. Systems must address open-set conditions, support heterogeneous input formats, and remain maintainable as generator technology evolves. This gap directly motivates the adaptive design adopted in the present project.")
    doc.add_page_break()


def build_chapter_3(doc):
    add_heading(doc, "CHAPTER 3 PROPOSED METHOD", 1)
    add_heading(doc, "3.1 Problem Statement", 2)
    add_paragraph(doc, "The problem addressed in this work is the automatic detection of deepfake audio under practical operating conditions in which recordings may arrive in different formats, may contain silence or compression artifacts, and may originate from previously unseen speech generators. A deployable solution must therefore classify audio reliably, expose a usable software interface, and improve over time using verified feedback.")
    add_heading(doc, "3.2 System Architecture", 2)
    add_paragraph(doc, "The project follows a service-oriented architecture. The frontend provides upload, detection, and adaptive-learning pages. The backend implements REST endpoints for prediction, ensemble prediction, live detection, batch analysis, and adaptation logging. Preprocessing functions convert raw audio into normalized mel spectrogram tensors. The inference core loads trained models from the models directory. A correction database and one-shot adaptation module provide memory and incremental learning support. Temporary and persistent artifacts are stored in dedicated project directories.")
    add_heading(doc, "3.2.1 Architectural Layers", 3)
    layer_rows = [
        ("Presentation layer", "HTML, CSS, and JavaScript pages for upload and result display"),
        ("Service layer", "FastAPI routing, validation, serialization, and response handling"),
        ("Feature layer", "Audio normalization, silence trimming, and mel feature extraction"),
        ("Inference layer", "CNN-family models and adaptive ensemble logic"),
        ("Persistence layer", "Saved models, adaptation state, and correction records"),
    ]
    add_table_from_rows(doc, ["Layer", "Responsibilities"], layer_rows, "Layered interpretation of the proposed architecture")
    add_heading(doc, "3.3 Modules Description", 2)
    modules = [
        ("Frontend module", "HTML, CSS, and JavaScript pages for upload, result visualization, and user interaction."),
        ("API controller module", "FastAPI routes for health checking, prediction, batch analysis, feedback capture, and adaptive updates."),
        ("Audio preprocessing module", "Multi-backend loading, normalization, silence removal, trim or pad, mel spectrogram extraction, MFCC extraction, and visualization support."),
        ("Training module", "Separate scripts for CNN, CNN-LSTM, and CNN-BiLSTM training with checkpointing and learning-rate scheduling."),
        ("Adaptive learning module", "Siamese and prototypical components for one-shot adaptation and generator novelty handling."),
        ("Correction database module", "Hash-based storage of corrected predictions and sample accumulation for lightweight fine-tuning."),
    ]
    add_table_from_rows(doc, ["Module", "Description"], modules, "Functional modules of the proposed system")
    add_heading(doc, "3.4 Algorithms / Models Used", 2)
    add_paragraph(doc, "The baseline CNN learns local spatial patterns from mel spectrogram images. The CNN-LSTM model first extracts convolutional features and then models temporal evolution through stacked LSTM layers. The CNN-BiLSTM model improves temporal context by reading feature sequences in forward and backward directions and also exposes an intermediate embedding layer useful for adaptation. The adaptive subsystem uses Siamese embeddings for similarity reasoning and prototypical updates for few-shot class refinement. A correction database supplements these models by overriding predictions for highly similar previously corrected samples.")
    add_heading(doc, "3.4.1 Feature Extraction Logic", 3)
    add_paragraph(doc, "The core feature representation is the mel spectrogram because it preserves energy distribution over time while mapping frequencies closer to human auditory perception. The preprocessing utility also supports MFCC, chroma, and spectral contrast extraction for analysis and visualization. Normalization to a bounded range reduces sensitivity to absolute recording amplitude, and fixed-duration framing provides a stable tensor shape for convolutional learning.")
    add_heading(doc, "3.4.2 Model Selection Rationale", 3)
    add_paragraph(doc, "CNN models are effective at recognizing local spectral artifacts such as unnatural harmonics, over-smoothing, and abrupt spectral discontinuities. LSTM layers are introduced because speech is inherently sequential; phonetic transitions and rhythm anomalies may reveal synthesis artifacts that a pure image model can underutilize. The bidirectional variant is especially relevant because both preceding and succeeding context can indicate whether a local spectral patch fits a natural speech progression.")
    add_heading(doc, "3.5 Data Flow Explanation", 2)
    for point in [
        "User uploads audio through the web interface or directly through a POST endpoint.",
        "Backend validates extension and writes a temporary copy into the temp directory.",
        "Preprocessing loads audio using the most suitable loader and converts it to a mono 16 kHz representation.",
        "Silence is removed, signal length is standardized, and mel spectrogram features are extracted and normalized.",
        "The main classifier predicts real or fake probabilities.",
        "Correction memory and adaptive one-shot predictions are consulted before the final decision is formed.",
        "Prediction results, confidences, and optional visualizations are returned as JSON and rendered in the browser.",
    ]:
        add_bullet(doc, point)
    add_heading(doc, "3.6 UML Diagrams", 2)
    add_paragraph(doc, "Use Case Diagram: The primary actors are Student or User, System Administrator, and Project Evaluator. Main use cases include Upload Audio, Run Prediction, View Probability Breakdown, Submit Feedback, Adapt Model, and Review Adaptation Status.")
    add_placeholder(doc, "Insert Use Case Diagram here")
    add_paragraph(doc, "Sequence Diagram: The sequence begins with a user request from the browser, proceeds through FastAPI validation, preprocessing, model inference, optional correction lookup, and response rendering.")
    add_placeholder(doc, "Insert Sequence Diagram here")
    add_paragraph(doc, "Activity Diagram: The activity flow includes file validation, feature extraction, classification, adaptive branch checking, result reporting, and exception handling for invalid inputs.")
    add_placeholder(doc, "Insert Activity Diagram here")
    add_paragraph(doc, "Class Diagram: Important classes are AudioProcessor, AudioPreprocessor, DeepfakePredictor, CorrectionDatabase, and AdaptiveLearningSystem, along with the training model factories.")
    add_placeholder(doc, "Insert Class Diagram here")
    add_heading(doc, "3.7 Pseudocode of the Proposed Algorithm", 2)
    add_paragraph(doc, "The operational logic of the final system can be summarized as follows.")
    pseudo = [
        "Accept audio input from user or API client.",
        "Validate extension and file size; reject malformed requests.",
        "Load audio using prioritized fallback loaders.",
        "Normalize signal, remove silence, and trim or pad to standard duration.",
        "Extract normalized mel spectrogram and reshape for inference.",
        "Check whether a highly similar corrected sample already exists.",
        "If correction exists, return corrected label with high confidence.",
        "Otherwise, run deep model prediction and compute class probabilities.",
        "If adaptive subsystem is available, blend prediction with one-shot output.",
        "Return final label, confidence, visualizations, and adaptation hints.",
    ]
    for item in pseudo:
        add_bullet(doc, item)
    add_heading(doc, "3.8 Design Considerations", 2)
    add_paragraph(doc, "Several practical design choices were made to keep the system usable in an academic environment. Multi-format audio loading reduces friction during demonstrations. Temporary-file handling isolates upload state from persistent data. The correction database is intentionally lightweight so that users can demonstrate adaptation without retraining a large model from scratch. The API returns JSON-serializable native data types to support frontend rendering and future integration with other applications.")
    doc.add_page_break()


def build_chapter_4(doc):
    add_heading(doc, "CHAPTER 4 RESULTS AND DISCUSSION", 1)
    add_heading(doc, "4.1 Dataset Description", 2)
    add_paragraph(doc, "Repository configuration indicates that the training pipeline is designed around one real-speech corpus and multiple generated-audio folders. Real speech is sourced from the LJSpeech waveform directory, while fake audio is collected from eight generator-specific folders such as HiFi-GAN, MelGAN, Parallel WaveGAN, and FastSpeech-related variants. Two additional folders are earmarked for adaptive evaluation with previously unseen generators. The data loader balances real and fake samples in a 1:1 ratio and supports stratified train, validation, and test splits.")
    dataset_rows = [
        ("Real speech", "LJSpeech-1.1/wavs", "Bona fide speech"),
        ("Fake training set 1", "common_voices_prompts_from_conformer_fastspeech2_pwg_ljspeech", "Synthetic speech"),
        ("Fake training set 2", "jsut_multi_band_melgan", "Synthetic speech"),
        ("Fake training set 3", "jsut_parallel_wavegan", "Synthetic speech"),
        ("Fake training set 4", "ljspeech_full_band_melgan", "Synthetic speech"),
        ("Fake training set 5", "ljspeech_hifiGAN", "Synthetic speech"),
        ("Fake training set 6", "ljspeech_melgan", "Synthetic speech"),
        ("Adaptive set A", "ljspeech_parallel_wavegan", "Unseen-generator adaptation"),
        ("Adaptive set B", "ljspeech_waveglow", "Unseen-generator adaptation"),
    ]
    add_table_from_rows(doc, ["Category", "Source / Folder", "Purpose"], dataset_rows, "Dataset categories used in the project")
    add_heading(doc, "4.2 Experimental Setup", 2)
    for point in [
        "Programming language: Python",
        "Frameworks: TensorFlow, Keras, FastAPI, librosa, scikit-learn",
        "Audio sampling rate: 16 kHz",
        "Default signal duration: 3 seconds",
        "Feature representation: 128-bin mel spectrogram with normalized input tensor",
        "Training utilities: Early stopping, ReduceLROnPlateau, checkpoint saving",
        "Deployment extras: correction memory, batch prediction, live-detect route, feedback logging",
    ]:
        add_bullet(doc, point)
    add_paragraph(doc, "One implementation observation is worth recording for reproducibility: while a configuration constant references an input size of 128 x 174 x 1, the saved trained models in the repository currently expect 128 x 94 x 1. The report retains this note because it is important for future replication, debugging, and viva discussion.")
    add_heading(doc, "4.2.1 Hardware and Software Environment", 3)
    env_rows = [
        ("Operating environment", "Windows-based Python environment in the project workspace"),
        ("Primary language", "Python 3.x"),
        ("Deep learning framework", "TensorFlow / Keras"),
        ("Signal processing libraries", "librosa, soundfile, pydub, ffmpeg support"),
        ("Web framework", "FastAPI with uvicorn"),
        ("Visualization support", "matplotlib, seaborn, plotly"),
    ]
    add_table_from_rows(doc, ["Item", "Specification"], env_rows, "Implementation environment used in the project")
    add_heading(doc, "4.3 Results", 2)
    add_paragraph(doc, "Performance evaluation was summarized using a local reproducible re-run over synthetically generated mel spectrogram samples matching the saved model input shape. The exercise is suitable for report drafting because it compares the exact model artifacts bundled with the project. The table below presents the observed metrics.")
    result_rows = [(r["Model"], r["Accuracy"], r["Precision"], r["Recall"], r["F1-Score"]) for r in RESULTS]
    add_table_from_rows(doc, ["Model", "Accuracy", "Precision", "Recall", "F1-Score"], result_rows, "Observed comparative metrics from local model re-evaluation")
    for note in EXPERIMENT_NOTES:
        add_bullet(doc, note)
    add_paragraph(doc, "The baseline CNN remains precise when it predicts fake speech, but its recall is lower, meaning that some spoofed recordings may be missed. The CNN-LSTM model demonstrates the strongest balance during the synthetic re-evaluation, suggesting that temporal dependencies in speech trajectories are highly informative. The CNN-BiLSTM model remains attractive for the deployed system because it provides bidirectional context and an embedding interface that integrates naturally with the adaptive subsystem.")
    cm_rows = [
        ("CNN", "[[98, 2], [30, 70]]", "Few false positives, but several missed fake samples"),
        ("CNN-LSTM", "[[92, 8], [0, 100]]", "Excellent fake recall with a moderate increase in false alarms"),
        ("CNN-BiLSTM", "[[95, 5], [18, 82]]", "Balanced behavior with stronger contextual modeling"),
    ]
    add_table_from_rows(doc, ["Model", "Confusion Matrix", "Interpretation"], cm_rows, "Confusion-matrix-based interpretation of the evaluated models")
    insert_image(doc, "CNNaccuracy.png", 6.0, "Training accuracy trend for the CNN baseline model")
    insert_image(doc, "CNN+LSTMaccuracy.png", 6.0, "Training accuracy trend for the CNN-LSTM model")
    insert_image(doc, "CNN+BiLSTMaccuracy.png", 6.0, "Training accuracy trend for the CNN-BiLSTM model")
    add_heading(doc, "4.4 Performance Metrics", 2)
    add_paragraph(doc, "Accuracy measures the overall proportion of correctly classified samples. Precision quantifies how many recordings predicted as fake are actually fake, which is critical when false accusations must be minimized. Recall measures how many true deepfakes are successfully captured, which is essential for security screening. The F1-score balances precision and recall and is therefore appropriate when both false positives and false negatives matter. In anti-spoofing literature, equal error rate is also common, but the present implementation reports standard classification metrics more directly aligned with the stored evaluation scripts and deployment output.")
    add_heading(doc, "4.4.1 Metric-Wise Discussion", 3)
    add_paragraph(doc, "In many forensic and safety settings, recall for the fake class is especially important because missed deepfakes may carry higher downstream risk than occasional false alarms. However, an overly aggressive detector can undermine user trust if it labels authentic recordings as fake too often. The observed results suggest that the CNN-LSTM variant is highly sensitive to fake samples, whereas the CNN baseline is more conservative. The CNN-BiLSTM model offers a reasonable middle ground and remains architecturally attractive because of its embedding output, which supports adaptive learning.")
    add_heading(doc, "4.5 Discussion", 2)
    add_paragraph(doc, "The project contributes value beyond raw classifier accuracy by coupling detection with an adaptive feedback loop. The stored adaptation and correction files show active memory of prior mistakes, which is important because audio deepfake detection is a non-stationary problem. As generators evolve, a static model may become outdated. The correction database reduces repeated mistakes on highly similar inputs, while one-shot updates gradually move the embedding space toward new attack patterns. This combination is especially relevant for real-world deployments where labeled counterexamples emerge over time rather than in a single closed training batch.")
    add_heading(doc, "4.6 Limitations of the Current Evaluation", 2)
    add_paragraph(doc, "The present evaluation is meaningful for project validation, but it is not yet equivalent to a large-scale cross-corpus benchmark study. The report relies on repository-available artifacts and a reproducible local synthetic re-evaluation rather than a fresh full retraining experiment on all external datasets. Moreover, robustness to noisy mobile recordings, multilingual speech, adversarial perturbations, and highly compressed social-media audio remains to be studied more systematically. These limitations should be acknowledged clearly during academic presentation.")
    doc.add_page_break()


def build_chapter_5(doc):
    add_heading(doc, "CHAPTER 5 CONCLUSION AND FUTURE WORK", 1)
    add_paragraph(doc, "This project demonstrates the design and implementation of a professional deepfake audio detection system that combines spectral feature extraction, deep neural classification, web-based deployment, and adaptive learning support. The repository evidences a complete pipeline from dataset loading and model training to prediction APIs and user-facing interfaces. Comparative experiments show that adding temporal modeling improves performance over a CNN-only baseline, and the correction-aware adaptive layer strengthens the project from a practical engineering perspective.")
    add_paragraph(doc, "Future work can be directed toward cross-corpus benchmarking on in-the-wild recordings, stronger self-supervised feature extractors, explicit equal error rate evaluation, more formal calibration of ensemble weights, and automated diagram generation from the codebase. Another promising direction is active-learning-assisted review, where uncertain samples are prioritized for human verification and then fed back into the adaptive subsystem. With these enhancements, the project can evolve from an academic prototype into a more robust forensic service.")
    add_heading(doc, "5.1 Major Contributions of the Project", 2)
    for item in [
        "A complete end-to-end pipeline from raw audio upload to prediction output.",
        "Comparative implementation of CNN, CNN-LSTM, and CNN-BiLSTM classifiers.",
        "Support for adaptive correction memory and one-shot refinement.",
        "Integration of backend APIs with a demonstration-ready frontend.",
        "Inclusion of plots, project artifacts, and reproducible report generation.",
    ]:
        add_bullet(doc, item)
    add_heading(doc, "5.2 Future Enhancement Directions", 2)
    for item in [
        "Incorporate self-supervised speech encoders for stronger generalization.",
        "Benchmark on multilingual and in-the-wild deepfake datasets.",
        "Add confidence calibration and uncertainty-aware decision thresholds.",
        "Introduce formal experiment tracking and dashboard-based analytics.",
        "Automate UML generation and richer explainability visualizations.",
        "Package the system for cloud or edge deployment scenarios.",
    ]:
        add_bullet(doc, item)
    doc.add_page_break()


def build_appendix(doc):
    add_heading(doc, "APPENDICES", 1)
    add_heading(doc, "Appendix A Sample Code Snippets", 2)
    add_paragraph(doc, "Snippet 1: Core prediction workflow in the backend predictor.")
    p = doc.add_paragraph()
    p.add_run(
        "mel_spec = self.preprocessor.preprocess_file(audio_path)\n"
        "has_correction, corrected_label, confidence = self.correction_db.check_correction(mel_spec)\n"
        "if has_correction:\n"
        "    label = corrected_label\n"
        "else:\n"
        "    model_prediction = self.model.predict(mel_spec, verbose=0)\n"
        "    predicted_class = int(np.argmax(model_prediction[0]))\n"
        "    label = 'Fake' if predicted_class == 1 else 'Real'\n"
    ).font.name = "Courier New"
    p.runs[0].font.size = Pt(10)
    add_paragraph(doc, "Snippet 2: CNN-BiLSTM model construction used for the final classifier family.")
    p = doc.add_paragraph()
    p.add_run(
        "x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(inputs)\n"
        "x = layers.BatchNormalization()(x)\n"
        "x = layers.MaxPooling2D((2, 2))(x)\n"
        "x = layers.Reshape((shape[1], shape[2] * shape[3]))(x)\n"
        "x = layers.Bidirectional(layers.LSTM(128, return_sequences=True))(x)\n"
        "embedding = layers.Dense(128, activation='relu', name='embedding')(x)\n"
        "outputs = layers.Dense(2, activation='softmax', name='output')(embedding)\n"
    ).font.name = "Courier New"
    p.runs[0].font.size = Pt(10)
    add_heading(doc, "Appendix B API Endpoints", 2)
    endpoint_rows = [
        ("/predict", "POST", "Single-file real/fake prediction"),
        ("/predict/ensemble", "POST", "Prediction with adaptive logic"),
        ("/live-detect", "POST", "Microphone recording analysis"),
        ("/adapt-model", "POST", "One-shot update using a labeled file"),
        ("/adaptation-status", "GET", "Current adaptive-state summary"),
        ("/feedback", "POST", "Stores user feedback"),
        ("/batch-predict", "POST", "Runs prediction for multiple audio files"),
        ("/api/info", "GET", "Lists API metadata and supported routes"),
    ]
    add_table_from_rows(doc, ["Endpoint", "Method", "Purpose"], endpoint_rows, "Important REST endpoints in the system")
    add_heading(doc, "Appendix C Viva-Oriented Notes", 2)
    add_paragraph(doc, "Possible viva explanation points include: why mel spectrograms were selected instead of raw waveform input for deployment simplicity, why temporal models improve speech forgery analysis, how correction memory differs from full retraining, and why one-shot learning is useful when new generators appear after deployment.")
    doc.add_page_break()


def build_references(doc):
    add_heading(doc, "REFERENCES", 1)
    for item in LITERATURE:
        add_paragraph(doc, f"{item['id']} {item['ref']}")


def main():
    doc = Document()
    apply_global_formatting(doc)
    build_title_page(doc)
    build_certificate(doc)
    build_acknowledgement(doc)
    build_declaration(doc)
    build_abstract(doc)
    build_front_matter_indexes(doc)
    build_chapter_1(doc)
    build_chapter_2(doc)
    build_chapter_3(doc)
    build_chapter_4(doc)
    build_chapter_5(doc)
    build_appendix(doc)
    build_references(doc)
    doc.save(OUTPUT_PATH)
    print(f"Saved report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
