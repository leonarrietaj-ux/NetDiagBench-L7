from pathlib import Path

path = Path("src/layer5_orchestrator/agent.py")
text = path.read_text(encoding="utf-8")

old_sig = (
    "    def _parse_final_diagnosis(\n"
    "        self,\n"
    "        scenario: EscenarioLabContract,\n"
    "        model_id: str,\n"
    "        response_text: str,\n"
    "        evidence_list: list[str],\n"
    "        execution_mode: str = \"sintetico_determinista\",\n"
    "        tool_blocked_penalty: bool = False,\n"
    "        context_truncated: bool = False,\n"
    "        ttft_final_ms: float = 0.0\n"
    "    ) -> DiagnosticoFinalContract:"
)

new_sig = (
    "    def _parse_final_diagnosis(\n"
    "        self,\n"
    "        scenario: EscenarioLabContract,\n"
    "        model_id: str,\n"
    "        response_text: str,\n"
    "        evidence_list: list[str],\n"
    "        execution_mode: str = \"sintetico_determinista\",\n"
    "        engine_mode: str = \"deterministic_simulator\",\n"
    "        tool_blocked_penalty: bool = False,\n"
    "        context_truncated: bool = False,\n"
    "        ttft_final_ms: float = 0.0\n"
    "    ) -> DiagnosticoFinalContract:"
)

text = text.replace(old_sig.replace("\n", "\r\n"), new_sig.replace("\n", "\r\n"))
if old_sig in text:
    text = text.replace(old_sig, new_sig)

old_block = (
    "        # 6. Evidencias y evaluación de respaldo (estrictamente empírico)\n"
    "        is_backed = bool(evidence_list and len(evidence_list) > 0) and not tool_blocked_penalty\n"
    "        score_components = [bool(root_cause), bool(affected), bool(action), is_backed]\n"
    "        confidence_val = round(sum(score_components) / len(score_components), 2)"
)

new_block = (
    "        # 6. Evidencias y evaluación de respaldo (estrictamente empírico)\n"
    "        if tool_blocked_penalty or not evidence_list:\n"
    "            c6_val = 0\n"
    "            is_backed = False\n"
    "        else:\n"
    "            req_ev = getattr(scenario.ground_truth, \"minimum_required_evidence\", [])\n"
    "            matched_ev = False\n"
    "            if req_ev:\n"
    "                for ev_item in evidence_list:\n"
    "                    for r_item in req_ev:\n"
    "                        sub_target = r_item.split(\" -> \")[-1].strip() if \" -> \" in r_item else r_item.strip()\n"
    "                        if sub_target.lower() in ev_item.lower():\n"
    "                            matched_ev = True\n"
    "                            break\n"
    "                    if matched_ev:\n"
    "                        break\n"
    "            else:\n"
    "                matched_ev = True\n"
    "\n"
    "            if matched_ev:\n"
    "                c6_val = 2\n"
    "                is_backed = True\n"
    "            else:\n"
    "                c6_val = 1\n"
    "                is_backed = True\n"
    "\n"
    "        score_components = [bool(root_cause), bool(affected), bool(action), is_backed]\n"
    "        confidence_val = round(sum(score_components) / len(score_components), 2)"
)

text = text.replace(old_block.replace("\n", "\r\n"), new_block.replace("\n", "\r\n"))
if old_block in text:
    text = text.replace(old_block, new_block)

old_diag = (
    "        return DiagnosticoFinalContract(\n"
    "            scenario_id=scenario.scenario_id,\n"
    "            model_id=model_id,\n"
    "            root_cause=root_cause,\n"
    "            affected_component=affected,\n"
    "            suggested_action=action,\n"
    "            natural_language_explanation=clean_exp,\n"
    "            supporting_evidence=evidence_list if not tool_blocked_penalty else [],\n"
    "            is_evidence_backed=is_backed,\n"
    "            confidence_score=confidence_val,\n"
    "            execution_mode=execution_mode,\n"
    "            tool_blocked_penalty=tool_blocked_penalty,"
)

new_diag = (
    "        return DiagnosticoFinalContract(\n"
    "            scenario_id=scenario.scenario_id,\n"
    "            model_id=model_id,\n"
    "            root_cause=root_cause,\n"
    "            affected_component=affected,\n"
    "            suggested_action=action,\n"
    "            natural_language_explanation=clean_exp,\n"
    "            supporting_evidence=evidence_list if not tool_blocked_penalty else [],\n"
    "            is_evidence_backed=is_backed,\n"
    "            confidence_score=confidence_val,\n"
    "            execution_mode=execution_mode,\n"
    "            engine_mode=engine_mode,\n"
    "            factual_accuracy_c6=c6_val,\n"
    "            tool_blocked_penalty=tool_blocked_penalty,"
)

text = text.replace(old_diag.replace("\n", "\r\n"), new_diag.replace("\n", "\r\n"))
if old_diag in text:
    text = text.replace(old_diag, new_diag)

path.write_text(text, encoding="utf-8")
print("Agent.py successfully updated!")
