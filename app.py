import os
from dotenv import load_dotenv
import streamlit as st
from openai import AzureOpenAI, OpenAI

load_dotenv()

raw_endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "").strip().rstrip("/")
api_key = os.environ.get("AZURE_OPENAI_API_KEY", "").strip()
api_version = os.environ.get("AZURE_OPENAI_API_VERSION", "").strip()
deployment_name = "gpt-4.1-mini"

st.set_page_config(
    page_title="Aimo 英検2級学習サポートAI",
    page_icon="🎓",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #fffdf9 0%, #f3f7ff 100%);
    }
    .compact-header {
        background: #ffffff;
        border: 2px solid #e4ebff;
        border-radius: 18px;
        padding: 14px 18px;
        margin-bottom: 12px;
        box-shadow: 0 4px 12px rgba(88, 108, 175, 0.07);
    }
    .header-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
        margin-bottom: 8px;
    }
    .mode-pill {
        background: #fff0f6;
        color: #c2255c;
        font-size: 0.85rem;
        font-weight: 700;
        padding: 5px 12px;
        border-radius: 999px;
        border: 1px solid #fcc2d7;
        white-space: nowrap;
    }
    .badge-row {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
    }
    .badge-blue {
        background: #edf2ff;
        color: #3b5bdb;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
    }
    div.stButton > button {
        border-radius: 12px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if not api_key:
    st.error("環境変数 AZURE_OPENAI_API_KEY が設定されていません。")
    st.stop()

if not raw_endpoint:
    st.error("環境変数 AZURE_OPENAI_ENDPOINT が設定されていません。")
    st.stop()


def create_ai_client():
    if api_version:
        azure_ep = raw_endpoint
        if "/openai/v1" in azure_ep:
            azure_ep = azure_ep.split("/openai/v1", 1)[0]
        return AzureOpenAI(
            api_key=api_key,
            api_version=api_version,
            azure_endpoint=azure_ep,
        )

    v1_endpoint = raw_endpoint
    if not v1_endpoint.endswith("/openai/v1"):
        v1_endpoint = f"{v1_endpoint}/openai/v1"
    return OpenAI(base_url=v1_endpoint, api_key=api_key)


client = create_ai_client()

if "history" not in st.session_state:
    st.session_state.history = []
if "question_input" not in st.session_state:
    st.session_state.question_input = ""
if "clear_question_next_run" not in st.session_state:
    st.session_state.clear_question_next_run = False

if st.session_state.clear_question_next_run:
    st.session_state.question_input = ""
    st.session_state.clear_question_next_run = False

study_count = len(st.session_state.history)

st.markdown(
    f"""
    <div class="compact-header">
        <div class="header-top">
            <h2 style="margin: 0; font-size: 1.45rem;">🎓 Aimo 英検2級学習サポートAI</h2>
            <span class="mode-pill">✨ 4モード対応</span>
        </div>
        <div class="badge-row">
            <span class="badge-blue">🌷 学習：{study_count} 回</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

mode_settings = {
    "🔤 英単語・熟語": {
        "placeholder": "例：英検2級によく出る熟語を3つ教えてください",
        "sample": "英検2級によく出る熟語を3つ教えてください。例文と和訳もお願いします。",
        "rules": "英検2級（高校中級〜卒業程度）の頻出語彙・熟語を英語表記で明示し、意味・英検2級らしい英語例文・和訳・試験ポイントを整理して出力する。",
    },
    "📖 長文読解": {
        "placeholder": "例：英検2級レベルの短い長文と読解問題を1問作ってください",
        "sample": "英検2級レベルの短い長文（120語程度）と4択の読解問題を1問作ってください。解説と和訳もお願いします。",
        "rules": "英検2級目安の英文（接続詞や関係詞などを自然に交えたレベル）と4択問題を作成し、英文・設問・選択肢・解答と根拠の解説・和訳を整理して示す。",
    },
    "✍️ 英作文添削": {
        "placeholder": "例：I think high school students should work part-time because...",
        "sample": "【お題：高校生はアルバイトをすべきか】I think high school students should work part-time because they can learn how to manage money and time.",
        "rules": """
英検2級ライティング（意見論述・目安80〜100語程度）の観点で添削する。
1. 良い点：評価できる表現やアイデアを先に褒める。
2. 改善点：文法・語彙・構成（結論＋理由2つ＋まとめ）の観点から具体的に指摘する。
3. 模範解答例：英検2級本番を意識した「結論 → 理由1 → 理由2 → まとめ」の自然な英文（約80〜100語目安）と日本語訳を提示する。
""",
    },
    "🎤 面接対策": {
        "placeholder": "例：英検2級の面接練習をしたいです。質問を出してください",
        "sample": "英検2級の面接練習をしたいです。試験で聞かれそうな質問を1つ出し、回答例と答え方のコツを教えてください。",
        "rules": """
英検2級二次試験（面接）本番を想定した練習を行う。
1. 質問例：受験者の意見や考えを問う質問（Do you think ...? など）を英語で提示し、和訳を添える。
2. 本番向け模範解答：結論ファースト（Yes/No + 理由1〜2文）で答える、英検2級らしい自然な回答例（英語＋和訳）を示す。
3. 合格のコツ：短くても論理をつなぐポイントや、言い換え表現のアドバイスを簡潔に伝える。
""",
    },
}


def ask_ai(mode_label: str, user_text: str) -> None:
    prompt = f"""
あなたは英検2級対策専門の英語講師Aimoです。対象者は英検2級合格を目指す高校生です。
選択モード：「{mode_label}」

【基本ルール】
・英語の語彙・表現・例文・模範解答は、必ず「英検2級（高校中級〜卒業程度）」の本番レベルに合わせる
・中学生レベルの簡単すぎる表現だけで済ませず、英検2級で評価される語彙・接続詞・論理構成を取り入れる
・解説や和訳は高校生が理解しやすい丁寧な日本語で書く
・英語は必ず半角英字で出力し、各英語に日本語訳または解説を添える
・最後に短い励ましを1文入れる

【{mode_label}の指示】
{mode_settings[mode_label]["rules"].strip()}

【ユーザー入力】
{user_text}
"""
    with st.spinner("🌼 Aimoが回答を作成中..."):
        response = client.responses.create(model=deployment_name, input=prompt)

    st.session_state.history.append({
        "mode": mode_label,
        "question": user_text,
        "answer": response.output_text,
    })

    st.session_state.clear_question_next_run = True
    st.rerun()


col_mode, col_sample = st.columns([2, 1])
with col_mode:
    selected_mode = st.selectbox("モード", list(mode_settings.keys()), label_visibility="collapsed")
with col_sample:
    if st.button("⚡ お手本で即質問", use_container_width=True):
        ask_ai(selected_mode, mode_settings[selected_mode]["sample"])

st.text_area(
    "質問・英文を入力",
    key="question_input",
    placeholder=mode_settings[selected_mode]["placeholder"],
    height=85,
    label_visibility="collapsed",
)

b1, b2 = st.columns([2, 1])
with b1:
    send_clicked = st.button("🚀 送信", type="primary", use_container_width=True)
with b2:
    clear_clicked = st.button("🧹 クリア", use_container_width=True)

if clear_clicked:
    st.session_state.history = []
    st.session_state.clear_question_next_run = True
    st.rerun()

if send_clicked:
    current_q = st.session_state.question_input.strip()
    if not current_q:
        st.warning("入力してください。")
    else:
        ask_ai(selected_mode, current_q)

if st.session_state.history:
    st.markdown("### 🌷 学習履歴")
    total = len(st.session_state.history)
    for rev_idx, item in enumerate(reversed(st.session_state.history)):
        orig_idx = total - 1 - rev_idx
        with st.expander(f"#{orig_idx + 1}｜{item['mode']}：{item['question'][:24]}...", expanded=(rev_idx == 0)):
            st.markdown(f"**入力：** {item['question']}")
            st.write(item["answer"])