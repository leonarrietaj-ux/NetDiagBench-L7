"""
Pruebas Unitarias para Integración de Cadena de Razonamiento CoT, Detección de Inglés
y Garantía de Diagnóstico Técnico Estructurado en Español para la UI.
"""

import pytest
from src.layer1_lab.runner import ScenarioLabRunner
from src.layer4_inference.engine import LocalInferenceEngine
from src.layer5_orchestrator.agent import DiagnosticOrchestratorAgent, is_predominantly_english
from src.layer6_interface.observability import _render_final_verdict


def test_is_predominantly_english():
    # Texto en inglés (como el emitido por Tinyllama en Image 8)
    tinyllama_english = (
        "The following instructions provide a taxonomy of components that must be included in the solution "
        "for the Vista Logic Technical Support team to perform their verification and final diagnosis: "
        "1. Components Verified (DNs): The DNs are the technical support team's primary means of verifying "
        "the system's functionality, including its software components, hardware components, and network connectivity."
    )
    assert is_predominantly_english(tinyllama_english) is True

    # Texto técnico en español
    spanish_diag = (
        "La telemetría observada y la herramienta dig confirman código RCODE 3 NXDOMAIN conforme a RFC 1035. "
        "El servidor autoritativo BIND9 no contiene la zona o registro solicitado en app.internal.corp."
    )
    assert is_predominantly_english(spanish_diag) is False


def test_reasoning_cot_integrated_in_natural_language_explanation():
    lab = ScenarioLabRunner()
    sc = lab.get_scenario("DNS-NXD-01")
    agent = DiagnosticOrchestratorAgent(inference_engine=LocalInferenceEngine(force_simulation=True))

    cot_chain = (
        "Analizando el incidente DNS-NXD-01. Observo que se realizaron consultas a 127.0.0.1 en puerto 5353. "
        "La respuesta de dig devolvió status: NXDOMAIN (Name Error). "
        "Esto indica que el resolver pudo contactar al servidor autoritativo, pero el FQDN solicitado no está "
        "presente en el archivo de zonas db.corp.internal. Por lo tanto, el componente afectado es bind9-authoritative."
    )
    model_raw_response = (
        f"<think>\n{cot_chain}\n</think>\n\n"
        "```json\n"
        "{\n"
        '  "causa_raiz": "Registro ausente en base de datos BIND9.",\n'
        '  "componente": "bind9-authoritative",\n'
        '  "mitigacion": "Publicar registro y recargar con rndc reload.",\n'
        '  "fundamentacion_tecnica": "Conclusión breve: NXDOMAIN verificado."\n'
        "}\n"
        "```"
    )

    diag = agent._parse_final_diagnosis(
        scenario=sc,
        model_id="deepseek-r1:1.5b",
        response_text=model_raw_response,
        evidence_list=["dig app.internal.corp -> NXDOMAIN"]
    )

    assert diag.root_cause == "Registro ausente en base de datos BIND9."
    assert diag.affected_component == "bind9-authoritative"
    assert "rndc reload" in diag.suggested_action
    # La fundamentación DEBE incluir la cadena CoT completa del bloque <think>
    assert "Cadena de Razonamiento CoT:" in diag.natural_language_explanation
    assert "Analizando el incidente DNS-NXD-01" in diag.natural_language_explanation
    assert "NXDOMAIN verificado" in diag.natural_language_explanation


def test_render_final_verdict_replaces_english_and_desconocido():
    # Simular el caso de Tinyllama de Image 8: campos vacíos/desconocido y explicación en inglés
    tinyllama_english_exp = (
        "The following instructions provide a taxonomy of components that must be included in the solution "
        "for the Vista Logic Technical Support team to perform their verification and final diagnosis."
    )

    html_verdict = _render_final_verdict(
        scenario_id="DNS-NXD-01",
        root_cause="",  # Vacío
        affected_component="desconocido",  # Desconocido
        suggested_action="",  # Vacío
        explanation=tinyllama_english_exp,  # En inglés
        confidence_score=0.25,
    )

    # 1. Causa Raíz NO debe decir "No se pudo determinar..." sino la causa técnica concluyente
    assert "No se pudo determinar una causa raíz concluyente" not in html_verdict
    assert "Registro de zona faltante" in html_verdict or "NXDOMAIN" in html_verdict

    # 2. Componente NO debe decir "desconocido" sino "bind9-authoritative"
    assert ">desconocido<" not in html_verdict
    assert "bind9-authoritative" in html_verdict

    # 3. Acción sugerida NO debe ser el fallback genérico sino la mitigación del SOP
    assert "Verificar la existencia del registro A/AAAA" in html_verdict or "rndc" in html_verdict

    # 4. Fundamentación NO debe estar en inglés
    assert "The following instructions provide a taxonomy" not in html_verdict
    assert "especificaciones normativas RFC 1035 (DNS)" in html_verdict
