"""Streamlit form client for the typed estimation API."""

import os

import httpx
import streamlit as st
from dotenv import load_dotenv
from pydantic import ValidationError

from app.schemas.estimation import DetailLevel, EstimationRequest, OutputFormat, ProjectType

load_dotenv()
API_BASE_URL = os.getenv("ESTIMATOR_API_BASE_URL", "http://localhost:8000")
ESTIMATE_ENDPOINT = f"{API_BASE_URL.rstrip('/')}/api/v1/estimate"

PROJECT_LABELS = {
    ProjectType.MOBILE_APP: "Aplicación móvil",
    ProjectType.WEB_SAAS: "SaaS web",
    ProjectType.INTERNAL_TOOL: "Herramienta interna",
    ProjectType.DATA_PIPELINE: "Pipeline de datos",
}
DETAIL_LABELS = {
    DetailLevel.SUMMARY: "Resumen",
    DetailLevel.MEDIUM: "Intermedio",
    DetailLevel.DETAILED: "Detallado",
}
FORMAT_LABELS = {
    OutputFormat.PHASES_TABLE: "Tabla por fases",
    OutputFormat.LINE_ITEMS: "Tareas individuales",
    OutputFormat.NARRATIVE: "Narrativa",
}

st.set_page_config(page_title="Software Estimator", page_icon="📊")
st.title("Software Estimator")
st.caption("Describe el proyecto y elige cómo quieres recibir la estimación.")

with st.form("estimation_form"):
    description = st.text_area(
        "Descripción del proyecto",
        placeholder="Incluye alcance, funcionalidades, integraciones y restricciones conocidas...",
        height=180,
        max_chars=2000,
    )
    project_type = st.selectbox("Tipo de proyecto", list(ProjectType), format_func=PROJECT_LABELS.get)
    detail_level = st.selectbox("Nivel de detalle", list(DetailLevel), format_func=DETAIL_LABELS.get)
    output_format = st.selectbox("Formato de salida", list(OutputFormat), format_func=FORMAT_LABELS.get)
    submitted = st.form_submit_button("Generar estimación")

if submitted:
    try:
        request = EstimationRequest(
            description=description,
            project_type=project_type,
            detail_level=detail_level,
            output_format=output_format,
        )
    except ValidationError:
        st.error("La descripción debe tener entre 20 y 2000 caracteres.")
    else:
        try:
            with st.spinner("Generando estimación..."):
                response = httpx.post(
                    ESTIMATE_ENDPOINT,
                    json=request.model_dump(mode="json"),
                    timeout=httpx.Timeout(120.0, connect=10.0),
                )
                response.raise_for_status()
                result = response.json()
        except httpx.HTTPError as exc:
            st.error(f"No se pudo obtener la estimación: {exc}")
        else:
            st.session_state.estimation = result

if result := st.session_state.get("estimation"):
    st.subheader("Estimación")
    st.markdown(result["text"])
    st.caption(f"Versión del prompt: {result['prompt_version']}")

with st.sidebar:
    st.header("Servicio")
    st.code(ESTIMATE_ENDPOINT, language="text")
