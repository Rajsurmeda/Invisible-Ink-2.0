"""Payload Experiments page."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import config
from ai import experiments as ex
from ai import prediction
from ai.evaluation import line_figure
from interface import theme
from interface.common import friendly_errors


def render() -> None:
    theme.page_header("Payload experiments",
                      "How does the amount of hidden data change detection? Stego versions of the test pictures are made at each payload size.",
                      [("Test split only", "mint")])
    trained = [m for m in (prediction.RF_NAME, prediction.CNN_NAME) if prediction.is_trained(m)]
    with st.container(border=True):
        theme.step_head(1, "Set up the experiment", "Payload ratio is the share of the image's LSB capacity that is filled.")
        if not trained:
            theme.note("Train at least one model first (see Model Training).")
        a, b = st.columns([1.4, 1], gap="large")
        ratios = a.multiselect("Payload ratios", [0.05, 0.10, 0.25, 0.50, 0.75, 1.00], default=list(config.PAYLOAD_RATIOS),
                               format_func=lambda r: f"{r:.0%}")
        max_images = b.slider("Maximum test cover images", 10, 500, 150)
        if st.button("Run experiments", type="primary", disabled=not trained or not ratios, key="run_exp", icon=":material/science:"):
            with friendly_errors():
                bar = st.progress(0.0, text="Starting...")
                ex.run_payload_experiments(ratios=tuple(sorted(ratios)), max_images=int(max_images),
                                           progress=lambda f, m: bar.progress(min(f, 1.0), text=m))
                st.success("Experiments finished.")

    data = ex.load_experiment_results()
    if not data:
        st.write("")
        theme.empty_state("No experiment results yet", "Run the experiment above. Only real measured results are ever shown here.")
        return
    st.write("")
    t1, t2, t3 = st.columns(3, gap="medium")
    t1.markdown(theme.tile("Test cover images", f"{data['test_cover_images']}", "each scored at every ratio", "ember"), unsafe_allow_html=True)
    t2.markdown(theme.tile("Payload ratios", f"{len(data['ratios'])}", ", ".join(f"{r:.0%}" for r in data["ratios"])), unsafe_allow_html=True)
    t3.markdown(theme.tile("Last run", data["created_at"][:10], f"{data['seconds']} s, seed {data['seed']}"), unsafe_allow_html=True)
    if data["test_cover_images"] < 30:
        st.warning("Very few test images were used. These numbers are not statistically reliable.")
    ratios_run = [f"{r:.2f}" for r in data["ratios"]]
    table, f1_series, recall_series = [], {}, {}
    for model, per_ratio in data["results"].items():
        f1_series[model] = [per_ratio[r]["f1"] for r in ratios_run]
        recall_series[model] = [per_ratio[r]["recall"] for r in ratios_run]
        for r in ratios_run:
            m = per_ratio[r]
            table.append({"Model": model, "Payload": f"{float(r):.0%}", "Accuracy": round(m["accuracy"], 3), "Precision": round(m["precision"], 3),
                          "Recall": round(m["recall"], 3), "F1-score": round(m["f1"], 3)})
    xs = [float(r) * 100 for r in ratios_run]
    st.write("")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        with st.container(border=True):
            st.pyplot(line_figure(xs, f1_series, "F1-score vs payload size", "Payload (% of LSB capacity)", "F1-score"))
    with c2:
        with st.container(border=True):
            st.pyplot(line_figure(xs, recall_series, "Recall vs payload size", "Payload (% of LSB capacity)", "Recall"))
    with st.container(border=True):
        theme.card_title("All results")
        st.dataframe(pd.DataFrame(table), hide_index=True)
