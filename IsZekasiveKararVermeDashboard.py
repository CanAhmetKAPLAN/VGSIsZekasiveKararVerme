#!/usr/bin/env python
# coding: utf-8

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Video Oyunu Satışları - Karar Destek Dashboard", layout="wide")


def normalize_series(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
    min_val = series.min()
    max_val = series.max()

    if max_val == min_val:
        # tüm değerler eşitse hesap hatası olmasın diye herkese tam puan
        norm = pd.Series([1.0] * len(series), index=series.index)
    else:
        norm = (series - min_val) / (max_val - min_val)

    return norm if higher_is_better else 1 - norm


@st.cache_data
def load_data():
    data = pd.read_csv("vgsales.csv")
    data = data.dropna(subset=["Year"])
    data["Year"] = data["Year"].astype(int)
    data["Publisher"] = data["Publisher"].fillna("Bilinmiyor")
    return data


games_df = load_data()

st.title("Video Oyunu Satışları - İş Zekâsı ve Karar Verme")
st.subheader("Streamlit ile Karar Odaklı Dashboard Örneği (vgsales veri seti)")

with st.container():
    st.info(
        "**Karar problemi:** Kısıtlı yayıncılık/pazarlama bütçesi altında hangi oyun kategorisine "
        "(tür, platform veya yayıncı) yatırım önceliği verilmelidir?  "
        "Bu dashboard, KPI seçimi, ağırlıklandırma, normalizasyon ve toplam skor mantığını birlikte göstermektedir."
    )

st.sidebar.header("Dashboard Ayarları")

st.sidebar.markdown("### Analiz Boyutu")
group_col = st.sidebar.selectbox(
    "Karşılaştırılacak birim türü",
    options=["Genre", "Platform", "Publisher"],
    format_func=lambda x: {"Genre": "Tür (Genre)", "Platform": "Platform", "Publisher": "Yayıncı (Publisher)"}[x],
)

st.sidebar.markdown("### Yıl Aralığı")
year_min, year_max = int(games_df["Year"].min()), int(games_df["Year"].max())
year_range = st.sidebar.slider(
    "İncelenecek yıllar",
    min_value=year_min,
    max_value=year_max,
    value=(year_min, year_max),
)

st.sidebar.markdown("### KPI Ağırlıkları")
w_total = st.sidebar.slider("Toplam Global Satış", 0.0, 1.0, 0.35, 0.05)
w_avg = st.sidebar.slider("Oyun Başına Ortalama Satış", 0.0, 1.0, 0.30, 0.05)
w_count = st.sidebar.slider("Pazar Doygunluğu (Oyun Sayısı)", 0.0, 1.0, 0.20, 0.05)
w_std = st.sidebar.slider("Satış Değişkenliği (Risk)", 0.0, 1.0, 0.15, 0.05)

weight_sum = w_total + w_avg + w_count + w_std
normalize_weights = st.sidebar.checkbox("Ağırlıkları otomatik normalize et", value=True)

weights = {
    "Toplam Global Satış (M$)": w_total,
    "Ortalama Satış (M$)": w_avg,
    "Oyun Sayısı": w_count,
    "Satış Değişkenliği": w_std,
}

if normalize_weights:
    if weight_sum == 0:
        st.sidebar.error("Ağırlık toplamı 0 olamaz.")
        st.stop()

    weights = {k: v / weight_sum for k, v in weights.items()}
    weight_sum = sum(weights.values())

st.sidebar.markdown(f"**Ağırlık Toplamı:** {weight_sum:.2f}")

period_df = games_df[(games_df["Year"] >= year_range[0]) & (games_df["Year"] <= year_range[1])]


def aggregate_by(data: pd.DataFrame, col: str) -> pd.DataFrame:
    grouped = data.groupby(col).agg(
        **{
            "Toplam Global Satış (M$)": ("Global_Sales", "sum"),
            "Ortalama Satış (M$)": ("Global_Sales", "mean"),
            "Oyun Sayısı": ("Global_Sales", "count"),
            "Satış Değişkenliği": ("Global_Sales", "std"),
        }
    ).reset_index()
    grouped = grouped.rename(columns={col: "Birim"})
    # tek oyunlu birimlerde std NaN döner, riski 0 kabul ediyoruz
    grouped["Satış Değişkenliği"] = grouped["Satış Değişkenliği"].fillna(0.0)
    return grouped


raw_df = aggregate_by(period_df, group_col)

# Publisher'da 500+ kategori olduğundan varsayılan seçim ilk 15 ile sınırlanıyor
default_units = (
    raw_df.sort_values("Toplam Global Satış (M$)", ascending=False)["Birim"].head(15).tolist()
)

selected_units = st.sidebar.multiselect(
    f"Gösterilecek {('tür' if group_col == 'Genre' else 'platform' if group_col == 'Platform' else 'yayıncı')}ler",
    options=raw_df["Birim"].tolist(),
    default=default_units,
)

if not selected_units:
    st.warning("Lütfen en az bir birim seçiniz.")
    st.stop()

df = raw_df[raw_df["Birim"].isin(selected_units)].copy()

baseline = {
    "Toplam Global Satış (M$)": raw_df["Toplam Global Satış (M$)"].mean(),
    "Ortalama Satış (M$)": raw_df["Ortalama Satış (M$)"].mean(),
    "Oyun Sayısı": raw_df["Oyun Sayısı"].mean(),
    "Satış Değişkenliği": raw_df["Satış Değişkenliği"].mean(),
}

df["N_Toplam"] = normalize_series(df["Toplam Global Satış (M$)"], higher_is_better=True)
df["N_Ortalama"] = normalize_series(df["Ortalama Satış (M$)"], higher_is_better=True)
df["N_Sayi"] = normalize_series(df["Oyun Sayısı"], higher_is_better=False)
df["N_Std"] = normalize_series(df["Satış Değişkenliği"], higher_is_better=False)

df["Skor_Toplam"] = df["N_Toplam"] * weights["Toplam Global Satış (M$)"]
df["Skor_Ortalama"] = df["N_Ortalama"] * weights["Ortalama Satış (M$)"]
df["Skor_Sayi"] = df["N_Sayi"] * weights["Oyun Sayısı"]
df["Skor_Std"] = df["N_Std"] * weights["Satış Değişkenliği"]

df["Toplam Skor"] = (
    df["Skor_Toplam"]
    + df["Skor_Ortalama"]
    + df["Skor_Sayi"]
    + df["Skor_Std"]
)

df = df.sort_values("Toplam Skor", ascending=False).reset_index(drop=True)
df["Sıralama"] = np.arange(1, len(df) + 1)

best_unit = df.iloc[0]
worst_unit = df.iloc[-1]

avg_total = df["Toplam Global Satış (M$)"].mean()
avg_avg = df["Ortalama Satış (M$)"].mean()
avg_count = df["Oyun Sayısı"].mean()
avg_std = df["Satış Değişkenliği"].mean()

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.metric(
        "Ort. Toplam Global Satış",
        f"{avg_total:.1f} M$",
        delta=f"{((avg_total - baseline['Toplam Global Satış (M$)']) / baseline['Toplam Global Satış (M$)']) * 100:+.1f}%",
    )
with c2:
    st.metric(
        "Ort. Oyun Başına Satış",
        f"{avg_avg:.2f} M$",
        delta=f"{((avg_avg - baseline['Ortalama Satış (M$)']) / baseline['Ortalama Satış (M$)']) * 100:+.1f}%",
    )
with c3:
    st.metric(
        "Ort. Oyun Sayısı",
        f"{avg_count:.0f}",
        delta=f"{((avg_count - baseline['Oyun Sayısı']) / baseline['Oyun Sayısı']) * 100:+.1f}%",
        delta_color="inverse",
    )
with c4:
    st.metric(
        "Ort. Satış Değişkenliği",
        f"{avg_std:.2f}",
        delta=f"{((avg_std - baseline['Satış Değişkenliği']) / baseline['Satış Değişkenliği']) * 100:+.1f}%",
        delta_color="inverse",
    )
with c5:
    st.metric("En Yüksek Toplam Skor", f"{best_unit['Toplam Skor']:.3f}", f"{best_unit['Birim']}")

left, mid, right = st.columns((1.15, 1.15, 1))

with left:
    fig_total = px.bar(
        df,
        x="Birim",
        y="Toplam Global Satış (M$)",
        title="Toplam Global Satış Karşılaştırması",
        text_auto=".1f",
    )
    fig_total.update_layout(height=350, xaxis_tickangle=-35)
    st.plotly_chart(fig_total, use_container_width=True)

with mid:
    fig_avg = px.line(
        df,
        x="Birim",
        y="Ortalama Satış (M$)",
        markers=True,
        title="Oyun Başına Ortalama Satış",
    )
    fig_avg.update_layout(height=350, xaxis_tickangle=-35)
    st.plotly_chart(fig_avg, use_container_width=True)

with right:
    weight_df = pd.DataFrame(
        {
            "Kriter": ["Toplam Satış", "Ortalama Satış", "Oyun Sayısı", "Satış Değişkenliği"],
            "Ağırlık": list(weights.values()),
        }
    )
    fig_pie = px.pie(
        weight_df,
        values="Ağırlık",
        names="Kriter",
        hole=0.55,
        title="Kriter Ağırlıkları",
    )
    fig_pie.update_layout(height=350)
    st.plotly_chart(fig_pie, use_container_width=True)

st.markdown("### Bölgesel Satış Dağılımı")
region_df = period_df[period_df[group_col].isin(selected_units)].groupby(group_col).agg(
    NA_Sales=("NA_Sales", "sum"),
    EU_Sales=("EU_Sales", "sum"),
    JP_Sales=("JP_Sales", "sum"),
    Other_Sales=("Other_Sales", "sum"),
).reset_index().rename(columns={group_col: "Birim"})
region_long = region_df.melt(id_vars="Birim", var_name="Bölge", value_name="Satış (M$)")
region_label_map = {"NA_Sales": "Kuzey Amerika", "EU_Sales": "Avrupa", "JP_Sales": "Japonya", "Other_Sales": "Diğer"}
region_long["Bölge"] = region_long["Bölge"].map(region_label_map)
fig_region = px.bar(
    region_long,
    x="Birim",
    y="Satış (M$)",
    color="Bölge",
    barmode="stack",
    title="Birimlerin Bölgesel Satış Kırılımı",
)
fig_region.update_layout(height=400, xaxis_tickangle=-35)
st.plotly_chart(fig_region, use_container_width=True)

st.markdown("### Normalizasyon ve Ağırlıklı Skor Tablosu")
show_math = st.expander("Formül ve açıklamayı göster")
with show_math:
    st.markdown(
        """
**Min-Max normalizasyonu:**

- Büyük değer iyiyse:
  `normalize = (x - min) / (max - min)`
- Küçük değer iyiyse:
  `normalize = 1 - ((x - min) / (max - min))`

**Toplam skor:**

`Toplam Skor = (N_Toplam × w1) + (N_Ortalama × w2) + (N_Sayı × w3) + (N_Std × w4)`

Oyun sayısı ve satış değişkenliği "küçük iyi" kabul edilir: az sayıda oyunla yüksek satış elde eden
bir birim (tür/platform/yayıncı), pazarda daha az doymuş ve daha öngörülebilir kabul edilir.
        """
    )

score_view = df[
    [
        "Birim",
        "Toplam Global Satış (M$)",
        "Ortalama Satış (M$)",
        "Oyun Sayısı",
        "Satış Değişkenliği",
        "N_Toplam",
        "N_Ortalama",
        "N_Sayi",
        "N_Std",
        "Skor_Toplam",
        "Skor_Ortalama",
        "Skor_Sayi",
        "Skor_Std",
        "Toplam Skor",
        "Sıralama",
    ]
].copy()

for col in [
    "N_Toplam",
    "N_Ortalama",
    "N_Sayi",
    "N_Std",
    "Skor_Toplam",
    "Skor_Ortalama",
    "Skor_Sayi",
    "Skor_Std",
    "Toplam Skor",
]:
    score_view[col] = score_view[col].round(3)

st.dataframe(score_view, use_container_width=True)

st.markdown("### Alternatiflerin Ağırlıklı Skor Kırılımı")
stack_df = df[["Birim", "Skor_Toplam", "Skor_Ortalama", "Skor_Sayi", "Skor_Std"]].copy()
stack_df = stack_df.melt(id_vars="Birim", var_name="Skor Türü", value_name="Değer")
label_map = {
    "Skor_Toplam": "Toplam Satış",
    "Skor_Ortalama": "Ortalama Satış",
    "Skor_Sayi": "Oyun Sayısı",
    "Skor_Std": "Satış Değişkenliği",
}
stack_df["Skor Türü"] = stack_df["Skor Türü"].map(label_map)
fig_stack = px.bar(
    stack_df,
    x="Birim",
    y="Değer",
    color="Skor Türü",
    title="Toplam Skoru Oluşturan Bileşenler",
)
fig_stack.update_layout(height=420, xaxis_tickangle=-35)
st.plotly_chart(fig_stack, use_container_width=True)

col_a, col_b = st.columns((1.3, 1))
with col_a:
    st.success(
        f"**Karar önerisi:** Mevcut ağırlıklandırmaya göre en yüksek toplam skora sahip birim **{best_unit['Birim']}** görünmektedir. "
        f"Bu birim {best_unit['Toplam Skor']:.3f} puan ile ilk sıradadır."
    )
    st.markdown(
        f"""
**Yönetici yorumu:**
- En güçlü alternatif: **{best_unit['Birim']}**
- En düşük performanslı alternatif: **{worst_unit['Birim']}**
- Bu sonuç, seçilen ağırlıkların ve yıl aralığının mevcut önceliği nasıl yansıttığını göstermektedir.
- Toplam/ortalama satış ağırlığı artırılırsa büyük ve istikrarlı pazarlar öne çıkar; oyun sayısı ve
  değişkenlik ağırlığı artırılırsa henüz doymamış, potansiyel içeren birimler öne çıkar.
        """
    )

with col_b:
    st.warning(
        "**Tartışma sorusu:**  \n"
        "Ağırlıklar değişse karar değişir mi?  \n"
        "Özellikle oyun sayısı ağırlığını artırıp toplam satış ağırlığını düşürdüğünüzde tabloyu yeniden inceleyiniz. "
        "Analiz boyutunu (Tür/Platform/Yayıncı) değiştirerek de sonucun nasıl değiştiğini gözlemleyiniz."
    )

st.markdown("---")
st.caption(
    "Bu dashboard örneği ders kapsamında KPI seçimi, eleme, ağırlıklandırma, normalizasyon ve skor hesaplama mantığını "
    "vgsales video oyunu satış veri seti üzerinde uygulamalı olarak göstermek amacıyla hazırlanmıştır."
)
