import streamlit as st
import base64

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

# CSSを生成する関数
def set_background(image_file):
    bin_str = get_base64_of_bin_file(image_file)
    page_bg_img = f'''
    <style>
    .stApp {{
        background-image: url("data:image/jpeg;base64,{bin_str}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    /* もしどこかに background-color: white; があれば消してください */
    </style>
    '''
    st.markdown(page_bg_img, unsafe_allow_html=True)
# 1. ページ設定（タイトルやレイアウト）
st.set_page_config(page_title="物理的性格診断", layout="wide")

# 2. セッション状態の初期化（重要）
# ユーザーが初めてアクセスした際、状態をリセットします。
if 'stage' not in st.session_state:
    st.session_state.stage = 0  # 現在の質問階層 (0〜4)
    st.session_state.path = []   # 回答の軌跡（例: ['A', 'B', 'A']）

# 3. 診断データ（樹形図のロジック）
# 実際には、ユーザーさんが作成した樹形図に書き換えてください。
QUESTIONS = {
   "home": {"q": "物理的性格診断へようこそ", "a": "診断を始める", "b": "なし", "img_url": "seikaku_images/buturi.png"},
   "start":{"q":"物理が好きだ", "a": "はい", "b": "いいえ", "next_a": "Q2", "next_b": "Q3", "img_url": "seikaku_images/tunnnel.png"},
    
    "Q2":{"q": "ポテンシャルエネルギーは高いほうだと思う", "a": "思う", "b": "思わない", "next_a": "Q4", "next_b": "Q5", "img_url": "seikaku_images/entropy.png"},
    "Q3":{"q": "エントロピーが増大傾向だ", "a": "増大している", "b": "していない", "next_a": "Q5", "next_b": "Q6", "img_url": "seikaku_images/entropy.png"},
    
    "Q4":{"q": "あなたは、量子的な存在ですか？", "a": "はい（もつれる）", "b": "いいえ（確定）", "next_a": "Q8", "next_b": "Q7", "img_url": "seikaku_images/neko.png"}, 
    "Q5":{"q": "どんな環境でも熱平衡できる", "a": "常に平衡", "b": "あまり平衡していない", "next_a": "Q8", "next_b": "Q9", "img_url": "seikaku_images/neko.png"},
    "Q6":{"q": "吾輩はシュレーディンガーの猫である", "a": "猫である", "b": "猫ではない", "next_a": "Q10", "next_b": "Q9", "img_url": "seikaku_images/neko.png"},
 
    "Q7":{"q": "よく臨界点を超えてしまう", "a": "超える", "b": "超えない", "next_a": "Q11", "next_b": "Q12", "img_url": "seikaku_images/kyoumei.png"},
    "Q8":{"q": "電磁誘導を受けることが多い", "a": "常に電磁誘導を受ける", "b": "遮断できる", "next_a": "Q12", "next_b": "Q13", "img_url": "seikaku_images/kyoumei.png"},
    "Q9":{"q": "ブラウン運動をすることが多い", "a": "多い", "b": "ブラウン運動しない", "next_a": "Q14", "next_b": "Q13", "img_url": "seikaku_images/kyoumei.png"},     
    "Q10":{"q": "人とドップラー効果を感じることがある", "a": "よく感じる", "b": "感じない", "next_a": "Q15", "next_b": "Q14", "img_url": "seikaku_images/kyoumei.png"},

    "Q11":{"q": "楽しいことやつまらないことをしてると相対性理論を実感する", "a": "実感する", "b": "実感しない", "next_a": "result_1", "next_b": "result_2", "img_url": "seikaku_images/soutaisei.png"},
    "Q12":{"q": "ブラックホール密度が高い", "a": "高い", "b": "高くない", "next_a": "result_2", "next_b": "result_3", "img_url": "seikaku_images/soutaisei.png"},
    "Q13":{"q": "量子トンネルしたことがある", "a": "よくする", "b": "したことない", "next_a": "result_3", "next_b": "result_4", "img_url": "seikaku_images/soutaisei.png"},
    "Q14":{"q": "真空エネルギーが高いと人に言われる", "a": "よく言われる", "b": "言われたことない", "next_a": "result_4", "next_b": "result_5", "img_url": "seikaku_images/soutaisei.png"}, 
    "Q15":{"q": "よく相転移する", "a": "転移する", "b": "転移しない", "next_a": "result_6", "next_b": "result_5", "img_url": "seikaku_images/soutaisei.png"}
}

RESULTS = {
    "result_1": {
        "name": "臨界質量型", 
        "img_url": "seikaku_images/rinkai.png", 
        "desc": "あなたは普段、静かにエネルギーを溜め込むポテンシャルを秘めた存在です。内面では絶えず思索と情熱が渦巻いていますが、ある一点を超えた瞬間、周囲を圧倒するような爆発的な創造力を解き放ちます。そのエネルギーは連鎖反応のように波及し、新しい価値や変革を生み出す起爆剤となります。あなたが本気を出すと、関わる環境は一変し、停滞を打破する力を持っています。自信を持って、その臨界点を超えて進んでいきましょう。",
        "compatibility": "高エントロピー型"
    },
    "result_2": {
        "name": "量子もつれ型", 
        "img_url": "seikaku_images/moture.png", 
        "desc": "あなたは、周囲の人と深い共感で繋がる「量子もつれ」のような感性を持っています。物理的な距離や時間は関係なく、大切な人の感情を瞬時に察知し、自分ごとのように受け取ることができる共感の天才です。あなたの存在は、関わる人々の心に影響を与え、独特の調和と安定感をもたらします。言葉にしなくても意思が通じ合う不思議な絆を育む力があり、あなたの周囲には穏やかで温かい磁場が生まれるでしょう。その繊細な直感力は、かけがえのない才能です。",
        "compatibility": "真空エネルギー型"
    },
    "result_3": {
        "name": "トンネル効果型", 
        "img_url": "seikaku_images/tonnelman.png", 
        "desc": "あなたは、不可能に見える壁も軽やかに突き抜けてしまう「トンネル効果」のような突破力を持っています。周囲が立ち止まるような困難や高すぎるハードルに直面しても、あなたは独自の視点や柔軟な発想で、いつの間にか反対側に到達していることが多いはずです。常識の枠に囚われず、最短距離で目的を達成するその姿は、周囲に驚きと希望を与えます。前例のない道であっても、あなたの前には壁ではなく「通り道」が開けていくことでしょう。",
        "compatibility": "固有振動型"
    },
    "result_4": {
        "name": "真空エネルギー型", 
        "img_url": "seikaku_images/sinkuu.png", 
        "desc": "あなたは、一見すると何もない静かな状態からでも、無限の可能性と創造性を生み出す「真空エネルギー」のような方です。派手に着飾ったり声を荒らげたりせずとも、あなたの存在自体が周囲に安定感と底知れぬ活力を与えています。ピンチの時や行き詰まった局面でこそ、あなたの深い内面から湧き出る独自のアイデアが状況を一変させるでしょう。宇宙の根源的な力を秘めたあなたには、どんなに空虚に見える場所からも価値を見出す素晴らしい資質があります。",
        "compatibility": "量子もつれ型"
    },
    "result_5": {
        "name": "固有振動型", 
        "img_url": "seikaku_images/koyuusindou.png", 
        "desc": "あなたは、自分だけの特別なリズムと波長を大切にする「固有振動」のような方です。周囲のノイズに惑わされることなく、自身の心地よいテンポを貫くことで、あなたにしか奏でられない独自の調和を生み出しています。その姿勢は、似た感性を持つ人や物事を強く引き寄せる共鳴作用となって現れます。時に一見マイペースに見えるかもしれませんが、あなたの持つその純粋な周波数は、世界を揺り動かすほどの確かな影響力と、人を惹きつける心地よい響きを秘めています。",
        "compatibility": "トンネル効果型"
    },
    "result_6": {
        "name": "高エントロピー型", 
        "img_url": "seikaku_images/kouentropy.png", 
        "desc": "あなたは、多様な情報や混沌とした状況をエネルギーに変える「高エントロピー型」の持ち主です。一見すると複雑で無秩序に見える物事も、あなたにとっては創造の源。あらゆる可能性が混ざり合う状況を楽しみ、そこから全く新しい秩序や価値を組み上げる稀有な才能があります。周囲からは自由奔放に見えるかもしれませんが、それは膨大な選択肢を網羅し、最適解を探り当てるための高度な直感です。カオスこそがあなたの情熱の燃料であり、次世代の開拓者といえます。",
        "compatibility": "真空エネルギー型"
    }
    
}

if 'current_id' not in st.session_state:
    st.session_state.current_id = "home"

# 質問・結果・ホーム画面の表示ロジック
if st.session_state.current_id == "home":
    # --- ホーム画面 ---
    set_background("seikaku_images/buturi.png")
    
    st.markdown("""
        <style>
        /* ページ全体の色を白に強制し、影をつける */
        div, p, h1, h2, h3, label {
            color: white !important;
            text-shadow: 2px 2px 5px black !important;
            font-weight: bold !important;
        }
        /* ボタンの文字色は変えない（押しにくくなるため） */
        button div {
            color: black !important;
            text-shadow: none !important;
        }
        </style>
    """, unsafe_allow_html=True)
    st.markdown('<div class="white-text-shadow">', unsafe_allow_html=True)
    st.title("物理的性格診断へようこそ")
    st.write("あなたの物理的性質を診断します。")
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("診断を始める"):
        st.session_state.current_id = "start"
        st.rerun()

elif st.session_state.current_id.startswith("result"):
    # --- 結果画面 ---
    res_type = RESULTS[st.session_state.current_id]
    # ここでセットした背景が反映されるように関数を使用
    set_background(res_type['img_url']) 
    
    st.markdown("""
        <style>
        /* ページ全体の色を白に強制し、影をつける */
        div, p, h1, h2, h3, label {
            color: white !important;
            text-shadow: 2px 2px 5px black !important;
            font-weight: bold !important;
        }
        /* ボタンの文字色は変えない（押しにくくなるため） */
        button div {
            color: black !important;
            text-shadow: none !important;
        }
        </style>
    """, unsafe_allow_html=True)
        
    st.markdown('<div class="white-text-shadow">', unsafe_allow_html=True)
    
    st.title(f"診断結果：{res_type['name']}")
    st.markdown("---")
    st.write(f"### {res_type['desc']}")
    st.markdown("---")
    st.write(f"💞相性の良いタイプ：{res_type['compatibility']}")
    st.markdown("---")
    st.write("物理的相性診断トークトンネル現在無料開放中！")
    st.link_button("トークトンネル", "https://note.com/humble_cougar463/n/nb0e0df4c1698")
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("もう一度診断する"):
        st.session_state.current_id = "home" # homeに戻るように変更
        st.rerun()

else:
    # --- 質問画面 ---
    node = QUESTIONS[st.session_state.current_id]
    # 【重要】辞書のキーは "img_url" なので、ここを修正
    img_path = node.get("img_url", "seikaku_images/tunnnel.png") 
    
    set_background(img_path)
    
    #st.subheader(node["q"])
    st.markdown(
        f'''
        <style>
        .highlight-text {{
            color: white; /* 文字色は白が見やすい */
            font-size: 32px;
            font-weight: bold;
            text-shadow: 2px 2px 8px rgba(0, 0, 0, 0.7); /* ここで影をつける */
        }}
        </style>
        <div class="highlight-text">Q: {node["q"]}</div>
        ''', 
        unsafe_allow_html=True
    )
    col1, col2 = st.columns(2)
    with col1:
        if st.button(node["a"], key=f"{st.session_state.current_id}_a"):
            st.session_state.current_id = node["next_a"]
            st.rerun()
    with col2:
        if st.button(node["b"], key=f"{st.session_state.current_id}_b"):
            st.session_state.current_id = node["next_b"]
            st.rerun()