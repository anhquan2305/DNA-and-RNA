import json
import random
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="DNA/RNA Analyzer & Dịch mã Protein (Central Dogma)",
    page_icon="🌿",
    layout="wide",
)

CODON_TABLE = {
    "UUU": ("Phe", "hydrophobic"), "UUC": ("Phe", "hydrophobic"),
    "UUA": ("Leu", "hydrophobic"), "UUG": ("Leu", "hydrophobic"),
    "CUU": ("Leu", "hydrophobic"), "CUC": ("Leu", "hydrophobic"),
    "CUA": ("Leu", "hydrophobic"), "CUG": ("Leu", "hydrophobic"),
    "AUU": ("Ile", "hydrophobic"), "AUC": ("Ile", "hydrophobic"),
    "AUA": ("Ile", "hydrophobic"), "AUG": ("Met", "hydrophobic"),
    "GUU": ("Val", "hydrophobic"), "GUC": ("Val", "hydrophobic"),
    "GUA": ("Val", "hydrophobic"), "GUG": ("Val", "hydrophobic"),
    "UCU": ("Ser", "polar"), "UCC": ("Ser", "polar"),
    "UCA": ("Ser", "polar"), "UCG": ("Ser", "polar"),
    "CCU": ("Pro", "hydrophobic"), "CCC": ("Pro", "hydrophobic"),
    "CCA": ("Pro", "hydrophobic"), "CCG": ("Pro", "hydrophobic"),
    "ACU": ("Thr", "polar"), "ACC": ("Thr", "polar"),
    "ACA": ("Thr", "polar"), "ACG": ("Thr", "polar"),
    "GCU": ("Ala", "hydrophobic"), "GCC": ("Ala", "hydrophobic"),
    "GCA": ("Ala", "hydrophobic"), "GCG": ("Ala", "hydrophobic"),
    "UAU": ("Tyr", "polar"), "UAC": ("Tyr", "polar"),
    "UAA": ("STOP", "stop"), "UAG": ("STOP", "stop"),
    "CAU": ("His", "positive"), "CAC": ("His", "positive"),
    "CAA": ("Gln", "polar"), "CAG": ("Gln", "polar"),
    "AAU": ("Asn", "polar"), "AAC": ("Asn", "polar"),
    "AAA": ("Lys", "positive"), "AAG": ("Lys", "positive"),
    "GAU": ("Asp", "negative"), "GAC": ("Asp", "negative"),
    "GAA": ("Glu", "negative"), "GAG": ("Glu", "negative"),
    "UGU": ("Cys", "polar"), "UGC": ("Cys", "polar"),
    "UGA": ("STOP", "stop"), "UGG": ("Trp", "hydrophobic"),
    "CGU": ("Arg", "positive"), "CGC": ("Arg", "positive"),
    "CGA": ("Arg", "positive"), "CGG": ("Arg", "positive"),
    "AGU": ("Ser", "polar"), "AGC": ("Ser", "polar"),
    "AGA": ("Arg", "positive"), "AGG": ("Arg", "positive"),
    "GGU": ("Gly", "hydrophobic"), "GGC": ("Gly", "hydrophobic"),
    "GGA": ("Gly", "hydrophobic"), "GGG": ("Gly", "hydrophobic"),
}

COMP_DNA = {"A": "T", "T": "A", "G": "C", "C": "G"}
COMP_RNA = {"A": "U", "T": "A", "G": "C", "C": "G"}

# A đỏ, T xanh dương, G vàng, C xanh lá (U tím nhạt cho mRNA)
BASE_COLORS = {
    "A": ("#fee2e2", "#991b1b", "#ef4444"),
    "T": ("#dbeafe", "#1e40af", "#3b82f6"),
    "G": ("#fef9c3", "#854d0e", "#eab308"),
    "C": ("#dcfce7", "#166534", "#22c55e"),
    "U": ("#f3e8ff", "#6b21a8", "#a855f7"),
}

# Quy tắc hình mũi tên ăn khớp:
# - A (mũi tên lồi nhọn) <-> T / U (khuyết lõm chữ V khớp A)
# - G (mũi tên lồi bậc thang/thẳng) <-> C (khuyết lõm vuông khớp G)
# Nhờ đó A & C lệch hình, T & G lệch hình -> trực quan thấy không thể liên kết chuẩn.
BASE_KEY_SHAPE = {
    "A": "arrow_at",
    "T": "socket_at",
    "U": "socket_at",
    "G": "arrow_gc",
    "C": "socket_gc",
}

STYLE_MAP = {
    "hydrophobic": ("#ecfdf5", "#065f46", "Kỵ nước (lõi xanh)"),
    "polar": ("#d1fae5", "#047857", "Phân cực trung tính"),
    "positive": ("#ccfbf1", "#0f766e", "Tích điện dương (+)"),
    "negative": ("#fef3c7", "#92400e", "Tích điện âm (-)"),
    "stop": ("#e2e8f0", "#334155", "STOP"),
}

PRESETS = {
    "Tự nhập chuỗi": {
        "input_type": "template",
        "wt": "TACAAAGGGTCCCGTTGAATT",
        "mut": "TACAAAGGTTCCCGTTGAATT",
        "desc": "Chuỗi mẫu mặc định để thử nghiệm phiên mã, dịch mã và đột biến.",
        "phenotype_wt": "Protein hoạt động bình thường (minh họa).",
        "phenotype_mut": "Thay đổi trình tự axit amin hoặc lệch khung đọc tùy đột biến.",
    },
    "Bệnh hồng cầu lưỡi liềm (gen HBB - β-globin)": {
        "input_type": "template",
        "wt": "TACGTGCACCTGACTCCTGAGGAG",
        "mut": "TACGTGCACCTGACTCCTGTGGAG",
        "desc": "Đoạn mô phỏng codon thứ 6 của gen HBB: GAG (Glu - tích điện âm) đổi thành GTG/GUG (Val - kỵ nước) trên mạch mã hóa.",
        "phenotype_wt": "Hemoglobin bình thường, hồng cầu hình đĩa lõm hai mặt vận chuyển O₂ tốt.",
        "phenotype_mut": "Đột biến sai nghĩa làm protein hemoglobin kết tụ khi thiếu O₂ → hồng cầu biến dạng hình lưỡi liềm.",
    },
    "Bệnh bạch tạng (mô phỏng mất chức năng enzyme)": {
        "input_type": "template",
        "wt": "TACATGAAGTGGTTCACCATT",
        "mut": "TACATGAAGTGGTTCACTATT",
        "desc": "Đoạn mô phỏng enzyme tổng hợp sắc tố melanin (Tyrosinase) bị đột biến vô nghĩa (STOP sớm) hoặc lệch khung.",
        "phenotype_wt": "Tổng hợp melanin bình thường ở da, tóc và mắt.",
        "phenotype_mut": "Nếu xuất hiện codon kết thúc sớm, protein mất chức năng → giảm/mất sắc tố (bạch tạng).",
    },
}

DEFAULT_WT = PRESETS["Tự nhập chuỗi"]["wt"]
DEFAULT_MUT = PRESETS["Tự nhập chuỗi"]["mut"]

st.markdown(
    """
    <style>
      .stApp {
        background: #f4f7f5;
        color: #0f172a;
      }
      .main .block-container {
        max-width: 1280px;
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
      }
      h1, h2, h3, .stMarkdown p, .stMarkdown label {
        color: #0f172a !important;
      }
      section[data-testid="stSidebar"] {
        background: #0b2e24 !important;
        border-right: 1px solid #1e4d3e;
      }
      section[data-testid="stSidebar"] * {
        color: #f8fafc !important;
      }
      section[data-testid="stSidebar"] .stSelectbox > div > div {
        background: #134234 !important;
        border: 1px solid #34d399 !important;
        color: #ffffff !important;
      }
      section[data-testid="stSidebar"] .stAlert {
        background: #134234 !important;
        border: 1px solid #34d399 !important;
        border-radius: 12px !important;
      }
      .bio-hero {
        background: linear-gradient(135deg, #062e23 0%, #065f46 65%, #047857 100%);
        color: #ffffff !important;
        padding: 24px 28px;
        border-radius: 18px;
        border: 1px solid #10b981;
        box-shadow: 0 10px 24px rgba(6, 46, 35, 0.16);
        margin-bottom: 18px;
      }
      .bio-hero h1 {
        margin: 0 0 6px 0;
        font-size: 1.78rem;
        font-weight: 800;
        color: #ffffff !important;
      }
      .bio-hero p {
        margin: 0;
        color: #e2e8f0 !important;
        font-size: 0.98rem;
      }
      .bio-pill {
        display: inline-block;
        margin-top: 12px;
        margin-right: 8px;
        padding: 5px 12px;
        border-radius: 999px;
        background: #064e3b;
        border: 1px solid #6ee7b7;
        color: #ffffff !important;
        font-size: 0.8rem;
        font-weight: 700;
      }
      .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #e2e8f0;
        padding: 6px;
        border-radius: 14px;
        border: 1px solid #cbd5e1;
      }
      .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 9px 16px;
        font-weight: 700;
        color: #0f172a !important;
        background: transparent;
      }
      .stTabs [aria-selected="true"] {
        background: #065f46 !important;
        color: #ffffff !important;
      }
      div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1.5px solid #cbd5e1;
        border-left: 5px solid #047857;
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.06);
      }
      div[data-testid="stMetric"] label {
        color: #334155 !important;
        font-weight: 700 !important;
      }
      div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #0f172a !important;
        font-weight: 800 !important;
      }
      .stButton > button, .stDownloadButton > button {
        background: #065f46 !important;
        color: #ffffff !important;
        border: 1.5px solid #064e3b !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        padding: 0.55rem 1rem !important;
        box-shadow: 0 3px 8px rgba(6, 95, 70, 0.18) !important;
      }
      .stButton > button:hover, .stDownloadButton > button:hover {
        background: #064e3b !important;
        color: #ffffff !important;
      }
      textarea {
        background: #ffffff !important;
        color: #0b1324 !important;
        border: 1.5px solid #475569 !important;
        border-radius: 11px !important;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace !important;
        font-weight: 600 !important;
      }
      div[data-baseweb="select"] > div,
      div[data-baseweb="select"] span,
      div[data-baseweb="select"] input,
      input[type="text"],
      input[type="number"] {
        background: #ffffff !important;
        color: #0b1324 !important;
        border-color: #64748b !important;
        border-radius: 11px !important;
        font-weight: 600 !important;
      }
      div[data-baseweb="popover"] li,
      div[role="listbox"] div {
        color: #0b1324 !important;
        background: #ffffff !important;
      }
      .stAlert, div[data-testid="stNotification"] {
        color: #0b1324 !important;
      }
      .stAlert p, .stAlert span, .stAlert li, .stAlert strong {
        color: #0b1324 !important;
      }
      .stCaption, div[data-testid="stCaptionContainer"], div[data-testid="stCaptionContainer"] * {
        color: #1e293b !important;
      }
      div[data-testid="stCodeBlock"] pre {
        background: #0f172a !important;
        color: #f8fafc !important;
        border-radius: 12px !important;
        border: 1px solid #334155 !important;
      }
      div[data-testid="stDataFrame"] {
        background: #ffffff;
        border: 1.5px solid #cbd5e1;
        border-radius: 12px;
        padding: 4px;
      }
      .svg-scroll-wrap {
        width: 100%;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        padding: 4px 0;
        border-radius: 16px;
      }
      .svg-scroll-wrap svg {
        display: block;
        max-width: 100%;
        height: auto;
      }
      .svg-legend-main {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
        font-size: 12px;
        color: #0f172a;
        background: #ffffff;
        border: 1.5px solid #cbd5e1;
        border-radius: 12px;
        padding: 10px 12px;
        margin-top: 8px;
      }
      .svg-legend-sub {
        font-size: 12px;
        color: #1e293b;
        background: #f1f5f9;
        border: 1px solid #cbd5e1;
        border-radius: 10px;
        padding: 8px 12px;
        margin-top: 6px;
        line-height: 1.45;
      }
      @media (max-width: 1024px) {
        .main .block-container {
          padding-left: 1.15rem;
          padding-right: 1.15rem;
        }
        .bio-hero {
          padding: 20px 22px;
        }
        .bio-hero h1 {
          font-size: 1.5rem !important;
        }
        .stTabs [data-baseweb="tab"] {
          padding: 8px 12px;
          font-size: 0.9rem;
        }
      }
      @media (max-width: 640px) {
        .main .block-container {
          padding-top: 0.85rem;
          padding-left: 0.75rem;
          padding-right: 0.75rem;
          padding-bottom: 4.5rem;
        }
        .bio-hero {
          padding: 16px 16px;
          border-radius: 14px;
        }
        .bio-hero h1 {
          font-size: 1.28rem !important;
          line-height: 1.25;
        }
        .bio-hero p {
          font-size: 0.88rem !important;
        }
        .bio-pill {
          font-size: 0.72rem;
          padding: 4px 9px;
          margin-top: 8px;
        }
        .stTabs [data-baseweb="tab-list"] {
          flex-wrap: nowrap;
          overflow-x: auto;
          -webkit-overflow-scrolling: touch;
          gap: 6px;
          padding: 5px;
        }
        .stTabs [data-baseweb="tab"] {
          flex: 0 0 auto;
          padding: 7px 11px;
          font-size: 0.82rem;
          white-space: nowrap;
        }
        div[data-testid="stMetric"] {
          padding: 10px 12px;
          border-radius: 12px;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
          font-size: 1.25rem !important;
        }
        .stButton > button, .stDownloadButton > button {
          min-height: 44px;
          font-size: 0.88rem !important;
          padding: 0.5rem 0.75rem !important;
        }
        textarea {
          font-size: 0.88rem !important;
        }
        .svg-scroll-wrap svg {
          max-width: none;
          width: auto;
          height: 248px;
        }
        .svg-legend-main, .svg-legend-sub {
          font-size: 11px;
          padding: 8px 10px;
        }
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def clean_seq(raw: str, seq_type: str) -> str:
    allowed = set("ATGUC")
    filtered = "".join(ch for ch in raw.upper() if ch in allowed)
    if seq_type == "mrna":
        return filtered.replace("T", "U")
    return filtered.replace("U", "T")


def dna_complement(seq: str) -> str:
    return "".join(COMP_DNA.get(ch, "") for ch in seq)


def to_mrna(seq: str, seq_type: str) -> str:
    if seq_type == "mrna":
        return seq
    if seq_type == "coding":
        return seq.replace("T", "U")
    return "".join(COMP_RNA.get(ch, "") for ch in seq)


def gc_percent(seq: str) -> float:
    if not seq:
        return 0.0
    gc = seq.count("G") + seq.count("C")
    return round(gc * 100 / len(seq), 1)


def translate(mrna: str, mode: str):
    start_idx = 0
    if mode == "aug":
        start_idx = mrna.find("AUG")
        if start_idx == -1:
            return [], "Không tìm thấy codon mở đầu AUG."

    aa_list = []
    for i in range(start_idx, len(mrna) - 2, 3):
        codon = mrna[i : i + 3]
        name, cls = CODON_TABLE.get(codon, ("?", "stop"))
        aa_list.append({"codon": codon, "name": name, "cls": cls})
        if name == "STOP":
            break
    return aa_list, None


def mutate_seq(seq: str, seq_type: str, kind: str) -> str:
    if len(seq) < 4:
        return seq
    bases = ["A", "U", "G", "C"] if seq_type == "mrna" else ["A", "T", "G", "C"]
    pos = random.randint(3, len(seq) - 1)
    if kind == "sub":
        choices = [b for b in bases if b != seq[pos]]
        return seq[:pos] + random.choice(choices) + seq[pos + 1 :]
    if kind == "del":
        return seq[:pos] + seq[pos + 1 :]
    add_base = random.choice(bases)
    return seq[:pos] + add_base + seq[pos:]


def diagnose_mutation(wt_mrna: str, wt_aa: list, mut_mrna: str, mut_aa: list):
    wt_chain = "-".join(x["name"] for x in wt_aa)
    mut_chain = "-".join(x["name"] for x in mut_aa)
    if wt_mrna == mut_mrna:
        return "success", "Không có đột biến (giống hệt chuỗi gốc)."
    if (len(mut_mrna) - len(wt_mrna)) % 3 != 0:
        return "error", "Đột biến lệch khung (Frameshift) — thay đổi hàng loạt axit amin phía sau."
    if wt_chain == mut_chain:
        return "success", "Đột biến đồng nghĩa (Silent) — chuỗi axit amin không đổi."
    if len(mut_aa) < len(wt_aa) and mut_aa and mut_aa[-1]["name"] == "STOP":
        return "warning", "Đột biến vô nghĩa (Nonsense) — xuất hiện codon kết thúc sớm."
    return "warning", "Đột biến sai nghĩa (Missense) — làm thay đổi ít nhất 1 axit amin."


def aa_biochem_stats(aa_list: list) -> dict:
    coding = [x for x in aa_list if x["cls"] != "stop"]
    total = len(coding)
    counts = {"hydrophobic": 0, "polar": 0, "positive": 0, "negative": 0}
    for item in coding:
        if item["cls"] in counts:
            counts[item["cls"]] += 1
    pcts = {k: (round(v * 100 / total, 1) if total else 0.0) for k, v in counts.items()}
    return {"total": total, "counts": counts, "pcts": pcts}


def is_valid_pair(b_top: str, b_bot: str, allow_rna: bool = False) -> bool:
    pair = {b_top, b_bot}
    if pair == {"G", "C"}:
        return True
    if pair == {"A", "T"}:
        return True
    if allow_rna and pair == {"A", "U"}:
        return True
    return False


def _arrow_path(cx: float, cy: float, base: str, is_top: bool) -> str:
    """
    Vẽ khối nucleotide dạng mũi tên ăn khớp:
    - A: mũi tên nhọn lồi (khớp lõm V của T/U)
    - T / U: khuyết lõm V (nhận mũi tên của A)
    - G: mũi tên bậc thang/vuông lồi (khớp lõm vuông của C)
    - C: khuyết lõm vuông (nhận mũi tên của G)
    """
    hw = 22
    hh = 15
    d = 1 if is_top else -1  # hướng về phía mạch đối diện
    edge = cy + d * hh
    back = cy - d * hh

    if base == "A":
        tip = edge + d * 11
        return (
            f"M {cx - hw},{back} "
            f"L {cx + hw},{back} "
            f"L {cx + hw},{edge} "
            f"L {cx + 11},{edge} "
            f"L {cx},{tip} "
            f"L {cx - 11},{edge} "
            f"L {cx - hw},{edge} Z"
        )
    if base in ("T", "U"):
        notch = edge - d * 11
        return (
            f"M {cx - hw},{back} "
            f"L {cx + hw},{back} "
            f"L {cx + hw},{edge} "
            f"L {cx + 11},{edge} "
            f"L {cx},{notch} "
            f"L {cx - 11},{edge} "
            f"L {cx - hw},{edge} Z"
        )
    if base == "G":
        tip = edge + d * 10
        return (
            f"M {cx - hw},{back} "
            f"L {cx + hw},{back} "
            f"L {cx + hw},{edge} "
            f"L {cx + 13},{edge} "
            f"L {cx + 13},{tip} "
            f"L {cx - 13},{tip} "
            f"L {cx - 13},{edge} "
            f"L {cx - hw},{edge} Z"
        )
    # C: lõm vuông khớp G
    notch = edge - d * 10
    return (
        f"M {cx - hw},{back} "
        f"L {cx + hw},{back} "
        f"L {cx + hw},{edge} "
        f"L {cx + 13},{edge} "
        f"L {cx + 13},{notch} "
        f"L {cx - 13},{notch} "
        f"L {cx - 13},{edge} "
        f"L {cx - hw},{edge} Z"
    )




def render_process_animation(process: str, seq: str, comp_seq: str, mrna: str, aa_list: list) -> None:
    """Hiển thị hoạt ảnh sáng tạo (SVG + JS) kèm mô tả chi tiết từng giai đoạn:
    - Tái bản DNA: 4 bước
    - Phiên mã: 3 bước
    - Dịch mã: 3 bước
    """
    if process == "replication":
        sample_top = (seq or "TACAAAGGGTCC")[:12]
        sample_bot = (comp_seq or dna_complement(sample_top))[:12]
        data_js = json.dumps([
            {"top": sample_top[i], "bot": sample_bot[i]}
            for i in range(min(len(sample_top), len(sample_bot)))
        ])
        html = f"""
        <div style="background:linear-gradient(135deg,#ecfdf5 0%,#f8fafc 100%);border:1.5px solid #10b981;border-radius:16px;padding:14px;font-family:system-ui,-apple-system,sans-serif;box-shadow:0 4px 12px rgba(6,95,70,0.08);">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
            <strong style="color:#065f46;font-size:13.5px;">🧬 Hoạt ảnh Tái bản DNA — 4 Bước Chuẩn Sinh Học</strong>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              <button id="repPrev" style="background:#e2e8f0;color:#0f172a;border:1px solid #94a3b8;border-radius:8px;padding:5px 10px;font-weight:700;cursor:pointer;">◀ Bước trước</button>
              <button id="repPlay" style="background:#065f46;color:#fff;border:none;border-radius:8px;padding:5px 12px;font-weight:700;cursor:pointer;">▶ Tự chạy</button>
              <button id="repPause" style="background:#e2e8f0;color:#0f172a;border:1px solid #94a3b8;border-radius:8px;padding:5px 10px;font-weight:700;cursor:pointer;">⏸ Dừng</button>
              <button id="repNext" style="background:#0284c7;color:#fff;border:none;border-radius:8px;padding:5px 10px;font-weight:700;cursor:pointer;">Bước sau ▶</button>
            </div>
          </div>

          <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:10px;" id="repStepTabs">
            <button data-s="0" class="rep-tab" style="padding:6px;border-radius:8px;border:1.5px solid #cbd5e1;background:#fff;font-size:11px;font-weight:700;cursor:pointer;color:#0f172a;">Bước 1<br>Tháo xoắn</button>
            <button data-s="1" class="rep-tab" style="padding:6px;border-radius:8px;border:1.5px solid #cbd5e1;background:#fff;font-size:11px;font-weight:700;cursor:pointer;color:#0f172a;">Bước 2<br>Tách 2 mạch</button>
            <button data-s="2" class="rep-tab" style="padding:6px;border-radius:8px;border:1.5px solid #cbd5e1;background:#fff;font-size:11px;font-weight:700;cursor:pointer;color:#0f172a;">Bước 3<br>Lắp mạch mới</button>
            <button data-s="3" class="rep-tab" style="padding:6px;border-radius:8px;border:1.5px solid #cbd5e1;background:#fff;font-size:11px;font-weight:700;cursor:pointer;color:#0f172a;">Bước 4<br>Hoàn tất (Ligase)</button>
          </div>

          <div style="overflow-x:auto;">
            <svg id="repSvg" width="760" height="236" viewBox="0 0 760 236" style="display:block;max-width:100%;height:auto;"></svg>
          </div>
          <div id="repDesc" style="margin-top:8px;font-size:12.5px;color:#0b1324;background:#ffffff;border-left:4px solid #065f46;padding:8px 12px;border-radius:8px;line-height:1.45;box-shadow:0 1px 4px rgba(0,0,0,0.06);"></div>
        </div>
        <script>
        (function(){{
          const pairs = {data_js};
          const colors = {{A:'#ef4444', T:'#3b82f6', G:'#eab308', C:'#22c55e', U:'#a855f7'}};
          const svg = document.getElementById('repSvg');
          const desc = document.getElementById('repDesc');
          const tabs = document.querySelectorAll('.rep-tab');
          const stepTexts = [
            "<b>Bước 1 — Tháo xoắn DNA:</b> Enzyme <b>Topoisomerase</b> làm giảm sức căng siêu xoắn, giữ phân tử DNA ở dạng duỗi thẳng sẵn sàng tách mạch.",
            "<b>Bước 2 — Cắt liên kết Hydrogen & tách 2 mạch đơn:</b> Enzyme <b>Helicase</b> phá vỡ các liên kết hydrogen (A=T, G≡C) tạo nên chạc tái bản chữ Y.",
            "<b>Bước 3 — Tổng hợp mạch mới theo nguyên tắc bổ sung:</b> <b>DNA Polymerase</b> trượt dọc mạch khuôn, lắp nucleotide tự do (A↔T, G↔C) theo chiều 5'→3'.",
            "<b>Bước 4 — Nối các đoạn & hình thành 2 DNA con:</b> Enzyme <b>DNA Ligase</b> nối các đoạn Okazaki, tạo thành 2 phân tử DNA con giống hệt DNA mẹ (bán bảo toàn)."
          ];
          let stage = 0, timer = null;

          function updateTabs(){{
            tabs.forEach((t, idx)=>{{
              if(idx === stage){{
                t.style.background = '#065f46';
                t.style.color = '#ffffff';
                t.style.borderColor = '#064e3b';
              }} else {{
                t.style.background = '#ffffff';
                t.style.color = '#0f172a';
                t.style.borderColor = '#cbd5e1';
              }}
            }});
          }}

          function draw(){{
            const n = pairs.length, stepX = 56, startX = 66;
            let out = '<defs><linearGradient id="bgRep" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f8fafc"/><stop offset="100%" stop-color="#ecfdf5"/></linearGradient></defs>';
            out += '<rect x="0" y="0" width="760" height="236" rx="12" fill="url(#bgRep)" stroke="#94a3b8"/>';

            for(let i=0;i<n;i++){{
              const x = startX + i * stepX;
              let yTop = 94, yBot = 142;
              if(stage === 0){{
                // Duỗi nhẹ dạng sóng
                const wave = Math.sin(i * 0.7) * 14;
                yTop = 92 + wave;
                yBot = 144 + wave;
              }} else if(stage === 1){{
                // Tách chạc chữ Y rõ rệt
                const openAmt = i < n * 0.75 ? 42 : 0;
                yTop = 94 - openAmt;
                yBot = 142 + openAmt;
              }} else if(stage === 2 || stage === 3){{
                yTop = 44;
                yBot = 192;
              }}

              // Đường trục phosphate
              if(i < n - 1){{
                let nextTop = 94, nextBot = 142;
                if(stage === 0){{
                  const nw = Math.sin((i+1) * 0.7) * 14;
                  nextTop = 92 + nw; nextBot = 144 + nw;
                }} else if(stage === 1){{
                  const no = (i+1) < n * 0.75 ? 42 : 0;
                  nextTop = 94 - no; nextBot = 142 + no;
                }} else {{ nextTop = 44; nextBot = 192; }}
                out += `<line x1="${{x}}" y1="${{yTop}}" x2="${{x+stepX}}" y2="${{nextTop}}" stroke="#065f46" stroke-width="3.5"/>`;
                out += `<line x1="${{x}}" y1="${{yBot}}" x2="${{x+stepX}}" y2="${{nextBot}}" stroke="#065f46" stroke-width="3.5"/>`;
              }}

              // Nucleotide gốc
              out += `<circle cx="${{x}}" cy="${{yTop}}" r="8" fill="#065f46"/>`;
              out += `<circle cx="${{x}}" cy="${{yBot}}" r="8" fill="#065f46"/>`;
              out += `<rect x="${{x-16}}" y="${{yTop+10}}" width="32" height="22" rx="6" fill="${{colors[pairs[i].top]||'#64748b'}}"/>`;
              out += `<text x="${{x}}" y="${{yTop+25}}" text-anchor="middle" fill="#fff" font-weight="800" font-size="12.5">${{pairs[i].top}}</text>`;
              out += `<rect x="${{x-16}}" y="${{yBot-32}}" width="32" height="22" rx="6" fill="${{colors[pairs[i].bot]||'#64748b'}}"/>`;
              out += `<text x="${{x}}" y="${{yBot-17}}" text-anchor="middle" fill="#fff" font-weight="800" font-size="12.5">${{pairs[i].bot}}</text>`;

              if(stage === 0){{
                out += `<line x1="${{x}}" y1="${{yTop+32}}" x2="${{x}}" y2="${{yBot-32}}" stroke="#475569" stroke-width="2" stroke-dasharray="3,2"/>`;
              }} else if(stage === 1 && i >= n * 0.75){{
                out += `<line x1="${{x}}" y1="${{yTop+32}}" x2="${{x}}" y2="${{yBot-32}}" stroke="#475569" stroke-width="2" stroke-dasharray="3,2"/>`;
              }} else if(stage >= 2){{
                // Mạch mới tổng hợp
                const op = stage === 2 && i > n - 3 ? 0.45 : 1;
                out += `<rect x="${{x-16}}" y="${{yTop+38}}" width="32" height="21" rx="5" fill="${{colors[pairs[i].bot]||'#64748b'}}" opacity="${{op}}" stroke="#0f172a" stroke-width="1"/>`;
                out += `<text x="${{x}}" y="${{yTop+53}}" text-anchor="middle" fill="#fff" font-weight="800" font-size="11.5">${{pairs[i].bot}}</text>`;
                out += `<rect x="${{x-16}}" y="${{yBot-59}}" width="32" height="21" rx="5" fill="${{colors[pairs[i].top]||'#64748b'}}" opacity="${{op}}" stroke="#0f172a" stroke-width="1"/>`;
                out += `<text x="${{x}}" y="${{yBot-44}}" text-anchor="middle" fill="#fff" font-weight="800" font-size="11.5">${{pairs[i].top}}</text>`;
                if(stage === 3){{
                  out += `<line x1="${{x}}" y1="${{yTop+32}}" x2="${{x}}" y2="${{yTop+38}}" stroke="#059669" stroke-width="2.5"/>`;
                  out += `<line x1="${{x}}" y1="${{yBot-38}}" x2="${{x}}" y2="${{yBot-32}}" stroke="#059669" stroke-width="2.5"/>`;
                }}
              }}
            }}

            // Badge enzyme theo bước
            if(stage === 0){{
              out += `<rect x="295" y="14" width="170" height="26" rx="13" fill="#0ea5e9"/><text x="380" y="31" text-anchor="middle" fill="#fff" font-size="11.5" font-weight="800">Topoisomerase tháo xoắn</text>`;
            }} else if(stage === 1){{
              const hx = startX + Math.floor(n * 0.72) * stepX;
              out += `<polygon points="${{hx-18}},118 ${{hx+18}},94 ${{hx+18}},142" fill="#0284c7" stroke="#0369a1" stroke-width="2"/>`;
              out += `<text x="${{hx+24}}" y="122" font-size="11.5" font-weight="800" fill="#0369a1">Helicase tách H</text>`;
            }} else if(stage === 2){{
              out += `<rect x="260" y="105" width="240" height="26" rx="13" fill="#059669"/><text x="380" y="122" text-anchor="middle" fill="#fff" font-size="11.5" font-weight="800">DNA Polymerase lắp mạch mới 5'→3'</text>`;
            }} else {{
              out += `<rect x="255" y="105" width="250" height="26" rx="13" fill="#7c3aed"/><text x="380" y="122" text-anchor="middle" fill="#fff" font-size="11.5" font-weight="800">Ligase nối liền → 2 DNA con giống hệt</text>`;
            }}

            svg.innerHTML = out;
            desc.innerHTML = stepTexts[stage];
            updateTabs();
          }}

          function play(){{
            if(timer) return;
            timer = setInterval(()=>{{ stage = (stage + 1) % 4; draw(); }}, 2400);
          }}
          function stop(){{ clearInterval(timer); timer = null; }}

          tabs.forEach(t=>t.onclick = ()=>{{ stop(); stage = Number(t.dataset.s); draw(); }});
          document.getElementById('repPlay').onclick = play;
          document.getElementById('repPause').onclick = stop;
          document.getElementById('repPrev').onclick = ()=>{{ stop(); stage = (stage + 3) % 4; draw(); }};
          document.getElementById('repNext').onclick = ()=>{{ stop(); stage = (stage + 1) % 4; draw(); }};
          draw();
        }})();
        </script>
        """
        components.html(html, height=390)

    elif process == "transcription":
        sample_dna = (seq or "TACAAAGGGTCC")[:12]
        sample_mrna = (mrna or to_mrna(sample_dna, "template"))[:12]
        data_js = json.dumps([
            {"dna": sample_dna[i], "rna": sample_mrna[i]}
            for i in range(min(len(sample_dna), len(sample_mrna)))
        ])
        html = f"""
        <div style="background:linear-gradient(135deg,#f5f3ff 0%,#f8fafc 100%);border:1.5px solid #a855f7;border-radius:16px;padding:14px;font-family:system-ui,-apple-system,sans-serif;box-shadow:0 4px 12px rgba(107,33,168,0.08);">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
            <strong style="color:#6b21a8;font-size:13.5px;">✨ Hoạt ảnh Phiên mã — 3 Bước (DNA → mRNA)</strong>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              <button id="trPrev" style="background:#e2e8f0;color:#0f172a;border:1px solid #94a3b8;border-radius:8px;padding:5px 10px;font-weight:700;cursor:pointer;">◀ Trước</button>
              <button id="trPlay" style="background:#6b21a8;color:#fff;border:none;border-radius:8px;padding:5px 12px;font-weight:700;cursor:pointer;">▶ Tự chạy</button>
              <button id="trPause" style="background:#e2e8f0;color:#0f172a;border:1px solid #94a3b8;border-radius:8px;padding:5px 10px;font-weight:700;cursor:pointer;">⏸ Dừng</button>
              <button id="trNext" style="background:#0284c7;color:#fff;border:none;border-radius:8px;padding:5px 10px;font-weight:700;cursor:pointer;">Sau ▶</button>
            </div>
          </div>

          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px;">
            <button data-s="0" class="tr-tab" style="padding:6px;border-radius:8px;border:1.5px solid #cbd5e1;background:#fff;font-size:11.5px;font-weight:700;cursor:pointer;color:#0f172a;">Bước 1 · Khởi đầu</button>
            <button data-s="1" class="tr-tab" style="padding:6px;border-radius:8px;border:1.5px solid #cbd5e1;background:#fff;font-size:11.5px;font-weight:700;cursor:pointer;color:#0f172a;">Bước 2 · Kéo dài</button>
            <button data-s="2" class="tr-tab" style="padding:6px;border-radius:8px;border:1.5px solid #cbd5e1;background:#fff;font-size:11.5px;font-weight:700;cursor:pointer;color:#0f172a;">Bước 3 · Kết thúc</button>
          </div>

          <div style="overflow-x:auto;">
            <svg id="trSvg" width="760" height="196" viewBox="0 0 760 196" style="display:block;max-width:100%;height:auto;"></svg>
          </div>
          <div id="trDesc" style="margin-top:8px;font-size:12.5px;color:#0b1324;background:#ffffff;border-left:4px solid #7e22ce;padding:8px 12px;border-radius:8px;line-height:1.45;"></div>
        </div>
        <script>
        (function(){{
          const pairs = {data_js};
          const colors = {{A:'#ef4444', T:'#3b82f6', G:'#eab308', C:'#22c55e', U:'#a855f7'}};
          const svg = document.getElementById('trSvg');
          const desc = document.getElementById('trDesc');
          const tabs = document.querySelectorAll('.tr-tab');
          const stepTexts = [
            "<b>Bước 1 — Khởi đầu:</b> <b>RNA Polymerase</b> nhận biết và bám vào vùng khởi động (Promoter) trên mạch gốc DNA, bắt đầu tháo xoắn cục bộ.",
            "<b>Bước 2 — Kéo dài:</b> Enzyme trượt dọc mạch mã gốc 3'→5', gắn ribonucleotide tự do theo nguyên tắc bổ sung (<b>A→U, T→A, G→C, C→G</b>) tạo mạch mRNA 5'→3'.",
            "<b>Bước 3 — Kết thúc:</b> Gặp tín hiệu kết thúc, RNA Polymerase dừng lại và giải phóng sợi <b>mRNA trưởng thành</b> đi ra tế bào chất."
          ];
          let stage = 0, timer = null;

          function updateTabs(){{
            tabs.forEach((t, idx)=>{{
              t.style.background = idx === stage ? '#6b21a8' : '#ffffff';
              t.style.color = idx === stage ? '#ffffff' : '#0f172a';
              t.style.borderColor = idx === stage ? '#581c87' : '#cbd5e1';
            }});
          }}

          function draw(){{
            const n = pairs.length, stepX = 56, startX = 66;
            let out = '<rect x="0" y="0" width="760" height="196" rx="12" fill="#ffffff" stroke="#cbd5e1"/>';
            out += `<line x1="32" y1="48" x2="728" y2="48" stroke="#065f46" stroke-width="4" stroke-linecap="round"/>`;
            out += `<text x="14" y="34" font-size="10.5" font-weight="800" fill="#065f46">DNA 3'→5'</text>`;

            const builtCount = stage === 0 ? 1 : (stage === 1 ? Math.ceil(n * 0.65) : n);
            for(let i=0;i<n;i++){{
              const x = startX + i * stepX;
              out += `<rect x="${{x-16}}" y="56" width="32" height="24" rx="6" fill="${{colors[pairs[i].dna]||'#64748b'}}"/>`;
              out += `<text x="${{x}}" y="73" text-anchor="middle" fill="#fff" font-weight="800" font-size="13">${{pairs[i].dna}}</text>`;
              if(i < builtCount){{
                const yRna = stage === 2 ? 132 : 114;
                if(stage !== 2){{
                  out += `<line x1="${{x}}" y1="80" x2="${{x}}" y2="${{yRna}}" stroke="#9333ea" stroke-width="2" stroke-dasharray="3,2"/>`;
                }}
                out += `<rect x="${{x-16}}" y="${{yRna}}" width="32" height="24" rx="6" fill="${{colors[pairs[i].rna]||'#a855f7'}}"/>`;
                out += `<text x="${{x}}" y="${{yRna+17}}" text-anchor="middle" fill="#fff" font-weight="800" font-size="13">${{pairs[i].rna}}</text>`;
              }}
            }}

            if(stage === 0){{
              out += `<ellipse cx="${{startX}}" cy="96" rx="34" ry="44" fill="rgba(168,85,247,0.18)" stroke="#7e22ce" stroke-width="2.5"/>`;
              out += `<text x="${{startX}}" y="168" text-anchor="middle" font-size="10.5" font-weight="800" fill="#6b21a8">Bám Promoter</text>`;
            }} else if(stage === 1){{
              const ex = startX + (builtCount - 1) * stepX;
              out += `<ellipse cx="${{ex}}" cy="96" rx="34" ry="44" fill="rgba(168,85,247,0.22)" stroke="#7e22ce" stroke-width="2.5"/>`;
              out += `<text x="${{ex}}" y="168" text-anchor="middle" font-size="10.5" font-weight="800" fill="#6b21a8">RNA Polymerase →</text>`;
            }} else {{
              out += `<rect x="275" y="164" width="210" height="22" rx="11" fill="#059669"/><text x="380" y="179" text-anchor="middle" fill="#fff" font-size="11" font-weight="800">Giải phóng mRNA (5'→3') ✓</text>`;
            }}

            svg.innerHTML = out;
            desc.innerHTML = stepTexts[stage];
            updateTabs();
          }}

          function play(){{ if(timer) return; timer = setInterval(()=>{{ stage = (stage + 1) % 3; draw(); }}, 2400); }}
          function stop(){{ clearInterval(timer); timer = null; }}
          tabs.forEach(t=>t.onclick = ()=>{{ stop(); stage = Number(t.dataset.s); draw(); }});
          document.getElementById('trPlay').onclick = play;
          document.getElementById('trPause').onclick = stop;
          document.getElementById('trPrev').onclick = ()=>{{ stop(); stage = (stage + 2) % 3; draw(); }};
          document.getElementById('trNext').onclick = ()=>{{ stop(); stage = (stage + 1) % 3; draw(); }};
          draw();
        }})();
        </script>
        """
        components.html(html, height=345)

    elif process == "translation":
        sample_aa = aa_list[:8] if aa_list else [{"codon": "AUG", "name": "Met"}]
        data_js = json.dumps([{"codon": x["codon"], "name": x["name"]} for x in sample_aa])
        html = f"""
        <div style="background:linear-gradient(135deg,#f0f9ff 0%,#f8fafc 100%);border:1.5px solid #0284c7;border-radius:16px;padding:14px;font-family:system-ui,-apple-system,sans-serif;box-shadow:0 4px 12px rgba(2,132,199,0.08);">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
            <strong style="color:#0369a1;font-size:13.5px;">🚀 Hoạt ảnh Dịch mã — 3 Bước (mRNA → Chuỗi Polypeptide)</strong>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              <button id="tlPrev" style="background:#e2e8f0;color:#0f172a;border:1px solid #94a3b8;border-radius:8px;padding:5px 10px;font-weight:700;cursor:pointer;">◀ Trước</button>
              <button id="tlPlay" style="background:#0369a1;color:#fff;border:none;border-radius:8px;padding:5px 12px;font-weight:700;cursor:pointer;">▶ Tự chạy</button>
              <button id="tlPause" style="background:#e2e8f0;color:#0f172a;border:1px solid #94a3b8;border-radius:8px;padding:5px 10px;font-weight:700;cursor:pointer;">⏸ Dừng</button>
              <button id="tlNext" style="background:#065f46;color:#fff;border:none;border-radius:8px;padding:5px 10px;font-weight:700;cursor:pointer;">Sau ▶</button>
            </div>
          </div>

          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px;">
            <button data-s="0" class="tl-tab" style="padding:6px;border-radius:8px;border:1.5px solid #cbd5e1;background:#fff;font-size:11.5px;font-weight:700;cursor:pointer;color:#0f172a;">Bước 1 · Khởi đầu</button>
            <button data-s="1" class="tl-tab" style="padding:6px;border-radius:8px;border:1.5px solid #cbd5e1;background:#fff;font-size:11.5px;font-weight:700;cursor:pointer;color:#0f172a;">Bước 2 · Kéo dài</button>
            <button data-s="2" class="tl-tab" style="padding:6px;border-radius:8px;border:1.5px solid #cbd5e1;background:#fff;font-size:11.5px;font-weight:700;cursor:pointer;color:#0f172a;">Bước 3 · Kết thúc</button>
          </div>

          <div style="overflow-x:auto;">
            <svg id="tlSvg" width="760" height="210" viewBox="0 0 760 210" style="display:block;max-width:100%;height:auto;"></svg>
          </div>
          <div id="tlDesc" style="margin-top:8px;font-size:12.5px;color:#0b1324;background:#ffffff;border-left:4px solid #0284c7;padding:8px 12px;border-radius:8px;line-height:1.45;"></div>
        </div>
        <script>
        (function(){{
          const items = {data_js};
          const svg = document.getElementById('tlSvg');
          const desc = document.getElementById('tlDesc');
          const tabs = document.querySelectorAll('.tl-tab');
          const stepTexts = [
            "<b>Bước 1 — Khởi đầu:</b> Tiểu phần nhỏ của <b>Ribosome</b> bám vào mRNA tại codon mở đầu (<b>AUG</b>). Phân tử <b>tRNA</b> mang axit amin Methionine (Met) khớp vào codon.",
            "<b>Bước 2 — Kéo dài:</b> Ribosome dịch chuyển từng bộ ba codon theo chiều 5'→3'. Các phân tử tRNA lần lượt mang axit amin tương ứng đến nối bằng liên kết peptide.",
            "<b>Bước 3 — Kết thúc:</b> Khi gặp codon kết thúc (UAA / UAG / UGA), ribosome tách rời khỏi mRNA và giải phóng <b>chuỗi polypeptide hoàn chỉnh</b>."
          ];
          let stage = 0, timer = null;

          function updateTabs(){{
            tabs.forEach((t, idx)=>{{
              t.style.background = idx === stage ? '#0369a1' : '#ffffff';
              t.style.color = idx === stage ? '#ffffff' : '#0f172a';
              t.style.borderColor = idx === stage ? '#075985' : '#cbd5e1';
            }});
          }}

          function draw(){{
            const n = items.length, stepX = 84, startX = 68;
            let out = '<rect x="0" y="0" width="760" height="210" rx="12" fill="#ffffff" stroke="#cbd5e1"/>';
            out += `<line x1="26" y1="146" x2="734" y2="146" stroke="#7e22ce" stroke-width="5" stroke-linecap="round"/>`;
            out += `<text x="14" y="176" font-size="10.5" font-weight="800" fill="#6b21a8">mRNA (5'→3')</text>`;

            const built = stage === 0 ? 1 : (stage === 1 ? Math.max(2, Math.ceil(n * 0.7)) : n);
            for(let i=0;i<n;i++){{
              const x = startX + i * stepX;
              const active = i === built - 1 && stage !== 2;
              out += `<rect x="${{x-30}}" y="132" width="60" height="28" rx="7" fill="${{active?'#0284c7':'#f3e8ff'}}" stroke="#7e22ce" stroke-width="2"/>`;
              out += `<text x="${{x}}" y="151" text-anchor="middle" fill="${{active?'#fff':'#581c87'}}" font-family="monospace" font-weight="800" font-size="13">${{items[i].codon}}</text>`;
            }}

            if(stage !== 2){{
              const rx = startX + (built - 1) * stepX;
              out += `<rect x="${{rx-42}}" y="94" width="84" height="86" rx="28" fill="rgba(2,132,199,0.16)" stroke="#0284c7" stroke-width="2.5"/>`;
              out += `<text x="${{rx}}" y="193" text-anchor="middle" font-size="10.5" font-weight="800" fill="#0369a1">Ribosome</text>`;
            }}

            for(let i=0;i<built;i++){{
              const cx = startX + i * stepX;
              const cy = stage === 2 ? 48 : 58;
              if(i > 0){{
                out += `<line x1="${{cx-stepX+22}}" y1="${{cy}}" x2="${{cx-22}}" y2="${{cy}}" stroke="#059669" stroke-width="3.5"/>`;
              }}
              const isStop = items[i].name === 'STOP';
              out += `<circle cx="${{cx}}" cy="${{cy}}" r="22" fill="${{isStop?'#64748b':'#10b981'}}" stroke="#064e3b" stroke-width="2"/>`;
              out += `<text x="${{cx}}" y="${{cy+4}}" text-anchor="middle" fill="#fff" font-weight="800" font-size="11.5">${{items[i].name}}</text>`;
            }}

            if(stage === 2){{
              out += `<rect x="255" y="88" width="250" height="24" rx="12" fill="#059669"/><text x="380" y="104" text-anchor="middle" fill="#fff" font-size="11" font-weight="800">Giải phóng chuỗi Polypeptide ✓</text>`;
            }}

            svg.innerHTML = out;
            desc.innerHTML = stepTexts[stage];
            updateTabs();
          }}

          function play(){{ if(timer) return; timer = setInterval(()=>{{ stage = (stage + 1) % 3; draw(); }}, 2400); }}
          function stop(){{ clearInterval(timer); timer = null; }}
          tabs.forEach(t=>t.onclick = ()=>{{ stop(); stage = Number(t.dataset.s); draw(); }});
          document.getElementById('tlPlay').onclick = play;
          document.getElementById('tlPause').onclick = stop;
          document.getElementById('tlPrev').onclick = ()=>{{ stop(); stage = (stage + 2) % 3; draw(); }};
          document.getElementById('tlNext').onclick = ()=>{{ stop(); stage = (stage + 1) % 3; draw(); }};
          draw();
        }})();
        </script>
        """
        components.html(html, height=360)

def render_strand_svg(
    top_seq: str,
    bot_seq: str,
    top_label: str,
    bot_label: str,
    diff_indices=None,
    allow_rna: bool = False,
) -> None:
    """Vẽ mô hình chuỗi kép với mũi tên ăn khớp A↔T/U, G↔C; A-C và T-G lệch hình không khớp."""
    if not top_seq:
        return
    if diff_indices is None:
        diff_indices = set()

    step = 74
    left_pad = 108
    n = min(len(top_seq), len(bot_seq))
    svg_w = max(680, left_pad + n * step + 54)
    svg_h = 286

    y_top_back = 48
    y_top_base = 98
    y_bot_base = 188
    y_bot_back = 238

    elems = [
        '<defs><filter id="cardShadow" x="-25%" y="-25%" width="150%" height="150%">'
        '<feDropShadow dx="0" dy="2.5" stdDeviation="2.5" flood-color="#064e3b" flood-opacity="0.14"/>'
        '</filter></defs>'
    ]
    elems.append(
        f'<rect x="0" y="0" width="{svg_w}" height="{svg_h}" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.8"/>'
    )
    elems.append(f'<text x="16" y="{y_top_back + 4}" font-size="11" font-weight="800" fill="#065f46">{top_label}</text>')
    elems.append(f'<text x="16" y="{y_bot_back + 4}" font-size="11" font-weight="800" fill="#065f46">{bot_label}</text>')

    # Liên kết phosphodiester (P-D)
    for i in range(n - 1):
        x1 = left_pad + i * step + 13
        x2 = left_pad + (i + 1) * step - 13
        elems.append(
            f'<line x1="{x1}" y1="{y_top_back}" x2="{x2}" y2="{y_top_back}" stroke="#047857" stroke-width="4.2" stroke-linecap="round"/>'
        )
        elems.append(
            f'<line x1="{x1}" y1="{y_bot_back}" x2="{x2}" y2="{y_bot_back}" stroke="#047857" stroke-width="4.2" stroke-linecap="round"/>'
        )
        mid_x = (x1 + x2) / 2
        elems.append(f'<text x="{mid_x}" y="{y_top_back - 11}" text-anchor="middle" font-size="9" fill="#059669" font-weight="700">P-D</text>')

    for i in range(n):
        cx = left_pad + i * step
        b_top = top_seq[i]
        b_bot = bot_seq[i]
        bg_t, fg_t, br_t = BASE_COLORS.get(b_top, ("#e2e8f0", "#0f172a", "#94a3b8"))
        bg_b, fg_b, br_b = BASE_COLORS.get(b_bot, ("#e2e8f0", "#0f172a", "#94a3b8"))

        matched = is_valid_pair(b_top, b_bot, allow_rna=allow_rna)

        if i in diff_indices or not matched:
            elems.append(
                f'<rect x="{cx - 29}" y="20" width="58" height="{svg_h - 40}" rx="14" '
                f'fill="rgba(220,38,38,0.08)" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="4,3"/>'
            )

        # Phosphate (P)
        elems.append(f'<circle cx="{cx}" cy="{y_top_back}" r="11.5" fill="#065f46" stroke="#10b981" stroke-width="2"/>')
        elems.append(f'<text x="{cx}" y="{y_top_back + 4}" text-anchor="middle" font-size="9.5" font-weight="800" fill="#ecfdf5">P</text>')
        elems.append(f'<circle cx="{cx}" cy="{y_bot_back}" r="11.5" fill="#065f46" stroke="#10b981" stroke-width="2"/>')
        elems.append(f'<text x="{cx}" y="{y_bot_back + 4}" text-anchor="middle" font-size="9.5" font-weight="800" fill="#ecfdf5">P</text>')

        # Đường nối P -> bazơ nitơ
        elems.append(f'<line x1="{cx}" y1="{y_top_back + 11.5}" x2="{cx}" y2="{y_top_base - 15}" stroke="#065f46" stroke-width="2.5"/>')
        elems.append(f'<line x1="{cx}" y1="{y_bot_back - 11.5}" x2="{cx}" y2="{y_bot_base + 15}" stroke="#065f46" stroke-width="2.5"/>')

        # Mũi tên ăn khớp trên & dưới
        d_top = _arrow_path(cx, y_top_base, b_top, is_top=True)
        d_bot = _arrow_path(cx, y_bot_base, b_bot, is_top=False)
        elems.append(f'<path d="{d_top}" fill="{bg_t}" stroke="{br_t}" stroke-width="2.3" stroke-linejoin="round" filter="url(#cardShadow)"/>')
        elems.append(f'<text x="{cx}" y="{y_top_base + 2}" text-anchor="middle" font-size="14.5" font-weight="900" fill="{fg_t}">{b_top}</text>')

        elems.append(f'<path d="{d_bot}" fill="{bg_b}" stroke="{br_b}" stroke-width="2.3" stroke-linejoin="round" filter="url(#cardShadow)"/>')
        elems.append(f'<text x="{cx}" y="{y_bot_base + 8}" text-anchor="middle" font-size="14.5" font-weight="900" fill="{fg_b}">{b_bot}</text>')

        # Số thứ tự
        elems.append(f'<text x="{cx}" y="14" text-anchor="middle" font-size="9.5" fill="#64748b" font-weight="700">#{i+1}</text>')

        # Liên kết hydrogen hoặc dấu X đỏ nếu không khớp (vd A-C, T-G)
        if matched:
            is_gc = {b_top, b_bot} == {"G", "C"}
            offsets = [-6.5, 0, 6.5] if is_gc else [-4, 4]
            for off in offsets:
                elems.append(
                    f'<line x1="{cx + off}" y1="{y_top_base + 25}" x2="{cx + off}" y2="{y_bot_base - 25}" '
                    f'stroke="#059669" stroke-width="2.2" stroke-dasharray="3.5,3.5"/>'
                )
        else:
            mid_y = (y_top_base + y_bot_base) / 2
            elems.append(f'<text x="{cx}" y="{mid_y + 4}" text-anchor="middle" font-size="14" font-weight="900" fill="#dc2626">✕</text>')

    html = f"""
    <div class="svg-scroll-wrap">
      <svg width="{svg_w}" height="{svg_h}" viewBox="0 0 {svg_w} {svg_h}" xmlns="http://www.w3.org/2000/svg"
           style="font-family:system-ui,-apple-system,sans-serif;">
        {''.join(elems)}
      </svg>
    </div>
    <div class="svg-legend-main">
      <strong>Mũi tên ăn khớp:</strong>
      <span style="background:#fee2e2;color:#991b1b;border:1.5px solid #ef4444;padding:2px 9px;border-radius:999px;font-weight:800;">A (Đỏ · Mũi tên nhọn) ↔ T (Xanh dương · Lõm V)</span>
      <span style="background:#fef9c3;color:#854d0e;border:1.5px solid #eab308;padding:2px 9px;border-radius:999px;font-weight:800;">G (Vàng · Mũi tên vuông) ↔ C (Xanh lá · Lõm vuông)</span>
      <span style="background:#f3e8ff;color:#6b21a8;border:1.5px solid #a855f7;padding:2px 9px;border-radius:999px;font-weight:800;">U (Tím · Lõm V - mRNA)</span>
    </div>
    <div class="svg-legend-sub">
      <strong>Không khớp:</strong>
      <span style="display:inline-block;margin:0 8px 0 0;color:#b91c1c;"><strong>A–C</strong> (nhọn vs lõm vuông) và <strong>T–G</strong> (lõm V vs mũi tên vuông) hiện <strong>✕</strong> đỏ, không liên kết được.</span>
      <span style="display:inline-block;">━━ <strong>P–D</strong>: Phosphodiester · ┆┆/┆┆┆: Hydrogen (2/3 liên kết)</span>
    </div>
    """
    components.html(html, height=405, scrolling=True)


def render_aa_cards(aa_list: list, compare_list=None) -> None:
    if not aa_list:
        st.caption("Chưa tạo được chuỗi polypeptide.")
        return

    cards_html = ['<div style="display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 14px;">']
    for idx, item in enumerate(aa_list):
        bg, fg, _ = STYLE_MAP.get(item["cls"], ("#dcfce7", "#064e3b", ""))
        is_diff = (
            compare_list is not None
            and idx < len(compare_list)
            and compare_list[idx]["name"] != item["name"]
        )
        border = "2.5px solid #dc2626;box-shadow:0 0 0 3px rgba(220,38,38,0.18)" if is_diff else "1px solid #a7f3d0"
        cards_html.append(
            f'<div style="background:{bg};color:{fg};border:{border};border-radius:11px;'
            f'padding:7px 10px;min-width:62px;flex:1 1 68px;max-width:110px;text-align:center;">'
            f'<div style="font-weight:800;font-size:13px;">{item["name"]}</div>'
            f'<div style="font-family:monospace;font-size:11px;opacity:0.88;">{item["codon"]}</div>'
            f"</div>"
        )
    cards_html.append("</div>")
    st.markdown("".join(cards_html), unsafe_allow_html=True)


def render_legend() -> None:
    items = [
        STYLE_MAP["hydrophobic"],
        STYLE_MAP["polar"],
        STYLE_MAP["positive"],
        STYLE_MAP["negative"],
        STYLE_MAP["stop"],
    ]
    parts = [
        f'<span style="background:{bg};color:{fg};border:1px solid #a7f3d0;padding:4px 11px;'
        f'border-radius:999px;font-size:12px;font-weight:700;">{label}</span>'
        for bg, fg, label in items
    ]
    st.markdown(
        '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;">' + "".join(parts) + "</div>",
        unsafe_allow_html=True,
    )


def render_stats_bar(stats: dict, title: str) -> None:
    st.markdown(f"**{title}** (tổng {stats['total']} axit amin mã hóa)")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Kỵ nước", f"{stats['pcts']['hydrophobic']}%", f"{stats['counts']['hydrophobic']} AA")
    c2.metric("Phân cực", f"{stats['pcts']['polar']}%", f"{stats['counts']['polar']} AA")
    c3.metric("Tích điện (+)", f"{stats['pcts']['positive']}%", f"{stats['counts']['positive']} AA")
    c4.metric("Tích điện (-)", f"{stats['pcts']['negative']}%", f"{stats['counts']['negative']} AA")

    if stats["total"] > 0:
        if stats["pcts"]["hydrophobic"] >= 50:
            st.caption("Gợi ý cuộn gập: Chuỗi có xu hướng kỵ nước cao → dễ cuộn vào lõi protein hoặc nằm xuyên màng.")
        elif stats["pcts"]["positive"] + stats["pcts"]["negative"] >= 35:
            st.caption("Gợi ý cuộn gập: Nhiều axit amin tích điện → dễ tan trong nước, tương tác bề mặt hoặc gắn DNA/cơ chất.")
        else:
            st.caption("Gợi ý cuộn gập: Cân bằng kỵ nước / ưa nước → cấu trúc hình cầu điển hình trong tế bào chất.")


def render_nu_diffs(wt_seq: str, mut_seq: str):
    max_len = max(len(wt_seq), len(mut_seq))
    diffs = []
    diff_indices = set()
    for i in range(max_len):
        a = wt_seq[i] if i < len(wt_seq) else "-"
        b = mut_seq[i] if i < len(mut_seq) else "-"
        if a != b:
            diff_indices.add(i)
            diffs.append({"Vị trí": i + 1, "Gốc": a, "Đột biến": b})
    if diffs:
        st.markdown("**Các vị trí nucleotide sai khác:**")
        st.dataframe(diffs, use_container_width=True, hide_index=True)
    return diff_indices


if "wt_seq" not in st.session_state:
    st.session_state.wt_seq = DEFAULT_WT
if "mut_seq" not in st.session_state:
    st.session_state.mut_seq = DEFAULT_MUT
if "preset_name" not in st.session_state:
    st.session_state.preset_name = "Tự nhập chuỗi"
if "device_mode" not in st.session_state:
    st.session_state.device_mode = None  # "mobile" | "tablet" | "desktop"

DEVICE_LABELS = {
    "mobile": "📱 Điện thoại",
    "tablet": "📲 Máy tính bảng",
    "desktop": "💻 Máy tính xách tay",
}

if st.session_state.device_mode is None:
    st.markdown(
        """
        <div class="bio-hero" style="text-align:center;padding:34px 24px;">
          <h1>🌿 Central Dogma Lab — Hóa Sinh Xanh</h1>
          <p>Vui lòng chọn thiết bị bạn đang sử dụng để tối ưu bố cục, cỡ chữ và mô hình DNA/mRNA</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("### Chọn thiết bị để bắt đầu")
    dc1, dc2, dc3 = st.columns(3)
    with dc1:
        if st.button("📱 Điện thoại\n\nGiao diện gọn · Nút bấm lớn", use_container_width=True, key="pick_mobile"):
            st.session_state.device_mode = "mobile"
            st.rerun()
    with dc2:
        if st.button("📲 Máy tính bảng\n\nBố cục cân đối dọc/ngang", use_container_width=True, key="pick_tablet"):
            st.session_state.device_mode = "tablet"
            st.rerun()
    with dc3:
        if st.button("💻 Máy tính xách tay\n\nKhung rộng tối đa 1280px", use_container_width=True, key="pick_desktop"):
            st.session_state.device_mode = "desktop"
            st.rerun()
    st.stop()

# Áp dụng CSS ghi đè theo thiết bị đã chọn (ngoài media query tự động)
_dev = st.session_state.device_mode
if _dev == "mobile":
    st.markdown(
        """
        <style>
          .main .block-container { max-width: 480px !important; padding-left: 0.75rem !important; padding-right: 0.75rem !important; }
          .bio-hero { padding: 16px 16px !important; border-radius: 14px !important; }
          .bio-hero h1 { font-size: 1.28rem !important; }
          .stButton > button, .stDownloadButton > button { min-height: 46px !important; font-size: 0.9rem !important; }
          .svg-scroll-wrap svg { max-width: none !important; width: auto !important; height: 244px !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
elif _dev == "tablet":
    st.markdown(
        """
        <style>
          .main .block-container { max-width: 860px !important; padding-left: 1.15rem !important; padding-right: 1.15rem !important; }
          .bio-hero { padding: 20px 22px !important; }
          .bio-hero h1 { font-size: 1.5rem !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <style>
          .main .block-container { max-width: 1280px !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="bio-hero">
      <h1>🌿 Central Dogma Lab — Hóa Sinh Xanh</h1>
      <p>Tái bản DNA → Phiên mã tạo mRNA → Dịch mã chuỗi polypeptide → Tổng hợp protein & Biểu hiện tính trạng</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("🌱 Bộ dữ liệu tính trạng mẫu")
    selected_preset = st.selectbox("Chọn ví dụ minh họa STEM", list(PRESETS.keys()))
    if selected_preset != st.session_state.preset_name:
        st.session_state.preset_name = selected_preset
        st.session_state.wt_seq = PRESETS[selected_preset]["wt"]
        st.session_state.mut_seq = PRESETS[selected_preset]["mut"]
        st.rerun()

    st.info(PRESETS[selected_preset]["desc"])
    st.divider()
    st.caption(f"Thiết bị hiện tại: **{DEVICE_LABELS[st.session_state.device_mode]}**")
    if st.button("🔄 Đổi thiết bị", use_container_width=True):
        st.session_state.device_mode = None
        st.rerun()

col_cfg1, col_cfg2 = st.columns(2)
with col_cfg1:
    input_type = st.selectbox(
        "Loại chuỗi đầu vào",
        options=["template", "coding", "mrna"],
        format_func=lambda x: {
            "template": "DNA mạch mã gốc (3' → 5')",
            "coding": "DNA mạch bổ sung (5' → 3')",
            "mrna": "mRNA (5' → 3')",
        }[x],
    )
with col_cfg2:
    frame_mode = st.selectbox(
        "Chế độ dịch mã",
        options=["aug", "start"],
        format_func=lambda x: {
            "aug": "Bắt đầu từ codon mở đầu (AUG)",
            "start": "Dịch thẳng từ nucleotide đầu tiên",
        }[x],
    )

col_in1, col_in2 = st.columns(2)
with col_in1:
    st.session_state.wt_seq = st.text_area("Chuỗi gốc (Wild-type)", value=st.session_state.wt_seq, height=90)
with col_in2:
    st.session_state.mut_seq = st.text_area("Chuỗi so sánh / Đột biến (tùy chọn)", value=st.session_state.mut_seq, height=90)

b1, b2, b3, b4 = st.columns(4)
with b1:
    if st.button("⚡ Đột biến thay thế", use_container_width=True):
        cleaned = clean_seq(st.session_state.wt_seq, input_type)
        st.session_state.mut_seq = mutate_seq(cleaned, input_type, "sub")
        st.rerun()
with b2:
    if st.button("➖ Đột biến mất 1 nu", use_container_width=True):
        cleaned = clean_seq(st.session_state.wt_seq, input_type)
        st.session_state.mut_seq = mutate_seq(cleaned, input_type, "del")
        st.rerun()
with b3:
    if st.button("➕ Đột biến thêm 1 nu", use_container_width=True):
        cleaned = clean_seq(st.session_state.wt_seq, input_type)
        st.session_state.mut_seq = mutate_seq(cleaned, input_type, "ins")
        st.rerun()
with b4:
    if st.button("🗑️ Xóa chuỗi so sánh", use_container_width=True):
        st.session_state.mut_seq = ""
        st.rerun()

wt_clean = clean_seq(st.session_state.wt_seq, input_type)
wt_mrna = to_mrna(wt_clean, input_type)
wt_aa, wt_warn = translate(wt_mrna, frame_mode)
wt_stats = aa_biochem_stats(wt_aa)

mut_clean = clean_seq(st.session_state.mut_seq, input_type)
mut_mrna = to_mrna(mut_clean, input_type) if mut_clean else ""
mut_aa, mut_warn = translate(mut_mrna, frame_mode) if mut_clean else ([], None)
mut_stats = aa_biochem_stats(mut_aa) if mut_clean else None

diff_dna = (
    {
        i
        for i in range(max(len(wt_clean), len(mut_clean)))
        if (wt_clean[i] if i < len(wt_clean) else "-") != (mut_clean[i] if i < len(mut_clean) else "-")
    }
    if mut_clean
    else set()
)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. Tái bản DNA",
    "2. Phiên mã & Dịch mã",
    "3. Tính chất hóa sinh & Protein",
    "4. Biểu hiện tính trạng",
    "5. Thử ghép cặp sai (A-C / T-G)",
])

with tab1:
    st.subheader("Mô hình Tái bản DNA (mũi tên ăn khớp & liên kết phosphodiester)")
    if input_type == "mrna":
        st.info("Đầu vào hiện đang là **mRNA**. Hãy chuyển sang **DNA mạch mã gốc (3' → 5')** hoặc **DNA mạch bổ sung (5' → 3')** để xem mô hình mạch đôi DNA.")
    else:
        comp_wt = dna_complement(wt_clean)
        st.markdown("**Chuỗi gốc (Wild-type):**")
        top_lbl = "3'→5' (gốc)" if input_type == "template" else "5'→3' (bổ sung)"
        bot_lbl = "5'→3' (mới)" if input_type == "template" else "3'→5' (mới)"
        render_process_animation("replication", wt_clean, comp_wt, wt_mrna, wt_aa)
        render_strand_svg(wt_clean, comp_wt, top_lbl, bot_lbl, allow_rna=False)
        st.caption(f"Chiều dài: {len(wt_clean)} cặp nu · Hàm lượng GC: {gc_percent(wt_clean)}%")

        if mut_clean:
            comp_mut = dna_complement(mut_clean)
            st.markdown("**Chuỗi đột biến (đánh dấu khung đỏ vị trí sai khác):**")
            render_strand_svg(mut_clean, comp_mut, top_lbl, bot_lbl, diff_indices=diff_dna, allow_rna=False)
            st.caption(f"Chiều dài: {len(mut_clean)} cặp nu ({len(mut_clean) - len(wt_clean):+d}) · Hàm lượng GC: {gc_percent(mut_clean)}%")
            render_nu_diffs(wt_clean, mut_clean)

with tab2:
    st.subheader("Phiên mã tạo mRNA & Dịch mã tạo chuỗi polypeptide")
    render_process_animation("transcription", wt_clean, dna_complement(wt_clean), wt_mrna, wt_aa)
    render_process_animation("translation", wt_clean, dna_complement(wt_clean), wt_mrna, wt_aa)
    if input_type == "template":
        st.markdown("**Mô hình cặp bắt đôi DNA gốc ↔ mRNA đang phiên mã:**")
        render_strand_svg(wt_clean, wt_mrna, "3'→5' DNA", "5'→3' mRNA", allow_rna=True)

    m1, m2, m3 = st.columns(3)
    m1.metric("Chiều dài mRNA gốc", f"{len(wt_mrna)} nu")
    m2.metric("Hàm lượng GC", f"{gc_percent(wt_mrna)}%")
    m3.metric("Số codon / AA", f"{len(wt_aa)}")
    st.code(wt_mrna or "(trống)", language="text")
    if wt_warn:
        st.warning(wt_warn)
    render_aa_cards(wt_aa)

    if mut_clean:
        level, message = diagnose_mutation(wt_mrna, wt_aa, mut_mrna, mut_aa)
        st.divider()
        getattr(st, level)(message)
        n1, n2, n3 = st.columns(3)
        n1.metric("Chiều dài mRNA đột biến", f"{len(mut_mrna)} nu", delta=f"{len(mut_mrna) - len(wt_mrna):+d} nu")
        n2.metric("Hàm lượng GC đột biến", f"{gc_percent(mut_mrna)}%", delta=f"{gc_percent(mut_mrna) - gc_percent(wt_mrna):+.1f}%")
        n3.metric("Số codon / AA đột biến", f"{len(mut_aa)}", delta=f"{len(mut_aa) - len(wt_aa):+d}")
        st.code(mut_mrna, language="text")
        if mut_warn:
            st.warning(mut_warn)
        render_aa_cards(mut_aa, compare_list=wt_aa)
        render_nu_diffs(wt_mrna, mut_mrna)

    render_legend()

with tab3:
    st.subheader("Phân tích tính chất hóa sinh chuỗi polypeptide")
    render_stats_bar(wt_stats, "Chuỗi gốc (Wild-type)")
    if mut_stats:
        st.divider()
        render_stats_bar(mut_stats, "Chuỗi đột biến")

with tab4:
    st.subheader("Liên hệ biểu hiện tính trạng (Kiểu hình)")
    preset_info = PRESETS[selected_preset]
    p1, p2 = st.columns(2)
    with p1:
        st.success(f"**Kiểu hình gốc (Wild-type):**\n\n{preset_info['phenotype_wt']}")
    with p2:
        if mut_clean:
            _, msg = diagnose_mutation(wt_mrna, wt_aa, mut_mrna, mut_aa)
            st.warning(f"**Kiểu hình dự đoán khi đột biến:**\n\n{preset_info['phenotype_mut']}\n\n*Chẩn đoán phân tử:* {msg}")
        else:
            st.info("Hãy nhập chuỗi đột biến hoặc chọn một trong các nút tạo đột biến để so sánh kiểu hình.")

with tab5:
    st.subheader("Thử ghép cặp sai — trực quan lý do A–C và T–G không liên kết")
    st.caption("Chọn một nucleotide trên và một nucleotide dưới để xem hình mũi tên có ăn khớp hay bị chặn (✕).")
    tc1, tc2 = st.columns(2)
    with tc1:
        test_top = st.selectbox("Nucleotide mạch trên", ["A", "T", "G", "C", "U"], index=0)
    with tc2:
        test_bot = st.selectbox("Nucleotide mạch dưới", ["C", "G", "T", "A", "U"], index=0)

    render_strand_svg(test_top, test_bot, "Mạch trên", "Mạch dưới", allow_rna=True)
    if is_valid_pair(test_top, test_bot, allow_rna=True):
        st.success(f"Cặp **{test_top} – {test_bot}** ăn khớp: mũi tên lồi khớp đúng khuyết lõm, tạo được liên kết hydrogen.")
    else:
        st.error(f"Cặp **{test_top} – {test_bot}** KHÔNG khớp: hình dạng lệch nhau (mũi tên nhọn vs lõm vuông, hoặc lõm V vs mũi tên vuông), không thể liên kết chuẩn.")

report = {
    "preset": selected_preset,
    "input_type": input_type,
    "frame_mode": frame_mode,
    "wild_type": {
        "mrna": wt_mrna,
        "gc_percent": gc_percent(wt_mrna),
        "amino_acids": wt_aa,
        "biochem_stats": wt_stats,
    },
}
if mut_clean:
    _, message = diagnose_mutation(wt_mrna, wt_aa, mut_mrna, mut_aa)
    report["mutant"] = {
        "diagnosis": message,
        "mrna": mut_mrna,
        "gc_percent": gc_percent(mut_mrna),
        "amino_acids": mut_aa,
        "biochem_stats": mut_stats,
    }

st.divider()
st.download_button(
    label="⬇️ Tải báo cáo phân tích (JSON)",
    data=json.dumps(report, ensure_ascii=False, indent=2),
    file_name="central_dogma_report.json",
    mime="application/json",
)

