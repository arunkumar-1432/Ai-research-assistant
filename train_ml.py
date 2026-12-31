
import streamlit as st
from src.ml_engine import train_models

st.set_page_config(
    page_title="Research ML Training",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Machine Learning Model Training")
st.write("Train and compare research paper classification models.")

if st.button("Train Research Classification Models"):
    with st.spinner("Training models. Please wait..."):
        try:
            result = train_models("data/arxiv_papers.csv")

            st.success("Model training completed!")

            st.subheader("Dataset Information")
            st.write(f"Total samples: {result['dataset_samples']}")
            st.write(f"Training samples: {result['training_samples']}")
            st.write(f"Testing samples: {result['testing_samples']}")

            st.subheader("Model Performance")
            st.dataframe(result["results"], use_container_width=True)

            st.subheader("Best Model")
            st.success(result["best_model"])

            st.subheader("Classification Report")
            st.code(result["report"])

            st.subheader("Confusion Matrix")
            st.write(result["confusion_matrix"])

        except Exception as e:
            st.error(f"Training error: {e}")
