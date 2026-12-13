"""Validate that a batch Slide Script is bound to approved page and style profiles."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


PAGE_FAMILY_CONTRACTS = {
    "OPENING": "OPENING", "COVER": "OPENING",
    "OVERVIEW": "OVERVIEW", "LESSON_OVERVIEW": "OVERVIEW",
    "VISUAL_MIND_MAP": "VISUAL_MIND_MAP", "LESSON_VISUAL_MAP": "VISUAL_MIND_MAP",
    "TEXT_READING_PAGE": "TEXT_READING", "PARAGRAPH_TEXT": "TEXT_READING", "TEXT_AND_CONTEXT": "TEXT_READING",
    "COMPREHENSION": "COMPREHENSION", "MEANING_COMPREHENSION": "COMPREHENSION",
    "RHETORIC": "RHETORIC", "RHETORIC_DISCOVERY": "RHETORIC",
    "SENTENCE_PATTERN": "SENTENCE_PATTERN",
    "CHARACTER_COMPARISON_PAGE": "SHAPE_NEAR", "SHAPE_NEAR": "SHAPE_NEAR",
    "POLYPHONIC": "POLYPHONIC", "POLYPHONIC_PAGE": "POLYPHONIC",
    "IDIOM": "IDIOM", "IDIOM_APPLICATION": "IDIOM",
    "LANGUAGE_ACTIVITY": "LANGUAGE_ACTIVITY", "TEXTBOOK_ACTIVITY": "LANGUAGE_ACTIVITY", "ACTIVITY": "LANGUAGE_ACTIVITY",
    "SUMMARY_TRANSFER": "SUMMARY_TRANSFER", "SUMMARY": "SUMMARY_TRANSFER", "TRANSFER": "SUMMARY_TRANSFER",
}

PAGE_SPECIFIC_REQUIRED = {
    "TEXT_READING": {"text_coverage", "paragraph_ref", "vocab_refs", "language_placement"},
    "COMPREHENSION": {"question", "evidence_refs", "response_mode"},
    "RHETORIC": {"rhetoric_name", "source_sentence", "effect_prompt"},
    "SENTENCE_PATTERN": {"pattern", "source_sentence", "practice_prompt"},
    "POLYPHONIC": {"character", "pronunciations", "context_examples"},
    "IDIOM": {"idiom_application_plan"},
    "LANGUAGE_ACTIVITY": {"activity_ref", "student_output", "operation_steps"},
    "SUMMARY_TRANSFER": {"summary_statement", "evidence_refs", "transfer_prompt"},
}


def canonical_hash(value: Any) -> str:
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def page_spec_hash(page: dict[str, Any]) -> str:
    """Hash the page specification without its self-referential hash field."""
    value = dict(page)
    value.pop("page_spec_sha256", None)
    return canonical_hash(value)


def fail(message: str) -> None:
    raise ValueError(message)


def validate_character_layout(page: dict[str, Any], slide_id: str) -> None:
    contract = PAGE_FAMILY_CONTRACTS.get(page.get("page_family"))
    if contract not in {"SHAPE_NEAR", "POLYPHONIC"}:
        return
    plan = page.get("page_specific_plan")
    if not isinstance(plan, dict) or plan.get("zhuyin_layout") != "VERTICAL":
        fail(f"VERTICAL_ZHUYIN_REQUIRED at {slide_id}")
    if contract != "SHAPE_NEAR":
        return

    comparison = page.get("character_comparison_plan")
    if not isinstance(comparison, dict):
        fail(f"SHAPE_NEAR_GROUP_OVERFLOW at {slide_id}")
    count = comparison.get("group_count")
    refs = comparison.get("group_refs")
    if (type(count) is not int or count not in (1, 2) or not isinstance(refs, list)
            or len(refs) != count or not all(isinstance(k, str) and k.strip() for k in refs)
            or len(set(refs)) != count):
        fail(f"SHAPE_NEAR_GROUP_OVERFLOW at {slide_id}")
    members = comparison.get("group_members")
    if not isinstance(members, dict) or set(members) != set(refs):
        fail(f"SHAPE_NEAR_MEMBERS_INVALID at {slide_id}")
    for ref in refs:
        chars = members[ref]
        if (not isinstance(chars, list) or len(chars) < 2
                or not all(isinstance(c, str) and len(c) == 1 and c.strip() for c in chars)
                or len(set(chars)) != len(chars)):
            fail(f"SHAPE_NEAR_MEMBERS_INVALID at {slide_id}: {ref}")
        if len(chars) > 4 and count != 1:
            fail(f"SHAPE_NEAR_SINGLE_GROUP_REQUIRED at {slide_id}: {ref}")


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read JSON {path}: {exc}")
    if not isinstance(value, dict):
        fail(f"JSON root must be an object: {path}")
    return value


def validate(slide_script_path: Path, page_detail_path: Path, style_selection_path: Path, role_selection_path: Path) -> None:
    slide_script = load_json(slide_script_path)
    page_detail_root = load_json(page_detail_path)
    style_selection = load_json(style_selection_path)
    role_selection = load_json(role_selection_path)
    page_detail = page_detail_root.get("page_detail_confirmation", page_detail_root)
    if not isinstance(page_detail, dict):
        fail("page-detail root must contain page_detail_confirmation object")
    if page_detail.get("status") != "approved":
        fail("PAGE_DETAIL_CONFIRMATION status must be approved")
    if page_detail.get("batch_lock_mode") != "EXACT_PAGE_DETAIL":
        fail("PAGE_DETAIL_CONFIRMATION batch_lock_mode must be EXACT_PAGE_DETAIL")
    page_number_system = page_detail.get("page_number_system")
    section_marker_system = page_detail.get("section_marker_system")
    for system, label in ((page_number_system, "PAGE_NUMBER_SYSTEM"), (section_marker_system, "SECTION_MARKER_SYSTEM")):
        if not isinstance(system, dict) or system.get("status") not in {"CONFIRMED", "LOCKED"}:
            fail(f"{label}_UNCONFIRMED")
        for field in ("system_id", "format", "position", "font_role", "color_role", "visibility_policy"):
            if not isinstance(system.get(field), str) or not system[field].strip():
                fail(f"{label}_INCOMPLETE")
        supplied_hash = system.get("system_sha256")
        expected_hash = canonical_hash({k: v for k, v in system.items() if k != "system_sha256"})
        if supplied_hash != expected_hash:
            fail(f"{label}_HASH_MISMATCH")
    if style_selection.get("status") != "CONFIRMED" or style_selection.get("teacher_confirmation_status") != "CONFIRMED":
        fail("STYLE_SELECTION_REQUIRED: Style Selection Profile must be CONFIRMED")
    style_core = style_selection.get("style_core")
    if not isinstance(style_core, dict) or not style_core.get("style_core_id"):
        fail("STYLE_SELECTION_REQUIRED: selected style_core_id is missing")
    selected_style_id = style_core["style_core_id"]
    style_variants = style_selection.get("page_variants")
    if not isinstance(style_variants, list) or not style_variants:
        fail("STYLE_LAYOUT_BINDING_REQUIRED: page_variants are missing")
    style_variant_by_id: dict[str, dict[str, Any]] = {}
    for variant in style_variants:
        if not isinstance(variant, dict) or not variant.get("variant_id") or not variant.get("page_family") or not variant.get("layout_id"):
            fail("STYLE_LAYOUT_BINDING_REQUIRED: page variant identity is incomplete")
        contract = variant.get("layout_contract")
        if not isinstance(contract, dict) or not variant.get("layout_contract_sha256"):
            fail(f"STYLE_LAYOUT_BINDING_REQUIRED: layout contract missing for {variant.get('variant_id')}")
        if variant.get("layout_contract_sha256") != canonical_hash(contract):
            fail(f"STYLE_LAYOUT_HASH_MISMATCH: {variant.get('variant_id')}")
        if variant["variant_id"] in style_variant_by_id:
            fail(f"STYLE_LAYOUT_BINDING_REQUIRED: duplicate variant {variant['variant_id']}")
        style_variant_by_id[variant["variant_id"]] = variant
    if role_selection.get("status") != "CONFIRMED" or role_selection.get("teacher_confirmation_status") != "CONFIRMED":
        fail("CHARACTER_REGISTRY_WRITEBACK_REQUIRED: Role Selection Profile must be CONFIRMED")
    role_origin = role_selection.get("character_origin")
    writeback = role_selection.get("registry_writeback") or {}
    registry_ref = writeback.get("registry_ref")
    registry_path: Path | None = None
    if role_origin == "NEW_CHARACTER":
        if writeback.get("status") != "COMPLETE" or writeback.get("reuse_level") not in {"LESSON_ONLY", "REUSABLE_CANDIDATE"}:
            fail("CHARACTER_REGISTRY_WRITEBACK_REQUIRED")
        if not registry_ref:
            fail("CHARACTER_REGISTRY_WRITEBACK_REQUIRED: registry_ref missing")
        registry_path = Path(registry_ref)
        if not registry_path.is_absolute():
            registry_path = role_selection_path.parent / registry_path
        if not registry_path.is_file():
            fail("CHARACTER_REGISTRY_WRITEBACK_REQUIRED: registry file missing")
        if writeback.get("registry_sha256") != file_hash(registry_path):
            fail("CHARACTER_REGISTRY_HASH_MISMATCH")
        base_character_id = role_selection.get("base_character_id")
        core_dna_ref = role_selection.get("core_dna_ref")
        asset_refs = writeback.get("approved_asset_refs") or []
        if not base_character_id or not core_dna_ref or not asset_refs:
            fail("CHARACTER_DNA_MISSING or CHARACTER_ASSET_UNBOUND")
        registry_text = registry_path.read_text(encoding="utf-8", errors="replace")
        if base_character_id not in registry_text or core_dna_ref not in registry_text or any(asset not in registry_text for asset in asset_refs):
            fail("CHARACTER_REGISTRY_WRITEBACK_REQUIRED: registry record is incomplete")

    batch_lock = slide_script.get("batch_lock")
    if not isinstance(batch_lock, dict):
        fail("BATCH_CONSTRUCTION_LOCK missing from Slide Script")
    if batch_lock.get("status") != "LOCKED" or batch_lock.get("mode") != "EXACT_PAGE_DETAIL":
        fail("batch_lock must be LOCKED with EXACT_PAGE_DETAIL mode")
    expected_file_hash = file_hash(page_detail_path)
    expected_style_hash = file_hash(style_selection_path)
    if batch_lock.get("page_detail_confirmation_sha256") != expected_file_hash:
        fail("PAGE_DETAIL_HASH_MISMATCH")
    if batch_lock.get("style_selection_sha256") != expected_style_hash:
        fail("STYLE_SELECTION_HASH_MISMATCH")
    expected_role_hash = file_hash(role_selection_path)
    if batch_lock.get("role_selection_sha256") != expected_role_hash:
        fail("CHARACTER_REGISTRY_HASH_MISMATCH")
    if batch_lock.get("selected_style_id") != selected_style_id:
        fail("STYLE_DRIFT: selected_style_id does not match confirmed Style Selection Profile")
    if not batch_lock.get("page_detail_confirmation_ref") or not batch_lock.get("style_selection_ref"):
        fail("batch_lock source references are required")
    page_number_hash = canonical_hash({k: v for k, v in page_number_system.items() if k != "system_sha256"})
    section_marker_hash = canonical_hash({k: v for k, v in section_marker_system.items() if k != "system_sha256"})
    if batch_lock.get("page_number_system_sha256") != page_number_hash or batch_lock.get("section_marker_system_sha256") != section_marker_hash:
        fail("PAGE_NAVIGATION_SYSTEM_HASH_MISMATCH")
    if slide_script.get("page_number_system") != page_number_system or slide_script.get("section_marker_system") != section_marker_system:
        fail("PAGE_NAVIGATION_SYSTEM_DRIFT")

    pages = page_detail.get("pages")
    slides = slide_script.get("slides")
    lock_pages = batch_lock.get("pages")
    if not isinstance(pages, list) or not isinstance(slides, list) or not isinstance(lock_pages, list):
        fail("pages, slides and batch_lock.pages must be arrays")
    if len(slides) != len(pages) or len(lock_pages) != len(pages):
        fail("UNDECLARED_PAGE or missing page in batch lock")

    page_by_id = {page.get("page_id"): page for page in pages if isinstance(page, dict)}
    lock_by_slide = {entry.get("slide_id"): entry for entry in lock_pages if isinstance(entry, dict)}
    if len(page_by_id) != len(pages) or len(lock_by_slide) != len(lock_pages):
        fail("duplicate or missing page identifiers in PAGE_DETAIL_CONFIRMATION or batch lock")

    for expected_sequence, slide in enumerate(slides, start=1):
        if not isinstance(slide, dict):
            fail(f"slide {expected_sequence} must be an object")
        slide_id = slide.get("slide_id")
        if slide.get("sequence") != expected_sequence:
            fail(f"PAGE_ORDER_DRIFT at {slide_id or expected_sequence}")
        lock_entry = lock_by_slide.get(slide_id)
        if lock_entry is None:
            fail(f"UNDECLARED_PAGE: {slide_id}")
        page_id = lock_entry.get("page_detail_page_id")
        page = page_by_id.get(page_id)
        if page is None or page.get("sequence_index") != expected_sequence:
            fail(f"PAGE_ORDER_DRIFT at {page_id}")
        navigation_marker = page.get("navigation_marker")
        if not isinstance(navigation_marker, dict):
            fail(f"PAGE_SEQUENCE_MARKER_MISSING at {slide_id}")
        if navigation_marker.get("page_number_system_sha256") != page_number_hash or navigation_marker.get("section_marker_system_sha256") != section_marker_hash:
            fail(f"PAGE_NAVIGATION_SYSTEM_DRIFT at {slide_id}")
        page_token = navigation_marker.get("page_number_token")
        expected_token = f"P{expected_sequence:02d}" if page_number_system["format"] == "P##" else f"{expected_sequence:02d}"
        if page_token != expected_token or navigation_marker.get("page_number_position") != page_number_system["position"]:
            fail(f"PAGE_NAVIGATION_SYSTEM_DRIFT at {slide_id}")
        if section_marker_system["visibility_policy"] == "ALL_PAGES" and not navigation_marker.get("section_marker_token"):
            fail(f"SECTION_MARKER_MISSING at {slide_id}")
        actual_page_hash = page_spec_hash(page)
        if page.get("page_spec_sha256") != actual_page_hash or lock_entry.get("page_spec_sha256") != actual_page_hash:
            fail(f"PAGE_SPEC_HASH_MISMATCH at {slide_id}")
        if slide.get("page_detail_page_sha256") != actual_page_hash:
            fail(f"PAGE_SPEC_HASH_MISMATCH at Slide Script {slide_id}")
        if slide.get("page_detail_confirmation_sha256") != expected_file_hash:
            fail(f"PAGE_DETAIL_HASH_MISMATCH at Slide Script {slide_id}")
        if slide.get("style_core_id") != selected_style_id:
            fail(f"STYLE_DRIFT at Slide Script {slide_id}")
        if page.get("page_family") and slide.get("page_family") != page.get("page_family"):
            fail(f"PAGE_FAMILY_DRIFT at {slide_id}")
        page_family = page.get("page_family")
        expected_contract = PAGE_FAMILY_CONTRACTS.get(page_family)
        actual_contract = page.get("page_family_contract_id")
        if expected_contract is None or not actual_contract:
            fail(f"PAGE_FAMILY_CONTRACT_MISSING at {slide_id}")
        if actual_contract != expected_contract:
            fail(f"PAGE_FAMILY_CONTRACT_MISMATCH at {slide_id}")
        if not isinstance(page.get("page_specific_plan"), dict) or not page["page_specific_plan"]:
            fail(f"PAGE_FAMILY_CONTRACT_MISSING at {slide_id}")
        required_plan_fields = PAGE_SPECIFIC_REQUIRED.get(expected_contract, set())
        missing_plan_fields = sorted(required_plan_fields - set(page["page_specific_plan"]))
        if missing_plan_fields:
            fail(f"PAGE_FAMILY_CONTRACT_MISSING at {slide_id}: {','.join(missing_plan_fields)}")
        validate_character_layout(page, slide_id)
        if page_family in {"IDIOM", "IDIOM_APPLICATION"}:
            idiom = page.get("idiom_application_plan")
            if not isinstance(idiom, dict):
                fail(f"PAGE_FAMILY_CONTRACT_MISSING at {slide_id}")
            if idiom.get("visual_semantic_mode") not in {"EXTENDED_MEANING_EXAMPLE", "CONTEXTUAL_APPLICATION"}:
                fail(f"IDIOM_EXAMPLE_VISUAL_MISMATCH at {slide_id}")
            if idiom.get("literal_image_prohibited") is not True:
                fail(f"IDIOM_LITERAL_IMAGE at {slide_id}")
            for key in ("example_sentence", "example_scene_subject", "example_scene_action", "semantic_relation"):
                if not isinstance(idiom.get(key), str) or not idiom[key].strip():
                    fail(f"IDIOM_EXAMPLE_VISUAL_MISMATCH at {slide_id}")
        layout_spec = page.get("layout_spec")
        if not isinstance(layout_spec, dict):
            fail(f"STYLE_LAYOUT_BINDING_REQUIRED at {slide_id}")
        style_variant_id = layout_spec.get("style_variant_id")
        layout_id = layout_spec.get("layout_id")
        layout_contract = layout_spec.get("layout_contract")
        layout_contract_hash = layout_spec.get("layout_contract_sha256")
        variant = style_variant_by_id.get(style_variant_id)
        if variant is None or variant.get("page_family") != page.get("page_family"):
            fail(f"LAYOUT_SPEC_DRIFT at {slide_id}")
        if layout_id != variant.get("layout_id") or not isinstance(layout_contract, dict) or layout_contract_hash != canonical_hash(layout_contract) or layout_contract_hash != variant.get("layout_contract_sha256") or layout_contract != variant.get("layout_contract"):
            fail(f"LAYOUT_SPEC_DRIFT at {slide_id}")
        if slide.get("style_variant_id") != style_variant_id or slide.get("layout_id") != layout_id or slide.get("layout_contract_sha256") != layout_contract_hash:
            fail(f"LAYOUT_SPEC_DRIFT at Slide Script {slide_id}")
        if slide.get("page_family") in {"TEXT_READING_PAGE", "PARAGRAPH_TEXT", "TEXT_AND_CONTEXT"} or str(page.get("section_id", "")).startswith("paragraph"):
            coverage = page.get("text_coverage")
            if not isinstance(coverage, dict):
                fail(f"PARAGRAPH_TEXT_INCOMPLETE at {slide_id}")
            if coverage.get("source_unit_type") not in {"NATURAL_PARAGRAPH", "POETRY_STANZA", "MEANING_UNIT"}:
                fail(f"PARAGRAPH_SOURCE_UNIT_DRIFT at {slide_id}")
            if not coverage.get("source_unit_ids") or coverage.get("text_integrity") != "COMPLETE_UNEDITED":
                fail(f"PARAGRAPH_TEXT_INCOMPLETE at {slide_id}")
            visible = page.get("student_visible_text") or {}
            body = visible.get("body") if isinstance(visible, dict) else None
            if not body:
                fail(f"PARAGRAPH_TEXT_INCOMPLETE at {slide_id}")
            image_spec = page.get("image_spec")
            if not isinstance(image_spec, dict) or image_spec.get("text_in_image") is not False:
                fail(f"TEXT_EMBEDDING_FAIL at {slide_id}")
            if image_spec.get("presentation_mode") == "COMIC_PANELS":
                panel_count = image_spec.get("panel_count")
                panel_order = image_spec.get("panel_order")
                panel_semantics = image_spec.get("panel_semantics")
                if not isinstance(panel_count, int) or panel_count < 2 or not isinstance(panel_order, list) or len(panel_order) != panel_count or not isinstance(panel_semantics, list) or len(panel_semantics) != panel_count or any(not item for item in panel_semantics):
                    fail(f"COMIC_PANEL_PLAN_INCOMPLETE at {slide_id}")
            navigation_marker = page.get("navigation_marker")
            if not isinstance(navigation_marker, dict) or not navigation_marker.get("page_number_token"):
                fail(f"PAGE_SEQUENCE_MARKER_MISSING at {slide_id}")
            vocabulary = coverage.get("vocabulary_coverage")
            if not isinstance(vocabulary, dict) or not isinstance(vocabulary.get("required_refs"), list):
                fail(f"PARAGRAPH_VOCABULARY_DROPPED at {slide_id}")
            if vocabulary.get("placement") not in {"INLINE_ADJACENT", "SIDE_BY_SIDE_ADJACENT", "CONTINUATION_ADJACENT"}:
                fail(f"PARAGRAPH_VOCABULARY_DETACHED at {slide_id}")
            vocabulary_marking = coverage.get("vocabulary_marking")
            if (
                not isinstance(vocabulary_marking, dict)
                or vocabulary_marking.get("visual_style") != "PALE_BRUSH_BEHIND_TEXT"
                or vocabulary_marking.get("line_only_allowed") is not False
            ):
                fail(f"VOCAB_MARK_STYLE_INVALID at {slide_id}")
            typography = coverage.get("projection_typography")
            if not isinstance(typography, dict) or typography.get("profile") != "CLASSROOM_PROJECTOR" or typography.get("effective_pt_verified") is not True:
                fail(f"CLASSROOM_FONT_SIZE_UNVERIFIED at {slide_id}")
            try:
                body_min_pt = float(typography.get("body_min_pt", 0))
                vocabulary_min_pt = float(typography.get("vocabulary_min_pt", 0))
            except (TypeError, ValueError):
                fail(f"CLASSROOM_FONT_SIZE_UNVERIFIED at {slide_id}")
            if body_min_pt < 32 or vocabulary_min_pt < 28:
                fail(f"CLASSROOM_FONT_TOO_SMALL at {slide_id}")
            text_rendering = slide.get("text_rendering")
            layers = text_rendering.get("layers") if isinstance(text_rendering, dict) else None
            if not isinstance(layers, list) or not layers:
                fail(f"CLASSROOM_FONT_SIZE_UNVERIFIED at {slide_id}")
            student_layers = [layer for layer in layers if isinstance(layer, dict) and layer.get("visibility", "STUDENT") == "STUDENT"]
            if not student_layers:
                fail(f"CLASSROOM_FONT_SIZE_UNVERIFIED at {slide_id}")
            for layer in student_layers:
                try:
                    font_size_pt = float(layer.get("font_size_pt", 0))
                except (TypeError, ValueError):
                    fail(f"CLASSROOM_FONT_SIZE_UNVERIFIED at {slide_id}")
                role = layer.get("font_role", "BODY")
                minimum = vocabulary_min_pt if role in {"VOCABULARY", "VOCAB"} else body_min_pt
                if font_size_pt < minimum:
                    fail(f"CLASSROOM_FONT_TOO_SMALL at {slide_id}")
            if coverage.get("coverage_mode") == "SPLIT_CONTINUATION":
                if not coverage.get("split_group_id") or not coverage.get("split_reason"):
                    fail(f"PARAGRAPH_SPLIT_UNJUSTIFIED at {slide_id}")
        page_refs = set(page.get("source_refs") or [])
        slide_refs = set(slide.get("source_refs") or [])
        if page_refs and not page_refs.issubset(slide_refs):
            fail(f"PAGE_DETAIL_SOURCE_CONFLICT at {slide_id}")

        render_request = slide.get("render_request")
        if render_request is not None:
            if not isinstance(render_request, dict):
                fail(f"RENDER_REQUEST_UNBOUND at {slide_id}")
            if render_request.get("page_detail_page_sha256") != actual_page_hash or render_request.get("page_detail_confirmation_sha256") != expected_file_hash:
                fail(f"RENDER_REQUEST_UNBOUND at {slide_id}")
            if render_request.get("style_core_id") != selected_style_id:
                fail(f"STYLE_DRIFT in Render Request at {slide_id}")
            if render_request.get("style_variant_id") != style_variant_id or render_request.get("layout_id") != layout_id or render_request.get("layout_contract_sha256") != layout_contract_hash:
                fail(f"LAYOUT_SPEC_DRIFT in Render Request at {slide_id}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--slide-script", required=True, type=Path)
    parser.add_argument("--page-detail", required=True, type=Path)
    parser.add_argument("--style-selection", required=True, type=Path)
    parser.add_argument("--role-selection", required=True, type=Path)
    args = parser.parse_args()
    try:
        validate(args.slide_script, args.page_detail, args.style_selection, args.role_selection)
    except ValueError as exc:
        print(f"BATCH_CONSTRUCTION_LOCK_FAIL: {exc}")
        return 1
    print("Batch construction lock passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
