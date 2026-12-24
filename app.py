import json
import random
import streamlit as st

st.set_page_config(
    page_title="DNA/RNA Analyzer & Dịch mã Protein (Central Dogma)",
    page_icon="🧬",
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

STYLE_MAP = {
    "hydrophobic": ("#fef3c7", "#92400e", "Kỵ nước"),
    "polar": ("#dcfce7", "#166534", "Phân cực trung tính"),
    "positive": ("#dbeafe", "#1e40af", "Tích điện dương (+)"),
    "negative": ("#fee2e2", "#991b1b", "Tích điện âm (-)"),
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


def render_aa_cards(aa_list: list, compare_list=None) -> None:
    if not aa_list:
        st.caption("Chưa tạo được chuỗi polypeptide.")
        return

    cards_html = ['<div style="display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 12px;">']
    for idx, item in enumerate(aa_list):
        bg, fg, _ = STYLE_MAP.get(item["cls"], ("#e2e8f0", "#0f172a", ""))
        is_diff = (
            compare_list is not None
            and idx < len(compare_list)
            and compare_list[idx]["name"] != item["name"]
        )
        border = "2px solid #dc2626" if is_diff else "1px solid rgba(0,0,0,0.08)"
        cards_html.append(
            f'<div style="background:{bg};color:{fg};border:{border};border-radius:8px;'
            f'padding:6px 10px;min-width:64px;text-align:center;">'
            f'<div style="font-weight:700;font-size:13px;">{item["name"]}</div>'
            f'<div style="font-family:monospace;font-size:11px;opacity:0.85;">{item["codon"]}</div>'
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
        f'<span style="background:{bg};color:{fg};padding:4px 10px;border-radius:6px;font-size:12px;font-weight:600;">{label}</span>'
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


if "wt_seq" not in st.session_state:
    st.session_state.wt_seq = DEFAULT_WT
if "mut_seq" not in st.session_state:
    st.session_state.mut_seq = DEFAULT_MUT
if "preset_name" not in st.session_state:
    st.session_state.preset_name = "Tự nhập chuỗi"

st.title("🧬 Central Dogma: Tái bản DNA → Phiên mã → Dịch mã → Biểu hiện tính trạng")
st.caption("Ứng dụng Hóa sinh độc lập trên Streamlit — mô phỏng đầy đủ luồng thông tin di truyền và chẩn đoán đột biến.")

with st.sidebar:
    st.header("Bộ dữ liệu tính trạng mẫu")
    selected_preset = st.selectbox("Chọn ví dụ minh họa STEM", list(PRESETS.keys()))
    if selected_preset != st.session_state.preset_name:
        st.session_state.preset_name = selected_preset
        st.session_state.wt_seq = PRESETS[selected_preset]["wt"]
        st.session_state.mut_seq = PRESETS[selected_preset]["mut"]
        st.rerun()

    st.info(PRESETS[selected_preset]["desc"])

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

tab1, tab2, tab3, tab4 = st.tabs([
    "1. Tái bản DNA",
    "2. Phiên mã & Dịch mã",
    "3. Tính chất hóa sinh & Protein",
    "4. Biểu hiện tính trạng",
])

with tab1:
    st.subheader("Tái bản DNA (bán bảo toàn & nguyên tắc bổ sung)")
    if input_type == "mrna":
        st.info("Đầu vào hiện đang là **mRNA**. Hãy chuyển sang **DNA mạch mã gốc (3' → 5')** hoặc **DNA mạch bổ sung (5' → 3')** để xem cặp mạch đôi DNA khi tái bản.")
    else:
        comp_wt = dna_complement(wt_clean)
        st.markdown("**Chuỗi gốc (Wild-type) — 2 mạch DNA:**")
        if input_type == "template":
            st.code(f"Mạch mã gốc (3' → 5'): {wt_clean}\nMạch mới bổ sung (5' → 3'): {comp_wt}", language="text")
        else:
            st.code(f"Mạch bổ sung (5' → 3'): {wt_clean}\nMạch khuôn mới (3' → 5'): {comp_wt}", language="text")
        st.caption(f"Chiều dài: {len(wt_clean)} cặp nu · Hàm lượng GC: {gc_percent(wt_clean)}%")

        if mut_clean:
            comp_mut = dna_complement(mut_clean)
            st.markdown("**Chuỗi đột biến — 2 mạch DNA sau tái bản:**")
            if input_type == "template":
                st.code(f"Mạch mã gốc (3' → 5'): {mut_clean}\nMạch mới bổ sung (5' → 3'): {comp_mut}", language="text")
            else:
                st.code(f"Mạch bổ sung (5' → 3'): {mut_clean}\nMạch khuôn mới (3' → 5'): {comp_mut}", language="text")
            st.caption(f"Chiều dài: {len(mut_clean)} cặp nu ({len(mut_clean) - len(wt_clean):+d}) · Hàm lượng GC: {gc_percent(mut_clean)}%")

with tab2:
    st.subheader("Phiên mã tạo mRNA & Dịch mã tạo chuỗi polypeptide")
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
