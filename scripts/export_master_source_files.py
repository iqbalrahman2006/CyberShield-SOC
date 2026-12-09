"""
CyberShield Master Python Source Files Compiler
Compiles all main python source files into MASTER_PYTHON_SOURCE_FILES.md
"""
import os

files_meta = [
    # 1. Entrypoints & UI
    ("main.py", "Application Entrypoint & Unified CLI Orchestrator", "1. Application Entrypoints & User Interface"),
    ("dashboard/app.py", "Streamlit Web Mission Control & SOC Triaging Console", "1. Application Entrypoints & User Interface"),

    # 2. Core Machine Learning & Architectural Pipeline
    ("src/routing/router.py", "Signature Router & Telemetry Domain Partitioning", "2. Telemetry Ingestion, Routing & Validation"),
    ("src/data/adapter_base.py", "Dataset Adapter Base Class & Validation Protocol", "2. Telemetry Ingestion, Routing & Validation"),
    ("src/data/adapters.py", "Domain Dataset Adapters (8 Benchmark Corpora)", "2. Telemetry Ingestion, Routing & Validation"),
    ("src/data/validator.py", "Telemetry Quality & Distribution Diagnostics", "2. Telemetry Ingestion, Routing & Validation"),
    
    ("src/preprocessing/pipeline.py", "Leak-Free Data Preprocessing Pipeline", "3. Preprocessing, Features & Models"),
    ("src/features/engineer.py", "Domain Feature Extraction & Engineering", "3. Preprocessing, Features & Models"),
    ("src/models/base.py", "Abstract Base Specialist Model Interface", "3. Preprocessing, Features & Models"),
    ("src/models/specialists.py", "Domain Specialist Wrappers (LightGBM, XGBoost, etc.)", "3. Preprocessing, Features & Models"),
    ("src/models/calibrator.py", "Platt Sigmoid Probability Calibrator", "3. Preprocessing, Features & Models"),

    ("src/aggregation/engine.py", "Committee Decision Aggregation Engine", "4. Committee Fusion, Scoring & Explainability"),
    ("src/aggregation/reliability.py", "Bayesian Reliability Weighting Engine", "4. Committee Fusion, Scoring & Explainability"),
    ("src/aggregation/conflict.py", "Shannon Divergence Conflict & Disagreement Detector", "4. Committee Fusion, Scoring & Explainability"),
    ("src/scoring/threat_scorer.py", "Threat Scoring & Severity Prioritization", "4. Committee Fusion, Scoring & Explainability"),
    ("src/explainability/explainer.py", "TreeSHAP Attributions & Firewall Rule Synthesizer", "4. Committee Fusion, Scoring & Explainability"),
    ("src/inference/pipeline.py", "End-to-End CyberShield Inference Pipeline", "4. Committee Fusion, Scoring & Explainability"),

    ("src/evaluation/evaluator.py", "Multi-Metric Performance Evaluator", "5. Evaluation & Academic Rubric Engine"),
    ("src/evaluation/pbl_engine.py", "PBL-1 20/20 Rubric Assessment Engine", "5. Evaluation & Academic Rubric Engine"),

    ("src/utils/schema.py", "Pydantic Telemetry & Committee Schemas", "6. System Schemas & Utilities"),
    ("src/utils/logger.py", "Structured Console & JSON Logger", "6. System Schemas & Utilities"),

    # 3. Test Suite
    ("tests/conftest.py", "Pytest Global Fixtures & Mock Telemetry", "7. Automated Test Suite"),
    ("tests/test_routing.py", "Unit Tests: Signature Routing & Schema Rejection", "7. Automated Test Suite"),
    ("tests/test_preprocessing.py", "Unit Tests: Leak-Free Preprocessor", "7. Automated Test Suite"),
    ("tests/test_calibration.py", "Unit Tests: Platt Probability Calibrator", "7. Automated Test Suite"),
    ("tests/test_aggregation.py", "Unit Tests: Reliability Weighting & Conflict Detection", "7. Automated Test Suite"),
    ("tests/test_schemas.py", "Unit Tests: Pydantic Telemetry Schema Validation", "7. Automated Test Suite"),
    ("tests/test_pbl_rubric.py", "Unit Tests: PBL-1 Official 20/20 Rubric Evaluation", "7. Automated Test Suite"),

    # 4. Automation & Scripts
    ("scripts/train_specialists.py", "Specialist Training & Serialization Pipeline", "8. Automation, Benchmarking & Presentation Scripts"),
    ("scripts/evaluate_all.py", "Comprehensive Test Set Evaluation Script", "8. Automation, Benchmarking & Presentation Scripts"),
    ("scripts/run_experiments.py", "Degradation & Noise Perturbation Benchmark Experiments", "8. Automation, Benchmarking & Presentation Scripts"),
    ("scripts/generate_pbl_charts.py", "Matplotlib Chart Generator (KDE, Quantiles, SVM 2D)", "8. Automation, Benchmarking & Presentation Scripts"),
    ("scripts/build_full_pbl1_presentation.py", "PBL-1 25-Slide Presentation Deck Generator", "8. Automation, Benchmarking & Presentation Scripts"),
]

out_path = "MASTER_PYTHON_SOURCE_FILES.md"

def slugify(text: str) -> str:
    return text.replace("/", "-").replace(".", "-").replace("_", "-").lower()

with open(out_path, "w", encoding="utf-8") as out:
    out.write("# 🛡️ CyberShield: Master Python Source Files (Full Individual Raw Code)\n\n")
    out.write("> **Document Overview**: Complete individual raw source code collection for all 33 production Python files in the CyberShield platform.\n")
    out.write("> **Integrity Guarantee**: **NO COMPILATION, NO MINIFICATION, NO SHORTENING**. Every file below is presented individually with 100% of its full original, verbatim code.\n")
    out.write(f"> **Total Individual Files**: {len(files_meta)} Python Source Files  \n")
    out.write("> **Architecture**: 7-Layer Resilient Defense System  \n\n")
    out.write("---\n\n")
    out.write("## 📑 Master Table of Contents\n\n")
    
    current_section = None
    for filepath, desc, section in files_meta:
        if section != current_section:
            current_section = section
            out.write(f"\n### {current_section}\n\n")
        anchor = slugify(filepath)
        out.write(f"- [{filepath}](#{anchor}) — *{desc}*\n")

    out.write("\n---\n\n")

    for filepath, desc, section in files_meta:
        normalized_path = filepath.replace("\\", "/")
        anchor = slugify(filepath)
        print(f"Compiling: {filepath}")
        with open(filepath, "r", encoding="utf-8") as src_file:
            code = src_file.read()
            lines_cnt = len(code.splitlines())
        
        abs_p = os.path.abspath(filepath).replace("\\", "/")
        out.write(f'<a id="{anchor}"></a>\n')
        out.write(f"## 📄 `{normalized_path}`\n\n")
        out.write(f"- **Subsystem**: {section}  \n")
        out.write(f"- **Role**: {desc}  \n")
        out.write(f"- **Path**: [`{normalized_path}`](file:///{abs_p})  \n")
        out.write(f"- **Lines**: {lines_cnt} lines  \n\n")
        out.write("```python\n")
        out.write(code.rstrip() + "\n")
        out.write("```\n\n")
        out.write("---\n\n")

print(f"[SUCCESS] Compiled {len(files_meta)} files into {out_path} ({os.path.getsize(out_path) / 1024:.1f} KB)")
