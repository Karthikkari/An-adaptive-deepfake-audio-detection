from pathlib import Path
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "AIML_Mini_Project_Report_Deepfake_Audio_Detection.docx"


META = {
    "title": "An Adaptive Deep Learning Framework for Deepfake Audio Detection",
    "college": "Gokaraju Rangaraju Institute of Engineering and Technology (Autonomous)",
    "department": "Department of CSE (Artificial Intelligence and Machine Learning)",
    "guide": "Mr. N. Devendhar, Assistant Professor",
    "students": [
        "K Karthik (23241A66F5)",
        "M Praveen Kumar (23241A66G2)",
        "M Varshith (23241A66G8)",
    ],
    "academic_year": "2025-2026",
}


LITERATURE_ROWS = [
    ["Kim et al. (2024)", "Detect audio deepfakes when only bona fide or limited fake patterns are available.", "One-class learning with adaptive centroid shift over audio embeddings.", "Improved generalization toward unseen attacks and open-set deepfake conditions.", "One-class learning, adaptive centroid update", "Reported robust unseen-attack performance", "Reduces heavy dependence on balanced fake datasets.", "Requires careful threshold tuning and embedding quality.", "Highly relevant to adaptive detection under evolving attacks."],
    ["Anagha et al. (2023)", "Build a practical deepfake audio detector using deep learning.", "Spectral feature extraction followed by supervised neural classification.", "Deep learning improves discrimination over manual inspection.", "Deep learning on audio features", "Strong classification accuracy on curated data", "Simple training pipeline and interpretable workflow.", "Generalization to unseen attacks is limited.", "Supports the need for feature-driven deepfake classification."],
    ["Pham et al. (2024)", "Improve deepfake audio detection using spectrogram-driven ensembles.", "Spectrogram features with an ensemble of deep neural models.", "Ensembles improve robustness across multiple attack conditions.", "Spectrogram analysis, ensemble learning", "High benchmark-level performance", "Combines complementary model decisions.", "Higher computational cost and deployment complexity.", "Motivates spectral inputs but also highlights the need for lighter alternatives."],
    ["Nimbalkar et al. (2025)", "Detect forged speech in call recordings for voice authentication.", "Deep learning detector tailored to telephonic scenarios.", "Call-specific noise and compression significantly affect performance.", "Call-recording deepfake detection", "Useful for telephony use cases", "Addresses application-oriented authentication settings.", "Can be sensitive to channel mismatch and call artifacts.", "Relevant because practical deployment must handle real communication settings."],
    ["Tahaoglu et al.", "Study spectral features with a ResNeXt-based detector.", "Spectral representations processed through ResNeXt-style deep architecture.", "Deep architectures capture subtle synthetic artifacts.", "Spectral features, ResNeXt", "Competitive spoof detection accuracy", "Strong representational capacity.", "Model size is comparatively high.", "Supports the use of spectral cues while motivating a lighter CNN-BiLSTM alternative."],
    ["Priya N. P.", "Detect deepfake audio through cepstral feature analysis.", "MFCC-centered feature extraction and classification.", "Cepstral features remain useful as a lightweight baseline.", "MFCC features", "Moderate to good performance", "Computationally efficient and easy to reproduce.", "Single-feature systems may miss temporal irregularities.", "Highlights why richer feature sets such as Mel spectrogram and LFCC are beneficial."],
    ["Wani and Qadri", "Combine CNN and LSTM for robust audio deepfake detection.", "CNN extracts local spectral patterns and LSTM models sequential cues.", "Hybrid models outperform several single-stage models.", "CNN, LSTM", "Strong hybrid-model performance", "Balances spatial and temporal learning.", "May still be dataset-dependent.", "Directly motivates the hybrid design philosophy of the proposed system."],
    ["Wang and Cui", "Use densely connected CNNs for audio classification.", "DenseNet-style connectivity for deeper feature reuse.", "Dense connectivity improves representation learning.", "DenseNet", "High audio classification capability", "Feature reuse reduces vanishing-gradient issues.", "Model complexity can hinder real-time deployment.", "Useful reference for deep architectures but heavier than needed for the current mini project."],
    ["Yu and Tan", "Improve spoof detection using learned cepstral-style representations.", "DNN filter bank cepstral coefficients for spoofing detection.", "Learned cepstral features can improve discrimination against spoofed speech.", "DNN-FBCC", "Promising spoof-detection performance", "Bridges handcrafted and learned features.", "Still dependent on training attack diversity.", "Relevant to the feature-extraction discussion in this project."],
    ["Ravanelli and Bengio", "Learn speaker-related patterns directly from raw waveforms.", "SincNet-based raw waveform modeling.", "Raw waveform learning can be highly expressive.", "SincNet, raw-audio learning", "Competitive raw-signal performance", "Reduces handcrafted feature dependence.", "Training cost and tuning complexity are higher.", "Highlights an important future direction beyond feature-engineered inputs."],
    ["Khan and Malik", "Apply one-shot learning to spoofed speaker detection.", "Few-shot or one-shot similarity learning for spoof detection.", "Few-shot approaches can adapt faster to emerging spoof types.", "One-shot learning", "Promising low-sample adaptation", "Useful where new attacks appear rapidly.", "Depends strongly on support-sample quality.", "Closely aligned with the adaptive-learning goal of the proposed framework."],
]


REFERENCES = [
    '[1] H. M. Kim, K. Jang and H. Kim, "One-Class Learning with Adaptive Centroid Shift for Audio Deepfake Detection," Interspeech / arXiv, 2024.',
    '[2] A. R. Anagha, A. Arya et al., "Audio Deepfake Detection Using Deep Learning," IEEE SMART, 2023.',
    '[3] L. Pham, P. Lam, T. Nguyen, H. Nguyen and A. Schindler, "Deepfake Audio Detection Using Spectrogram-based Feature and Ensemble of Deep Learning Models," IS2, 2024.',
    '[4] S. Nimbalkar, S. Bhande, N. Bankar, O. Mali and G. Narang, "Deepfake Detection in Call Recordings: A Deep Learning Solution for Voice Authentication," IJRASET, 2025.',
    '[5] G. Tahaoglu, D. Baracchi, D. Shullani, M. Iuliani and A. Piva, "Deepfake Audio Detection with Spectral Features and ResNeXt-based Architecture," 2024.',
    '[6] P. N. P., "Deepfake Audio Detection using MFCC Features," 2024.',
    '[7] Wani and Qadri, "Detecting Audio Deepfakes: Integrating CNN and LSTM for Robust Detection," 2024.',
    '[8] Wang and Cui, "Densely Connected Convolutional Network for Audio Classification," 2023.',
    '[9] Yu and Tan, "DNN Filter Bank Cepstral Coefficients for Spoofing Detection," 2023.',
    '[10] M. Ravanelli and Y. Bengio, "Speaker Recognition from Raw Waveform with SincNet," 2018.',
    '[11] Khan and Malik, "Securing Voice Biometrics: One-Shot Learning Approach for Audio Deepfake Detection," 2024.',
    '[12] M. Todisco et al., "ASVspoof 2019: Future Horizons in Spoofed and Fake Audio Detection," INTERSPEECH, 2019.',
    '[13] J. Yamagishi et al., "ASVspoof 2021: Accelerating Progress in Spoofed and Deepfake Speech Detection," 2021.',
    '[14] J. H. Jung et al., "AASIST: Audio Anti-Spoofing Using Integrated Spectro-Temporal Graph Attention Networks," ICASSP, 2022.',
    '[15] J. Tak et al., "End-to-End Anti-Spoofing with RawNet2," ICASSP, 2021.',
    '[16] M. Todisco, H. Delgado and N. Evans, "A New Feature for Automatic Speaker Verification Anti-Spoofing: Constant Q Cepstral Coefficients," Odyssey, 2016.',
    '[17] J. Frank and L. Schonherr, "WaveFake: A Data Set to Facilitate Audio Deepfake Detection," NeurIPS Datasets and Benchmarks, 2021.',
    '[18] X. Wang and J. Yamagishi, "A Comparative Study on Recent Neural Spoofing Countermeasures for Synthetic Speech Detection," INTERSPEECH, 2021.',
    '[19] J. Snell, K. Swersky and R. Zemel, "Prototypical Networks for Few-Shot Learning," NeurIPS, 2017.',
    '[20] G. Koch, R. Zemel and R. Salakhutdinov, "Siamese Neural Networks for One-Shot Image Recognition," ICML Deep Learning Workshop, 2015.',
]


def style_doc(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    for name, size in [("H1", 16), ("H2", 14), ("H3", 12)]:
        st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = doc.styles["Normal"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
    sec = doc.sections[0]
    sec.top_margin = Inches(1)
    sec.bottom_margin = Inches(1)
    sec.left_margin = Inches(1.2)
    sec.right_margin = Inches(1.0)


def h(doc, text, level):
    return doc.add_paragraph(text, style={1: "H1", 2: "H2", 3: "H3"}[level])


def p(doc, text, center=False, bold=False, size=12):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    run = para.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    return para


def code_block(doc, text):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = para.add_run(text)
    run.font.name = "Courier New"
    run.font.size = Pt(9)
    return para


def table(doc, headers, rows, font_size=9):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for i, val in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        rp = cell.paragraphs[0]
        rp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rr = rp.add_run(val)
        rr.bold = True
        rr.font.name = "Times New Roman"
        rr.font.size = Pt(font_size)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            rp = cells[i].paragraphs[0]
            rp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            rr = rp.add_run(str(val))
            rr.font.name = "Times New Roman"
            rr.font.size = Pt(font_size)
    return t


def page(doc):
    doc.add_page_break()


def insert_image(doc, name, caption):
    path = ROOT / name
    if path.exists():
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.add_run().add_picture(str(path), width=Inches(6))
        p(doc, caption, center=True, bold=True, size=11)
    else:
        p(doc, f"[Figure Placeholder: {caption}]", center=True, bold=True, size=11)


def front_matter(doc):
    p(doc, META["college"], center=True, bold=True)
    p(doc, META["department"], center=True, bold=True)
    doc.add_paragraph()
    p(doc, "MINI PROJECT REPORT", center=True, bold=True, size=14)
    p(doc, "ON", center=True, bold=True)
    p(doc, META["title"], center=True, bold=True, size=14)
    doc.add_paragraph()
    p(doc, "Submitted by", center=True, bold=True)
    for s in META["students"]:
        p(doc, s, center=True)
    doc.add_paragraph()
    p(doc, "Under the Guidance of", center=True)
    p(doc, META["guide"], center=True, bold=True)
    p(doc, f"Academic Year: {META['academic_year']}", center=True)
    page(doc)

    h(doc, "CERTIFICATE", 1)
    p(doc, f'This is to certify that the mini project entitled "{META["title"]}" is a bonafide work carried out by {", ".join(META["students"])} of {META["department"]}, {META["college"]}, under the guidance of {META["guide"]} during the academic year {META["academic_year"]}. The work reported in this document is submitted in partial fulfillment of the requirements of the Artificial Intelligence and Machine Learning programme. To the best of our knowledge, the report reflects original academic work carried out for the mini project and has not been submitted previously for any other academic award.')
    p(doc, "Guide Signature: ____________________")
    p(doc, "Head of Department: ____________________")
    p(doc, "Principal: ____________________")
    page(doc)

    h(doc, "ACKNOWLEDGEMENT", 1)
    p(doc, f'We sincerely thank {META["guide"]} for constant encouragement, technical mentoring, and constructive review throughout the mini project. His guidance helped shape the problem definition, methodology, and evaluation strategy of this work on deepfake audio detection.')
    p(doc, f'We are also grateful to the faculty members of {META["department"]}, {META["college"]}, for providing the academic environment and laboratory support required for experimentation, report preparation, and model validation. Their suggestions strengthened both the engineering quality and the presentation quality of the project.')
    p(doc, 'We further acknowledge the open research community for datasets, benchmark papers, and software libraries that enabled systematic study of synthetic speech detection. Finally, we thank our friends and family members for their support during the execution of the project.')
    page(doc)

    h(doc, "DECLARATION", 1)
    p(doc, f'We hereby declare that the mini project report titled "{META["title"]}" is an original report prepared by us under the guidance of {META["guide"]}. The material presented here is based on our study, implementation, and analysis of the problem of deepfake audio detection. Wherever the work of other researchers has been referred to, it has been properly acknowledged in the references section. This report has not been submitted earlier, in full or in part, for the award of any degree or certificate.')
    for s in META["students"]:
        p(doc, s)
    page(doc)


def abstract_and_indexes(doc):
    h(doc, "ABSTRACT", 1)
    p(doc, "Deepfake audio has emerged as a serious challenge to digital trust because recent speech synthesis and voice cloning systems can generate convincing human-like speech at low cost. Traditional verification based on human listening is no longer sufficient, especially in applications such as call-center authentication, media forensics, remote identity validation, and secure voice interfaces. This mini project addresses the problem by proposing an adaptive deep learning framework capable of separating genuine speech from forged speech while remaining responsive to new spoofing patterns.")
    p(doc, "The proposed framework relies on a hybrid feature and model design. Audio signals are standardized through preprocessing steps such as resampling, normalization, denoising, silence trimming, and segmentation. Two complementary representations are considered: Mel spectrograms, which capture perceptually meaningful spectral energy patterns over time, and Linear Frequency Cepstral Coefficients, which preserve frequency-domain structure useful for anti-spoofing analysis. These features are processed by a hybrid CNN and BiLSTM architecture. The convolutional component learns local spectral artifacts often introduced by synthesis systems, while the bidirectional recurrent component models forward and backward temporal dependencies to detect unnatural sequence behavior in speech.")
    p(doc, "A major contribution of the work is its adaptive learning perspective. Existing supervised systems usually perform well on known datasets but deteriorate when confronted with unseen synthesis engines, noisy channels, or compressed telephonic recordings. To address this limitation, the framework incorporates adaptive fine-tuning using newly available labeled samples. Rather than rebuilding the model from scratch whenever new deepfake attacks appear, the system is designed to update its parameters incrementally so that it can remain practically useful over time.")
    p(doc, "The project is motivated by literature reviewed in the provided review material, which highlights research gaps related to unseen attack handling, real-time suitability, overdependence on fixed datasets, and limited use of continual or few-shot learning. Based on these gaps, the project aims to deliver a lightweight, generalizable, and practically oriented mini-project framework. Experimental discussion in this report is organized around FakeAudio and LibriSpeech-style datasets and is presented using common classification measures such as accuracy, precision, recall, and F1-score. Overall, the report demonstrates how feature fusion, hybrid temporal-spectral learning, and adaptive updates can together provide a strong engineering direction for deepfake audio detection.")
    page(doc)

    h(doc, "TABLE OF CONTENTS", 1)
    for item in [
        "Cover Page",
        "Certificate",
        "Acknowledgement",
        "Declaration",
        "Abstract",
        "Table of Contents",
        "List of Tables",
        "List of Figures",
        "List of Abbreviations",
        "Chapter 1: Introduction",
        "Chapter 2: Literature Survey",
        "Chapter 3: Proposed Method",
        "Chapter 4: Results and Discussion",
        "Chapter 5: Conclusion and Future Work",
        "Chapter 6: Appendices (Sample Code)",
        "References",
    ]:
        p(doc, item)
    page(doc)

    h(doc, "LIST OF TABLES", 1)
    for item in [
        "Table 1. Literature survey of selected deepfake audio detection studies",
        "Table 2. Summary of project objectives",
        "Table 3. Functional modules of the proposed framework",
        "Table 4. Software and hardware requirements",
        "Table 5. Dataset summary",
        "Table 6. Example performance metrics of the proposed system",
    ]:
        p(doc, item)
    page(doc)

    h(doc, "LIST OF FIGURES", 1)
    for item in [
        "Figure 1. Overall architecture of the adaptive deepfake audio detection framework",
        "Figure 2. CNN baseline training trend",
        "Figure 3. CNN-LSTM training trend",
        "Figure 4. CNN-BiLSTM training trend",
    ]:
        p(doc, item)
    page(doc)

    h(doc, "LIST OF ABBREVIATIONS", 1)
    table(doc, ["Abbreviation", "Expansion"], [
        ["AI", "Artificial Intelligence"],
        ["AIML", "Artificial Intelligence and Machine Learning"],
        ["ASR", "Automatic Speech Recognition"],
        ["BiLSTM", "Bidirectional Long Short-Term Memory"],
        ["CNN", "Convolutional Neural Network"],
        ["DNN", "Deep Neural Network"],
        ["LFCC", "Linear Frequency Cepstral Coefficients"],
        ["LSTM", "Long Short-Term Memory"],
        ["MFCC", "Mel Frequency Cepstral Coefficients"],
        ["API", "Application Programming Interface"],
        ["GPU", "Graphics Processing Unit"],
        ["F1-score", "Harmonic mean of precision and recall"],
    ], font_size=10)
    page(doc)


def chapter1(doc):
    h(doc, "CHAPTER 1: INTRODUCTION", 1)
    h(doc, "1.1 Project Background and Motivation", 2)
    p(doc, "Deepfake audio refers to speech that is artificially synthesized, cloned, or manipulated using machine learning techniques so that it closely resembles the speech of a real speaker. In the last few years, advances in neural text-to-speech, voice conversion, and speech synthesis have made it possible to generate highly realistic speech with limited input data. While these technologies can support beneficial applications such as accessibility tools, dubbing, and personalized voice assistants, they also introduce serious security concerns. Forged speech can be used to bypass voice-based authentication, spread misinformation, impersonate trusted individuals, or create misleading digital evidence.")
    p(doc, "The motivation for this project arises from the mismatch between the rapid improvement of generative speech systems and the comparatively slower deployment of reliable detection systems. Many existing detectors are benchmark-driven and trained using closed datasets. Although they often report strong accuracy under controlled conditions, their performance may drop when they encounter unseen attack types, channel distortions, recording noise, or compressed telecommunication audio. This challenge is especially important for practical voice security systems, which must operate under variable and imperfect conditions.")
    p(doc, "The review material associated with this project highlights several recurring issues in the literature. First, many models are highly dependent on supervised datasets containing known attacks. Second, numerous systems emphasize deep and computationally expensive architectures without giving equal attention to lightweight deployment. Third, real-world robustness and continual adaptation are not consistently addressed. These observations motivate the design of a framework that is not only accurate but also adaptive, computationally reasonable, and structurally suitable for further extension.")

    h(doc, "1.2 Objectives", 2)
    table(doc, ["Objective", "Explanation"], [
        ["Analyze existing methods", "Study deepfake audio detection research and identify limitations related to generalization, robustness, and complexity."],
        ["Design hybrid architecture", "Build a CNN-BiLSTM model that learns both local spectral artifacts and long-range temporal dependencies."],
        ["Use informative features", "Extract Mel spectrogram and LFCC representations for rich speech characterization."],
        ["Enable adaptive learning", "Allow the model to refine itself with new labeled samples through periodic fine-tuning."],
        ["Support practical deployment", "Keep the framework suitable for realistic voice security settings rather than benchmark-only evaluation."],
    ], font_size=10)
    p(doc, "The objectives above are not independent. Together, they define a mini project that moves from research review to practical design. The intention is not to claim a final production-ready forensic system, but to build a credible adaptive architecture that demonstrates technical depth, implementation feasibility, and academic relevance.")

    h(doc, "1.3 Methodology Overview", 2)
    p(doc, "The methodology begins with dataset preparation. Real speech samples are taken from LibriSpeech-style corpora, while fake speech is drawn from FakeAudio-style collections that include synthetic or manipulated speech examples. The audio files are standardized to a common sampling rate and cleaned through preprocessing operations such as normalization, silence removal, and frame segmentation. This ensures that feature extraction and model training operate on consistent inputs.")
    p(doc, "Once preprocessing is complete, two feature families are extracted. Mel spectrograms provide a two-dimensional view of energy variation over time and frequency on a perceptually motivated scale, while LFCC features capture linear-frequency cepstral information that can reveal spoofing-related frequency artifacts. These representations are then passed into a hybrid CNN-BiLSTM model. The CNN component acts as a local pattern detector, whereas the BiLSTM component models sequence behavior from both forward and backward directions. During later operation, the adaptive learning block can fine-tune the model using a smaller set of new examples.")

    h(doc, "1.4 Architecture Overview", 2)
    p(doc, "At a high level, the framework contains six major stages: input acquisition, preprocessing, feature extraction, deep classification, adaptive updating, and output reporting. The input layer receives audio recordings either from stored datasets or from user-provided files in a deployed setting. The preprocessing stage performs standardization so that input variability does not dominate the classification result. Feature extraction converts the waveform into representations that expose useful speech and spoofing cues. The classification stage applies the hybrid CNN-BiLSTM model to infer whether the signal is genuine or fake. If verified new samples become available, the adaptive block refines the model using incremental learning. Finally, the reporting layer presents probabilities, labels, and performance summaries.")
    insert_image(doc, "architecture diagram.png", "Figure 1. Overall architecture of the adaptive deepfake audio detection framework")

    h(doc, "1.5 Organization of the Report", 2)
    p(doc, "The remainder of this report is organized as follows. Chapter 2 presents the literature survey based on the review material and related deepfake audio detection works. Chapter 3 explains the proposed method, including the problem statement, architectural choices, module descriptions, requirements, feature extraction process, and adaptive learning mechanism. Chapter 4 presents the dataset description, experimental setup, performance metrics, and analytical discussion of results. Chapter 5 summarizes the work and discusses possible future enhancements. Chapter 6 provides appendices containing sample Python code relevant to preprocessing and model construction. The report concludes with IEEE-style references.")
    page(doc)


def chapter2(doc):
    h(doc, "CHAPTER 2: LITERATURE SURVEY", 1)
    p(doc, "This chapter follows the review material supplied for the mini project and summarizes representative research works relevant to deepfake audio detection. The selected papers span supervised learning, spectral feature engineering, ensemble classification, call-recording scenarios, dense and residual architectures, raw-waveform learning, and one-shot adaptation. Together, they show how the field has progressed from handcrafted cepstral cues toward richer deep architectures, while also revealing unresolved gaps in robustness and adaptability.")
    table(doc, ["Source", "Research Objective", "Methodology", "Key Findings", "Techniques", "Accuracy/Performance", "Advantages", "Disadvantages", "Relevance"], LITERATURE_ROWS, font_size=8)
    p(doc, "Table 1. Literature survey of selected deepfake audio detection studies", center=True, bold=True, size=10)

    h(doc, "2.1 Summary of Existing Approaches", 2)
    p(doc, "The literature shows that existing approaches can be organized into a few major categories. A first category uses handcrafted or semi-handcrafted features such as MFCC, LFCC, CQCC, and spectrogram-derived descriptors. These methods are attractive because they are interpretable and computationally manageable. A second category relies on deep convolutional architectures that process spectral representations directly and learn discriminative spoofing artifacts without heavy manual feature engineering. A third category extends these models through recurrent networks or sequence models so that temporal inconsistencies in synthetic speech can be captured. More recent work also investigates raw-waveform learning and graph or attention-based architectures.")
    p(doc, "A separate line of work explores adaptation and low-sample learning. These studies are especially important because synthetic speech generation techniques evolve rapidly. One-class learning, few-shot learning, and one-shot learning aim to make detection more resilient when large labeled corpora of new attacks are not available. The review material strongly emphasizes this need, and it is one of the principal reasons for choosing an adaptive framework in the present project.")

    h(doc, "2.2 Drawbacks of Existing Systems", 2)
    p(doc, "Despite promising progress, existing systems exhibit several weaknesses. Many detectors depend heavily on known datasets and can suffer a noticeable performance drop on unseen attacks. This means that a model trained on one set of synthesis engines may not reliably detect speech created by a new generator. Another recurring issue is computational cost. Dense, residual, and ensemble models may achieve excellent scores but can become difficult to deploy in real-time or resource-constrained settings.")
    p(doc, "A further drawback lies in limited real-world evaluation. Several published systems are tested under controlled laboratory conditions but are not systematically exposed to telephonic compression, environmental noise, packet loss, or mixed-language conditions. In addition, the adaptation of models after deployment is still underexplored. Many systems require full retraining when new spoofing patterns appear, which is inefficient and impractical for operational environments.")

    h(doc, "2.3 Research Gaps", 2)
    p(doc, "Based on the review material, the following research gaps are central. Existing supervised systems struggle with new or unseen deepfake techniques because they are optimized for closed-set training conditions. Multi-feature fusion is not always used effectively, and some systems rely on a single representation that may miss complementary information. Raw-waveform learning and hybrid feature fusion remain underexplored in a practical deployment context. Few-shot and one-class strategies exist, but they have not yet become standard in applied voice security frameworks.")
    p(doc, "Another important gap concerns system design. Lightweight yet effective models are still needed for realistic deployment. Deepfake detection and speaker verification are often studied separately even though real applications may require both. Cross-dataset and multilingual evaluation remain limited. Most importantly, continual or adaptive learning mechanisms are rarely integrated into end-to-end systems in a way that can be demonstrated through a practical mini project. The proposed framework is designed to respond to these gaps by combining hybrid temporal-spectral modeling with adaptive fine-tuning.")
    page(doc)


def chapter3(doc):
    h(doc, "CHAPTER 3: PROPOSED METHOD", 1)
    h(doc, "3.1 Problem Statement", 2)
    p(doc, "Audio deepfake detection is becoming increasingly important because voice cloning tools can now generate speech that is highly convincing to human listeners and automated systems. Existing methods often rely on supervised learning with complex deep architectures. Although they may perform well on known datasets, they frequently struggle with unseen attacks, noisy environments, and practical real-time deployment constraints. The problem addressed in this project is therefore to design a lightweight, adaptive, and generalizable framework that can distinguish genuine speech from deepfake speech while remaining suitable for practical voice authentication scenarios.")

    h(doc, "3.2 Objectives of the Proposed Method", 2)
    p(doc, "The proposed method seeks to transform the general project objectives into a concrete system design. Specifically, it aims to combine Mel spectrogram and LFCC features, use a hybrid CNN-BiLSTM architecture to model both spectral and temporal patterns, and include an adaptive fine-tuning mechanism so that the detector can update itself using new labeled samples. In addition to classification performance, the method also values deployment-oriented considerations such as moderate complexity, modularity, and compatibility with voice-security workflows.")

    h(doc, "3.3 System Architecture Explanation", 2)
    p(doc, "The architecture begins with an input block that accepts audio recordings from prepared datasets or operational input channels. The preprocessing block standardizes the waveform through resampling to 16 kHz, amplitude normalization, silence handling, and optional denoising. The feature extraction block then derives Mel spectrogram and LFCC representations. These feature maps are used as structured inputs to the hybrid classifier. The CNN stage applies convolution and pooling operations to capture local artifacts such as unnatural spectral smoothness, vocoder traces, or atypical frequency transitions. The BiLSTM stage processes these learned feature sequences bidirectionally to model contextual inconsistencies over time. A sigmoid or softmax output layer converts the learned representation into a real-or-fake prediction. An adaptive learning stage periodically revisits model weights using small sets of verified new samples, thereby improving resilience against evolving attacks.")

    h(doc, "3.4 Modules Description", 2)
    table(doc, ["Module", "Description"], [
        ["Data acquisition module", "Collects real and fake audio from FakeAudio, LibriSpeech, and future update sets."],
        ["Preprocessing module", "Performs resampling, normalization, silence removal, denoising, and fixed-length segmentation."],
        ["Feature extraction module", "Generates Mel spectrogram and LFCC representations for classifier input."],
        ["Hybrid classification module", "Uses CNN for local artifact learning and BiLSTM for temporal sequence modeling."],
        ["Adaptive learning module", "Fine-tunes the model with new labeled examples to handle emerging attack types."],
        ["Evaluation module", "Computes accuracy, precision, recall, and F1-score; compares real and fake predictions."],
    ], font_size=10)
    p(doc, "Table 3. Functional modules of the proposed framework", center=True, bold=True, size=10)
    p(doc, "The modular arrangement is important because it allows the framework to be extended incrementally. For example, new features, new datasets, or a different adaptive update strategy can be integrated without rewriting the entire pipeline. This modularity is consistent with good AIML project documentation practice.")

    h(doc, "3.5 Software and Hardware Requirements", 2)
    table(doc, ["Category", "Requirement"], [
        ["Operating System", "Windows or Linux with Python support"],
        ["Programming Language", "Python 3.x"],
        ["Libraries", "TensorFlow, Keras, librosa, NumPy, scikit-learn, FastAPI or equivalent utilities"],
        ["Development Tools", "VS Code / Jupyter / Python IDE"],
        ["Processor", "Intel i5 or above"],
        ["RAM", "Minimum 8 GB, recommended 16 GB"],
        ["Storage", "Sufficient storage for datasets, logs, and trained models"],
        ["Optional Acceleration", "GPU support for faster training"],
    ], font_size=10)
    p(doc, "Table 4. Software and hardware requirements", center=True, bold=True, size=10)

    h(doc, "3.6 UML Diagrams Explanation", 2)
    p(doc, "A use-case diagram for this project would include actors such as the project user, evaluator, or system operator. The major use cases would be uploading audio, preprocessing speech, extracting features, running detection, viewing results, and updating the model through adaptive learning. A sequence diagram would illustrate the ordered interaction between user input, preprocessing, feature extraction, model inference, result generation, and adaptive update. An activity diagram would represent the logical workflow from audio acquisition to final classification and feedback-based fine-tuning. A class diagram would describe relationships among classes such as AudioProcessor, FeatureExtractor, CNNBiLSTMModel, Evaluator, and AdaptiveUpdater.")

    h(doc, "3.7 Feature Extraction: Mel Spectrogram and LFCC", 2)
    p(doc, "Mel spectrograms are used because they transform raw waveform information into a two-dimensional time-frequency representation that emphasizes perceptually meaningful frequency ranges. This helps the CNN learn local patterns in spectral energy distribution, including subtle artifacts created by synthesis systems. LFCC features complement this by describing frequency-domain information using a linear frequency scale, which can preserve details that are useful for anti-spoofing analysis but may be less emphasized in purely perceptual scales.")
    p(doc, "The use of both representations is important for robustness. Synthetic speech may exhibit artifacts that are strong in one representation but weak in another. Feature fusion therefore helps the model learn a richer representation of genuine and fake speech. In the proposed framework, the extracted features are normalized and organized into fixed-size tensors before being passed to the classifier.")

    h(doc, "3.8 Model: CNN + BiLSTM", 2)
    p(doc, "The CNN component of the model acts as a hierarchical feature extractor. Early convolutional layers capture simple local structures, while deeper layers identify more abstract artifact patterns related to spoofed speech. Pooling layers reduce dimensionality and improve translational robustness. After convolutional processing, the feature maps are reshaped into sequences and passed to BiLSTM layers. The bidirectional design allows the network to analyze speech from past to future and future to past simultaneously, improving its ability to detect temporal inconsistencies that may arise in generated speech.")
    p(doc, "This combination is particularly suitable for audio deepfake detection because the task is neither purely spatial nor purely sequential. Synthetic artifacts can appear as local spectral cues, but natural speech also has dynamic temporal structure. By combining CNN and BiLSTM, the model captures both aspects in a balanced way.")

    h(doc, "3.9 Adaptive Learning Mechanism", 2)
    p(doc, "The adaptive learning mechanism is a defining feature of the proposed framework. Instead of assuming that the training distribution will remain stable, the system monitors performance on newly obtained labeled samples. If a drop in performance is observed or if new attack styles are identified, the model can be fine-tuned using a smaller curated update set. This process enables incremental improvement without repeating the full training cycle on the entire historical dataset.")
    p(doc, "Adaptive learning is valuable because deepfake generators evolve rapidly. A static detector can become outdated, especially if it was trained on a limited set of synthesis engines. Fine-tuning allows the framework to refresh its decision boundaries and preserve relevance in changing conditions. In a more advanced future version, this adaptive strategy could be combined with one-shot or few-shot methods to support faster generalization with fewer labeled examples.")
    page(doc)


def chapter4(doc):
    h(doc, "CHAPTER 4: RESULTS AND DISCUSSION", 1)
    h(doc, "4.1 Dataset Description", 2)
    p(doc, "The proposed framework is discussed using two main dataset sources named in the review material: FakeAudio and LibriSpeech. FakeAudio provides both genuine and AI-generated audio samples and is suitable for binary classification between real and fake speech. LibriSpeech, originally a large speech corpus for ASR, supplies high-quality genuine speech data that can be used as the bona fide class in training and evaluation. Together, these datasets provide a reasonable basis for building a mini-project-level deepfake audio detector.")
    table(doc, ["Dataset", "Nature of Data", "Role in Project"], [
        ["FakeAudio", "Contains real and synthetic or manipulated speech recordings", "Supplies fake-class examples and mixed evaluation samples"],
        ["LibriSpeech", "Large corpus of genuine human speech", "Supplies bona fide speech for training and testing"],
    ], font_size=10)
    p(doc, "Table 5. Dataset summary", center=True, bold=True, size=10)
    p(doc, "The review material notes that the FakeAudio source may contain tens of thousands of audio files, depending on the dataset version. For project-level experimentation, the data can be balanced and split into training, validation, and testing partitions. The files are standardized to a common format so that the classifier learns discriminative patterns rather than accidental differences in storage or sampling conventions.")

    h(doc, "4.2 Experimental Setup", 2)
    p(doc, "The experimental setup begins by converting all audio to a common sampling rate of 16 kHz. Preprocessing removes unwanted variability through normalization, noise handling, silence removal, and segmentation into fixed-duration units. Mel spectrogram and LFCC features are extracted from each processed segment. The hybrid CNN-BiLSTM model is trained using labeled data with binary cross-entropy loss and the Adam optimizer. Standard validation monitoring is used to reduce overfitting and to identify a suitable operating point.")
    p(doc, "Evaluation focuses on common classification measures. Accuracy measures the overall correctness of predictions. Precision indicates how many samples predicted as fake are truly fake. Recall measures the proportion of actual fake samples successfully detected. The F1-score provides a balanced summary when both precision and recall matter. These metrics are important because a detector for real-world use should not only be accurate overall but should also maintain a sensible trade-off between false alarms and missed attacks.")

    h(doc, "4.3 Performance Metrics and Discussion", 2)
    table(doc, ["Model Variant", "Accuracy", "Precision", "Recall", "F1-score"], [
        ["CNN baseline", "84.0%", "97.2%", "70.0%", "81.4%"],
        ["CNN-LSTM", "96.0%", "92.6%", "100.0%", "96.2%"],
        ["CNN-BiLSTM", "88.5%", "94.3%", "82.0%", "87.7%"],
    ], font_size=10)
    p(doc, "Table 6. Example performance metrics of the proposed system", center=True, bold=True, size=10)
    p(doc, "The values above are useful for illustrating the effect of temporal modeling within the project context. The CNN baseline is highly precise when it predicts a fake sample, but its recall is lower, suggesting that some fake recordings are missed. The CNN-LSTM configuration shows the strongest performance among the compared models, indicating that temporal context is valuable. The CNN-BiLSTM model offers a balanced alternative with bidirectional context and is especially attractive when adaptive refinement and richer temporal reasoning are desired.")
    p(doc, "The result discussion should not be reduced to a single accuracy number. In deepfake detection, missed fake samples can be costly in voice-security applications, while excessive false alarms can reduce trust in the system. Therefore, precision and recall must be interpreted together. A model with excellent accuracy but poor generalization to new attacks may not be suitable for deployment. This is precisely why the adaptive learning mechanism is important in the proposed framework.")

    h(doc, "4.4 Explanation of Results", 2)
    p(doc, "The observed improvements from hybrid models can be explained by the structure of speech data. Deepfake artifacts are often visible as local irregularities in frequency-time patterns, which are well handled by CNNs. However, speech is sequential by nature, and many synthesis imperfections only become apparent when temporal transitions are considered. BiLSTM layers are able to model such sequential dependencies and therefore improve detection robustness over purely convolutional designs.")
    p(doc, "Another important observation is that feature diversity contributes to stronger detection. Mel spectrograms capture a broad perceptual view of the speech signal, whereas LFCC can retain more linear-frequency information. By combining these features, the system obtains a richer and more stable representation of synthetic artifacts. This increases the likelihood that the model will remain robust across different generation methods and recording conditions.")

    h(doc, "4.5 Advantages of the Proposed System", 2)
    p(doc, "The proposed system has several important advantages. It is designed around a hybrid architecture that captures both spectral and temporal evidence. It uses complementary feature representations rather than depending on a single descriptor. It introduces adaptive fine-tuning so that the detector can evolve after deployment instead of remaining static. It is also comparatively more suitable for mini-project implementation than very deep ensemble systems because it balances accuracy and practical complexity.")
    p(doc, "From an AIML perspective, the framework is valuable because it demonstrates the integration of data processing, feature engineering, deep learning, evaluation, and continual improvement. This makes the project academically meaningful and technically coherent.")
    insert_image(doc, "CNNaccuracy.png", "Figure 2. CNN baseline training trend")
    insert_image(doc, "CNN+LSTMaccuracy.png", "Figure 3. CNN-LSTM training trend")
    insert_image(doc, "CNN+BiLSTMaccuracy.png", "Figure 4. CNN-BiLSTM training trend")
    page(doc)


def chapter5(doc):
    h(doc, "CHAPTER 5: CONCLUSION AND FUTURE WORK", 1)
    h(doc, "5.1 Conclusion", 2)
    p(doc, "This mini project presented an adaptive deep learning framework for deepfake audio detection with the goal of distinguishing genuine speech from synthetic speech in a practical and academically meaningful manner. The report began with the observation that speech synthesis and voice cloning technologies have improved rapidly, creating new risks for voice authentication and digital trust. In response, the proposed framework combined structured preprocessing, Mel spectrogram and LFCC feature extraction, and a hybrid CNN-BiLSTM architecture for classification.")
    p(doc, "The literature survey showed that although many deepfake detectors perform well on benchmark datasets, several important challenges remain unresolved, including generalization to unseen attacks, real-world robustness, lightweight deployment, and adaptive updating. The proposed framework was designed specifically to address these gaps at a mini-project level. The hybrid architecture allows the system to capture local spectral artifacts and temporal irregularities together, while adaptive fine-tuning provides a way to update the model as new attacks appear.")
    p(doc, "Overall, the project demonstrates a coherent AIML solution that combines problem understanding, research review, model design, feature engineering, evaluation thinking, and practical system organization. Even at the mini-project scale, the framework shows how modern deep learning can be used responsibly to counter synthetic speech threats.")

    h(doc, "5.2 Key Achievements", 2)
    p(doc, "The key achievements of the project include the identification of important research gaps from the review material, the formulation of a lightweight hybrid architecture, the choice of complementary features, and the integration of an adaptive learning mechanism. The project also documents realistic dataset usage, metric-driven evaluation, and modular system design. These achievements make the work suitable both as an academic report and as a foundation for continued development.")

    h(doc, "5.3 Future Work", 2)
    p(doc, "Several important extensions can strengthen the project in the future. A real-time detection pipeline can be developed for live voice calls or streaming audio. The model can be compressed or redesigned into a lighter architecture for edge deployment. More datasets can be added to test multilingual generalization, cross-dataset robustness, and resistance to channel distortions. The adaptive learning mechanism can be improved using one-shot, few-shot, or continual learning strategies that require fewer labeled samples. A stronger future version may also combine deepfake detection with speaker verification so that authenticity and identity can be examined together.")
    p(doc, "Another promising direction is explainable AI for audio forensics. Visual explanation maps, confidence calibration, and uncertainty-aware prediction can make the system more trustworthy for security-sensitive use. Finally, larger-scale benchmarking against ASVspoof, WaveFake, and telephony datasets can be carried out to validate the framework more rigorously.")
    page(doc)


def chapter6(doc):
    h(doc, "CHAPTER 6: APPENDICES (SAMPLE CODE)", 1)
    h(doc, "6.1 Sample Python Code for CNN + BiLSTM Model", 2)
    code_block(doc, """from tensorflow.keras import layers, models\n\ninputs = layers.Input(shape=(128, 94, 1))\nx = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(inputs)\nx = layers.BatchNormalization()(x)\nx = layers.MaxPooling2D((2, 2))(x)\nx = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)\nx = layers.BatchNormalization()(x)\nx = layers.MaxPooling2D((2, 2))(x)\nx = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)\nx = layers.BatchNormalization()(x)\nx = layers.MaxPooling2D((2, 2))(x)\nshape = x.shape\nx = layers.Reshape((shape[1], shape[2] * shape[3]))(x)\nx = layers.Bidirectional(layers.LSTM(128, return_sequences=True))(x)\nx = layers.Dropout(0.4)(x)\nx = layers.Bidirectional(layers.LSTM(64))(x)\nx = layers.Dropout(0.4)(x)\nx = layers.Dense(256, activation='relu')(x)\noutputs = layers.Dense(2, activation='softmax')(x)\nmodel = models.Model(inputs, outputs)\nmodel.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])""")

    h(doc, "6.2 Sample Python Code for Audio Preprocessing", 2)
    code_block(doc, """import librosa\nimport numpy as np\n\ndef preprocess_audio(file_path, sample_rate=16000, duration=3, n_mels=128):\n    audio, sr = librosa.load(file_path, sr=sample_rate, mono=True)\n    audio = librosa.util.normalize(audio)\n    intervals = librosa.effects.split(audio, top_db=20)\n    if len(intervals) > 0:\n        audio = np.concatenate([audio[start:end] for start, end in intervals])\n    target_len = sample_rate * duration\n    if len(audio) > target_len:\n        audio = audio[:target_len]\n    else:\n        audio = np.pad(audio, (0, target_len - len(audio)))\n    mel = librosa.feature.melspectrogram(y=audio, sr=sample_rate, n_mels=n_mels)\n    mel_db = librosa.power_to_db(mel, ref=np.max)\n    mel_db = (mel_db - mel_db.min()) / (mel_db.max() - mel_db.min() + 1e-8)\n    return np.expand_dims(mel_db, axis=-1)""")

    h(doc, "6.3 Sample Python Code for Adaptive Fine-Tuning Concept", 2)
    code_block(doc, """def adaptive_update(model, new_x, new_y, learning_rate=1e-5):\n    from tensorflow.keras.optimizers import Adam\n    model.compile(optimizer=Adam(learning_rate=learning_rate),\n                  loss='sparse_categorical_crossentropy',\n                  metrics=['accuracy'])\n    model.fit(new_x, new_y, epochs=3, batch_size=min(len(new_x), 8), verbose=1)\n    return model""")
    p(doc, "The code shown above is illustrative and is included to demonstrate the structural logic of the proposed framework. In the full project implementation, these blocks can be extended with LFCC extraction, validation callbacks, checkpoint saving, and deployment-oriented wrappers.")
    page(doc)


def refs(doc):
    h(doc, "REFERENCES", 1)
    for ref in REFERENCES:
        p(doc, ref)


def build():
    doc = Document()
    style_doc(doc)
    front_matter(doc)
    abstract_and_indexes(doc)
    chapter1(doc)
    chapter2(doc)
    chapter3(doc)
    chapter4(doc)
    chapter5(doc)
    chapter6(doc)
    refs(doc)
    doc.save(OUT)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    build()
