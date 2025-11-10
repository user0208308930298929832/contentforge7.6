
import streamlit as st
import pandas as pd
import random
from datetime import date, time

st.set_page_config(page_title="ContentForge 7.6 • Smart Cards Deluxe", layout="wide")

# ---------------- Session ----------------
if "posts" not in st.session_state: st.session_state.posts = []
if "schedule" not in st.session_state: st.session_state.schedule = []
if "seed" not in st.session_state: st.session_state.seed = 1234
random.seed(st.session_state.seed)

# ---------------- Sidebar ----------------
st.sidebar.header("Perfil de marca")
brand = st.sidebar.text_input("Nome", value=st.session_state.get("brand","Minha Marca"))
niche = st.sidebar.text_input("Nicho/tema", value=st.session_state.get("niche","moda sustentável"))
tone  = st.sidebar.selectbox("Tom", ["profissional","casual","premium","divertido"], index=0)
plan  = st.sidebar.selectbox("Plano", ["Starter","Pro","Prime"], index=0)

with st.sidebar.expander("Métricas automáticas (link público)"):
    prof_url = st.text_input("URL Instagram/TikTok", placeholder="https://instagram.com/teuperfil")
    if st.button("Atualizar métricas"):
        st.session_state.followers = st.session_state.get("followers", 1200)
        st.session_state.eng_rate = st.session_state.get("eng_rate", 3.4)
        st.session_state.reach_avg = st.session_state.get("reach_avg", 1400)
        st.success("Métricas simuladas atualizadas.")

st.sidebar.markdown("---")
c1,c2,c3 = st.sidebar.columns(3)
c1.metric("Seguidores", value=st.session_state.get("followers",1200))
c2.metric("Engaj. %", value=st.session_state.get("eng_rate",3.4))
c3.metric("Alcance", value=st.session_state.get("reach_avg",1400))

st.title("ContentForge 7.6 🍏")
st.caption("Smart Cards • Grid 2 colunas • Tema base • Sem erros")

tabs = st.tabs(["✨ Gerar", "📅 Planner", "📈 Performance", "📤 Export"])

# ---------------- Helpers ----------------
PREPS = {"de","da","do","d","a","e","em","para","por"}

def clean_snippet(s: str, max_words: int = 12) -> str:
    w = s.strip().split()
    w = w[:max_words]
    if w and w[-1].lower() in PREPS:
        w = w[:-1]
    return " ".join(w)

def make_title(platform, brief, niche):
    base = clean_snippet(brief or f"Ideias para {niche}", 12)
    verb = random.choice({"instagram":["Mostra","Apresenta","Revela","Partilha"],
                          "tiktok":["Grava","Mostra","Explica","Desafia"]}.get(platform,["Mostra"]))
    return f"{verb} {base}".capitalize()

def gen_caption(brand, niche, tone, brief):
    tone_map = {
        "profissional": "tom claro e objetivo",
        "casual": "tom próximo e descontraído",
        "premium": "tom elegante e aspiracional",
        "divertido": "tom animado e com humor"
    }
    hook = random.choice([
        "O segredo não é motivação — é consistência.",
        "Bastidores que provam o teu diferencial.",
        "3 passos simples para começares hoje.",
        "Resultado real em menos de 30 dias."
    ])
    cta = random.choice([
        "Comenta 🔥 se queres a parte 2!",
        "Marca alguém que precisa disto.",
        "Segue para mais dicas práticas.",
        "Envia mensagem para começarmos hoje."
    ])
    core = brief if brief else f"Mostra o lado real de {brand} no nicho de {niche}"
    return f"{hook} {core}. ({tone_map.get(tone,'tom claro')}) {cta}"

def hashtag_miner(niche, brief):
    base = list({*(niche.lower().split()[:3]), *(brief.lower().split()[:4] if brief else [])})
    pool = base + ["tendencias","dicas","howto","looks","rotina","novidades","eco","lifestyle","negocios","pt"]
    random.shuffle(pool)
    tags = [f"#{t}" for t in pool[:12]]
    top3 = tags[:3]
    rest = tags[3:]
    return top3, rest

def score_engine(brief, niche, tone, platform, plan):
    base = 6.0
    if tone=="premium": base += 0.5
    if tone=="divertido": base += random.uniform(0.3,0.6)
    if plan=="Prime": base += 0.6
    elif plan=="Pro": base += 0.3
    if platform=="tiktok":
        vir = base + random.uniform(0.6,1.2)
        fit = base + random.uniform(-0.2,0.4)
    else:
        vir = base + random.uniform(-0.2,0.6)
        fit = base + random.uniform(0.2,0.8)
    diversity = len(set((brief or niche).split())) / (len((brief or niche).split())+1)
    vir += diversity * 1.2
    fit += len(niche.split()) * 0.05
    vir = round(min(10, max(5, vir)),2)
    fit = round(min(10, max(5, fit)),2)
    score = round(vir*0.6 + fit*0.4, 2)
    reach_avg = st.session_state.get("reach_avg",1400)
    eng_rate = st.session_state.get("eng_rate",3.4)
    reach = int(reach_avg * (score/8.0))
    eng = round(max(0.0, eng_rate + (score-7.5)*3.5),1)
    return vir, fit, score, reach, eng

def uniq(prefix, i):
    return f"{prefix}_{i}_{random.randint(1000,9999)}"

# ---------------- Tab: Generate ----------------
with tabs[0]:
    st.subheader("Geração inteligente")
    colA,colB = st.columns([3,2])
    with colA:
        platforms = st.multiselect("Plataformas", ["instagram","tiktok"], default=["instagram","tiktok"])
        brief = st.text_input("O que queres comunicar hoje?", placeholder="Ex.: Lançamento de coleção cápsula…")
        extra  = st.text_area("Informação extra (opcional)", placeholder="Público, oferta, objecção...")
    with colB:
        qty = st.slider("Ideias por plataforma", 1, 8, 4)
        st.info("Dica: escreve um brief claro para variação máxima.")
    if st.button("⚡ Gerar agora", type="primary"):
        st.session_state.posts = []
        for p in platforms:
            for _ in range(qty):
                title = make_title(p, brief or extra or niche, niche)
                caption = gen_caption(brand, niche, tone, brief or extra)
                top3, rest = hashtag_miner(niche, brief or extra or "")
                vir, fit, score, reach, eng = score_engine(brief or "", niche, tone, p, plan)
                st.session_state.posts.append({
                    "platform": p,
                    "title": title,
                    "caption": caption,
                    "top3": top3,
                    "tags_rest": rest,
                    "virality": vir,
                    "brand_fit": fit,
                    "score": score,
                    "reach": reach,
                    "eng": eng
                })
        for p in platforms:
            subset = [x for x in st.session_state.posts if x["platform"]==p]
            if subset:
                best = max(subset, key=lambda x: x["score"])
                best["recommended"] = True
        st.success("Conteúdo gerado ✅")

    cols = st.columns(2)
    for i,post in enumerate(st.session_state.posts):
        col = cols[i % 2]
        with col:
            with st.container(border=True):
                header = f"📱 {post['platform'].capitalize()} — {post['title']}"
                if post.get("recommended"): header += "  🌟 Nossa recomendação"
                st.markdown(f"**{header}**")
                st.write(post["caption"])
                st.caption("Hashtags recomendadas:  " + " ".join([f"`{t}`" for t in post["top3"]]) +
                           ("  ·  +" + str(len(post["tags_rest"])) + " mais" if post["tags_rest"] else ""))
                k1,k2,k3 = st.columns(3)
                with k1: st.metric("Virality", post["virality"])
                with k2: st.metric("Brand-fit", post["brand_fit"])
                with k3: st.metric("Score", post["score"])
                k4,k5 = st.columns(2)
                with k4: st.caption(f"👀 Alcance: ~{post['reach']:,}".replace(",", "."))
                with k5: st.caption(f"💬 Engaj.: ~{post['eng']}%")
                dkey = uniq("d", i); tkey = uniq("t", i)
                day = st.date_input("Dia", value=date.today(), key=dkey)
                hour = st.time_input("Hora", value=time(18,0), key=tkey)
                if st.button("➕ Adicionar ao Planner", key=uniq("add", i)):
                    st.session_state.schedule.append({
                        "day": day.isoformat(),
                        "time": hour.strftime("%H:%M"),
                        "platform": post["platform"],
                        "title": post["title"],
                        "caption": post["caption"],
                        "hashtags": " ".join(post["top3"] + post["tags_rest"]),
                        "score": post["score"]
                    })
                    st.success("Adicionado ao Planner.")

# ---------------- Tab: Planner ----------------
with tabs[1]:
    st.subheader("Planner (lista por dia/hora)")
    if not st.session_state.schedule:
        st.info("Sem tarefas ainda. Adiciona a partir da aba **Gerar**.")
    else:
        df = pd.DataFrame(st.session_state.schedule).sort_values(["day","time"]).reset_index(drop=True)
        st.dataframe(df[["day","time","platform","title","score"]], use_container_width=True, hide_index=True)
        st.markdown("### Editar/Remover")
        for i,row in df.iterrows():
            cA,cB = st.columns([6,1])
            with cA:
                st.caption(f"{row['day']} {row['time']} • {row['platform']} — {row['title']} (score {row['score']})")
            with cB:
                if st.button("Remover", key=uniq("rm", i)):
                    for j,evt in enumerate(st.session_state.schedule):
                        if evt["day"]==row["day"] and evt["time"]==row["time"] and evt["title"]==row["title"]:
                            st.session_state.schedule.pop(j); st.rerun()

# ---------------- Tab: Performance ----------------
with tabs[2]:
    st.subheader("Performance (estimativas)")
    if not st.session_state.posts:
        st.info("Gera algumas ideias primeiro.")
    else:
        dfp = pd.DataFrame(st.session_state.posts)
        col1,col2,col3 = st.columns(3)
        col1.metric("Score médio", round(dfp["score"].mean(),2))
        col2.metric("Virality média", round(dfp["virality"].mean(),2))
        col3.metric("Brand-fit médio", round(dfp["brand_fit"].mean(),2))
        st.markdown("#### Previsão por post")
        st.dataframe(dfp[["platform","title","score","reach","eng"]], use_container_width=True, hide_index=True)

# ---------------- Tab: Export ----------------
with tabs[3]:
    st.subheader("Exportar CSV")
    posts_df = pd.DataFrame(st.session_state.posts)
    cal_df = pd.DataFrame(st.session_state.schedule)
    cA,cB = st.columns(2)
    with cA:
        if not posts_df.empty:
            st.download_button("⬇️ Posts (CSV)", posts_df.to_csv(index=False).encode("utf-8"),
                               file_name="posts.csv", mime="text/csv")
        else:
            st.info("Sem posts.")
    with cB:
        if not cal_df.empty:
            st.download_button("⬇️ Planner (CSV)", cal_df.to_csv(index=False).encode("utf-8"),
                               file_name="planner.csv", mime="text/csv")
        else:
            st.info("Sem itens no planner.")
