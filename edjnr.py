import streamlit as st
import json
import os

# データを保存するファイル
DATA_FILE = "woop_data.json"

def load_data():
    """JSONファイルからデータを読み込む"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_data(data):
    """JSONファイルにデータを保存する"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# --- コールバック関数（ボタンが押されたときの処理） ---

def increment_count(task_title):
    """カウントを1増やす"""
    current_data = load_data()
    if task_title in current_data:
        current_data[task_title]["count"] += 1
        save_data(current_data)

def decrement_count(task_title):
    """カウントを1減らす（0未満にはならないようにする）"""
    current_data = load_data()
    if task_title in current_data:
        if current_data[task_title]["count"] > 0:
            current_data[task_title]["count"] -= 1
            save_data(current_data)

def delete_task(task_title):
    """目標自体を削除する"""
    current_data = load_data()
    if task_title in current_data:
        del current_data[task_title]
        save_data(current_data)

# --- UIの設定 ---
st.set_page_config(page_title="先延ばし撃退アプリ", page_icon="🚀", layout="centered")
st.title("🚀 先延ばし撃退アプリ (WOOP)")
st.write("目標・効果・障害・行動を設定して、実行できたらカウントしよう！")

# データの読み込み
data = load_data()

# --- 1. 目標設定セクション ---
with st.expander("🎯 新しい目標を設定する", expanded=False):
    with st.form("new_task_form", clear_on_submit=True):
        st.write("WOOPの法則に従って設定してみましょう。")
        wish = st.text_input("【目標 (Wish)】達成したいことは？", placeholder="例：毎日30分読書する")
        outcome = st.text_input("【効果 (Outcome)】達成した時の最高の感情・メリットは？", placeholder="例：知識が増えて仕事のアイデアが湧く")
        obstacle = st.text_input("【障害 (Obstacle)】行動を邪魔するものは何？", placeholder="例：疲れてついスマホでSNSを見てしまう")
        plan = st.text_input("【行動 (Plan)】障害が起きた時、どう行動する？ (If-Then)", placeholder="例：スマホを触りそうになったら、とりあえず本を1ページだけ開く")
        
        submitted = st.form_submit_button("目標を追加")
        
        if submitted:
            if wish: 
                data[wish] = {
                    "outcome": outcome,
                    "obstacle": obstacle,
                    "plan": plan,
                    "count": 0
                }
                save_data(data)
                st.success(f"「{wish}」を追加しました！")
            else:
                st.error("【目標 (Wish)】は入力必須です。")

st.divider()

# --- 2. 行動の記録（カウント）セクション ---
st.header("✅ 設定中の目標と行動記録")

# 追加・削除などの最新のデータを反映させるため、再度読み込む
data = load_data()

if not data:
    st.info("まだ目標が設定されていません。上のメニューから追加してください。")
else:
    # 登録されたタスクをカード風に表示
    for title, info in data.items():
        with st.container():
            st.subheader(f"📌 {title}")
            
            # 詳細を2カラムで表示（左側：WOOPの内容、右側：操作ボタン）
            col1, col2 = st.columns([2, 1.2])
            
            with col1:
                st.markdown(f"- **効果**: {info['outcome']}")
                st.markdown(f"- **障害**: {info['obstacle']}")
                st.markdown(f"- **行動**: {info['plan']}")
            
            with col2:
                # 実行回数の表示
                st.metric(label="実行回数", value=f"{info['count']} 回")
                
                # 行動できた！ボタン
                if st.button("🔥 行動できた！ (+1)", key=f"up_{title}", on_click=increment_count, args=(title,), use_container_width=True):
                    st.balloons() # カウントアップ後に風船を飛ばす
                
                # マイナスボタンと削除ボタンを横に並べる
                sub_col1, sub_col2 = st.columns(2)
                with sub_col1:
                    st.button("➖ 減らす", key=f"down_{title}", on_click=decrement_count, args=(title,), use_container_width=True)
                with sub_col2:
                    st.button("🗑️ 削除", key=f"del_{title}", on_click=delete_task, args=(title,), use_container_width=True)
            
        st.divider() # 区切り線