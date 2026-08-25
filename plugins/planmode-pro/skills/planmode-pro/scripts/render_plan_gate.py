#!/usr/bin/env python3
"""Validate PlanMode Pro data and embed it in the local HTML fragment."""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from typing import Any


SUPPORTED_TYPES = {
    "single_choice",
    "multi_choice",
    "ranking",
    "matrix_choice",
    "scale_choice",
    "allocation",
}
SAFE_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SCHEMA_VERSION = "2.1.0"
SUPPORTED_SCHEMA_VERSIONS = {"2.0.0", SCHEMA_VERSION}
ADVICE_CONFIDENCE = {"low", "medium", "high"}


def fail(message: str) -> None:
    raise ValueError(message)


def require_text(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        fail(f"{path} must be a non-empty string")
    return value


def require_list(value: Any, minimum: int, maximum: int, path: str) -> list[Any]:
    if not isinstance(value, list) or not minimum <= len(value) <= maximum:
        fail(f"{path} must contain {minimum}-{maximum} items")
    return value


def validate_named_items(
    value: Any,
    minimum: int,
    maximum: int,
    path: str,
    *,
    advisory: bool,
) -> list[dict[str, Any]]:
    items = require_list(value, minimum, maximum, path)
    ids: set[str] = set()
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            fail(f"{path}[{index}] must be an object")
        item_id = require_text(item.get("id"), f"{path}[{index}].id")
        require_text(item.get("label"), f"{path}[{index}].label")
        require_text(item.get("description"), f"{path}[{index}].description")
        if advisory:
            require_text(item.get("rationale"), f"{path}[{index}].rationale")
            require_text(item.get("tradeoffs"), f"{path}[{index}].tradeoffs")
        if "recommended" in item:
            fail(f"{path}[{index}].recommended is not supported; use question.advice")
        if item_id in ids:
            fail(f"{path} contains duplicate id {item_id!r}")
        ids.add(item_id)
    return items


def finite_number(value: Any, path: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        fail(f"{path} must be a finite number")
    return float(value)


def aligned(value: float, minimum: float, step: float) -> bool:
    quotient = (value - minimum) / step
    return math.isclose(quotient, round(quotient), abs_tol=1e-9)


def validate_advice(question: dict[str, Any], path: str) -> None:
    advice = question.get("advice")
    if not isinstance(advice, dict):
        fail(f"{path}.advice must be an object")
    if "recommendation" not in advice:
        fail(f"{path}.advice.recommendation is required and may be null")
    require_text(advice.get("rationale"), f"{path}.advice.rationale")
    require_text(advice.get("reconsiderWhen"), f"{path}.advice.reconsiderWhen")
    confidence = require_text(advice.get("confidence"), f"{path}.advice.confidence")
    if confidence not in ADVICE_CONFIDENCE:
        fail(f"{path}.advice.confidence must be one of {sorted(ADVICE_CONFIDENCE)}")

    recommendation = advice["recommendation"]
    if recommendation is None:
        return
    if not isinstance(recommendation, dict):
        fail(f"{path}.advice.recommendation must be an object or null")
    question_type = question["type"]
    if recommendation.get("type") != question_type:
        fail(f"{path}.advice.recommendation.type must equal {question_type!r}")

    if question_type in {"single_choice", "multi_choice"}:
        allowed_ids = {option["id"] for option in question["options"]}
        if question.get("allowOther") is True:
            allowed_ids.add("__other__")
        if question_type == "single_choice":
            option_id = require_text(recommendation.get("optionId"), f"{path}.advice.recommendation.optionId")
            if option_id not in allowed_ids:
                fail(f"{path}.advice.recommendation.optionId must reference an available option")
            if option_id == "__other__":
                require_text(recommendation.get("otherText"), f"{path}.advice.recommendation.otherText")
        else:
            option_ids = recommendation.get("optionIds")
            if not isinstance(option_ids, list) or any(not isinstance(item, str) for item in option_ids):
                fail(f"{path}.advice.recommendation.optionIds must be a string array")
            if len(option_ids) != len(set(option_ids)) or any(item not in allowed_ids for item in option_ids):
                fail(f"{path}.advice.recommendation.optionIds must contain unique available option ids")
            minimum = question.get("minSelections", 1)
            maximum = question.get("maxSelections", len(allowed_ids))
            if not minimum <= len(option_ids) <= maximum:
                fail(f"{path}.advice.recommendation.optionIds must satisfy the selection bounds")
            if "__other__" in option_ids:
                require_text(recommendation.get("otherText"), f"{path}.advice.recommendation.otherText")
    elif question_type == "ranking":
        item_ids = recommendation.get("itemIds")
        expected = [item["id"] for item in question["items"]]
        if (
            not isinstance(item_ids, list)
            or any(not isinstance(item_id, str) for item_id in item_ids)
            or len(item_ids) != len(expected)
            or len(set(item_ids)) != len(expected)
            or set(item_ids) != set(expected)
        ):
            fail(f"{path}.advice.recommendation.itemIds must be a complete unique permutation")
    elif question_type == "matrix_choice":
        selections = recommendation.get("selections")
        row_ids = {row["id"] for row in question["rows"]}
        column_ids = {column["id"] for column in question["columns"]}
        if (
            not isinstance(selections, dict)
            or set(selections) != row_ids
            or any(not isinstance(value, str) or value not in column_ids for value in selections.values())
        ):
            fail(f"{path}.advice.recommendation.selections must answer every matrix row with a valid column")
    elif question_type == "scale_choice":
        value_id = require_text(recommendation.get("valueId"), f"{path}.advice.recommendation.valueId")
        if value_id not in {value["id"] for value in question["values"]}:
            fail(f"{path}.advice.recommendation.valueId must reference a scale value")
    elif question_type == "allocation":
        values = recommendation.get("values")
        item_ids = {item["id"] for item in question["items"]}
        if not isinstance(values, dict) or set(values) != item_ids:
            fail(f"{path}.advice.recommendation.values must contain every allocation item")
        minimum = float(question["min"])
        maximum = float(question["max"])
        step = float(question["step"])
        numeric_values = [finite_number(values[item_id], f"{path}.advice.recommendation.values.{item_id}") for item_id in item_ids]
        if any(value < minimum or value > maximum or not aligned(value, minimum, step) for value in numeric_values):
            fail(f"{path}.advice.recommendation.values must be in range and step-aligned")
        if sum(numeric_values) <= 0:
            fail(f"{path}.advice.recommendation.values must have positive total weight")


def validate_question(question: Any, index: int, schema_version: str) -> str:
    path = f"questions[{index}]"
    if not isinstance(question, dict):
        fail(f"{path} must be an object")
    question_id = require_text(question.get("id"), f"{path}.id")
    question_type = require_text(question.get("type"), f"{path}.type")
    require_text(question.get("prompt"), f"{path}.prompt")
    if "required" in question and not isinstance(question["required"], bool):
        fail(f"{path}.required must be a boolean")
    if question_type not in SUPPORTED_TYPES:
        fail(f"{path}.type is unsupported: {question_type}")
    advisory = schema_version == SCHEMA_VERSION

    if question_type in {"single_choice", "multi_choice"}:
        options = validate_named_items(question.get("options"), 1, 6, f"{path}.options", advisory=advisory)
        if "allowOther" in question and not isinstance(question["allowOther"], bool):
            fail(f"{path}.allowOther must be a boolean")
        if question.get("allowOther") is True:
            require_text(question.get("otherDescription"), f"{path}.otherDescription")
            if advisory:
                require_text(question.get("otherRationale"), f"{path}.otherRationale")
                require_text(question.get("otherTradeoffs"), f"{path}.otherTradeoffs")
        if question_type == "multi_choice":
            available = len(options) + (1 if question.get("allowOther") is True else 0)
            minimum = question.get("minSelections", 1)
            maximum = question.get("maxSelections", available)
            if not isinstance(minimum, int) or not isinstance(maximum, int) or not 0 <= minimum <= maximum <= available:
                fail(f"{path} has unattainable selection bounds")
    elif question_type == "ranking":
        validate_named_items(question.get("items"), 2, 6, f"{path}.items", advisory=advisory)
    elif question_type == "matrix_choice":
        validate_named_items(question.get("rows"), 1, 6, f"{path}.rows", advisory=advisory)
        validate_named_items(question.get("columns"), 2, 4, f"{path}.columns", advisory=advisory)
    elif question_type == "scale_choice":
        values = validate_named_items(question.get("values"), 3, 7, f"{path}.values", advisory=advisory)
        default_id = require_text(question.get("defaultValueId"), f"{path}.defaultValueId")
        if default_id not in {value["id"] for value in values}:
            fail(f"{path}.defaultValueId must reference a scale value")
    elif question_type == "allocation":
        items = validate_named_items(question.get("items"), 2, 6, f"{path}.items", advisory=advisory)
        minimum = finite_number(question.get("min"), f"{path}.min")
        maximum = finite_number(question.get("max"), f"{path}.max")
        step = finite_number(question.get("step"), f"{path}.step")
        if minimum < 0 or maximum <= minimum or step <= 0 or not aligned(maximum, minimum, step):
            fail(f"{path} has an invalid allocation range")
        defaults = [finite_number(item.get("defaultValue"), f"{path}.items[{item_index}].defaultValue") for item_index, item in enumerate(items)]
        if any(value < minimum or value > maximum or not aligned(value, minimum, step) for value in defaults):
            fail(f"{path}.items default values must be in range and step-aligned")
        if sum(defaults) <= 0:
            fail(f"{path}.items must contain at least one positive default weight")
    if advisory:
        validate_advice(question, path)
    elif "advice" in question:
        fail(f"{path}.advice requires schemaVersion {SCHEMA_VERSION}")
    return question_id


def validate_gate(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        fail("root must be an object")
    version = require_text(data.get("schemaVersion"), "schemaVersion")
    if version not in SUPPORTED_SCHEMA_VERSIONS:
        fail(f"schemaVersion must be one of {sorted(SUPPORTED_SCHEMA_VERSIONS)}")
    if "flowId" in data:
        require_text(data.get("flowId"), "flowId")
    if "round" in data:
        fail("round is not supported; use optional sequence as non-controlling metadata")
    if "sequence" in data:
        sequence = data["sequence"]
        if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 1:
            fail("sequence must be a positive integer")
    require_text(data.get("gateId"), "gateId")
    if "stage" in data:
        require_text(data.get("stage"), "stage")
    if "brief" in data:
        require_text(data.get("brief"), "brief")
    questions = require_list(data.get("questions"), 1, 6, "questions")
    ids = [validate_question(question, index, version) for index, question in enumerate(questions)]
    if len(ids) != len(set(ids)):
        fail("question ids must be unique")
    return data


def embedded_json(data: dict[str, Any]) -> str:
    return (
        json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        .replace("<", "\\u003c")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--name", required=True)
    parser.add_argument("--standalone-preview", action="store_true", help="Also write a local host-theme preview document")
    args = parser.parse_args()

    if not SAFE_NAME.fullmatch(args.name):
        fail("--name must use lowercase letters, digits, and single hyphens")

    data = validate_gate(json.loads(args.input.read_text(encoding="utf-8")))
    template_path = Path(__file__).resolve().parent.parent / "assets" / "plan-gate-template.html"
    template = template_path.read_text(encoding="utf-8")
    marker = "__PLANMODE_GATE_DATA__"
    if template.count(marker) != 1:
        fail("template must contain exactly one data marker")
    if re.search(r"<(?:!doctype|html|head|body|meta)\b", template, re.IGNORECASE):
        fail("template must be an inline HTML fragment without document-level elements")

    result = template.replace(marker, embedded_json(data))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output_path = args.output_dir / f"{args.name}.html"
    output_path.write_text(result, encoding="utf-8", newline="\n")
    print(output_path)
    if args.standalone_preview:
        preview_path = args.output_dir / f"{args.name}-preview.html"
        preview = f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>PlanMode Pro preview</title>
  <style>
    :root {{ color-scheme: light dark; --foreground:#171717; --background:#fff; --card:#fff; --border:#dedede; --primary:#10a37f; --primary-foreground:#fff; --muted-foreground:#676767; --destructive:#d00e17; }}
    body {{ max-width:736px; margin:0 auto; padding:12px; background:var(--background); }}
    @media (prefers-color-scheme:dark) {{ :root {{ --foreground:#f2f2f2; --background:#212121; --card:#2f2f2f; --border:#4a4a4a; --primary:#19c37d; --primary-foreground:#0d2018; --muted-foreground:#b4b4b4; --destructive:#ff8585; }} }}
  </style>
</head>
<body>
<script>window.openai={{sendFollowUpMessage:async(value)=>{{document.documentElement.dataset.planmodePreviewSubmission=JSON.stringify(value);document.documentElement.dataset.planmodePreviewSubmitCount=String(Number(document.documentElement.dataset.planmodePreviewSubmitCount||0)+1);}}}};</script>
{result}
</body>
</html>'''
        preview_path.write_text(preview, encoding="utf-8", newline="\n")
        print(preview_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
