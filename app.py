"""Render the SkinMatch page with the current exports from the project."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "SkinMatch_Updated_Offline_Demo.html"
PROCESSED = ROOT / "data" / "processed"
DATA_SLOT = '<script id="skinmatch-server-data" type="application/json">{}</script>'
CATEGORIES = (("moisturisers", "moisturizers"), ("serums",), ("cleansers",))


def render_skinmatch(data_directory: Path = PROCESSED, template: Path = TEMPLATE) -> str:
    """Read the current ranking and match exports and embed them in the page."""
    directory = Path(data_directory)
    exports = {}
    for prefix in ("model2_rankings", "similar_products"):
        for aliases in CATEGORIES:
            for category in aliases:
                file = directory / f"{prefix}_{category}.csv"
                if file.is_file():
                    exports[file.name] = file.read_text(encoding="utf-8-sig")
                    break

    payload = {"exports": exports}
    catalogue_file = directory / "catalogue.json"
    if catalogue_file.is_file():
        catalogue = json.loads(catalogue_file.read_text(encoding="utf-8-sig"))
        if not isinstance(catalogue, list):
            raise ValueError("catalogue.json must be a list of product records.")
        for product in catalogue:
            fields = ("id", "name", "brand", "category", "price", "size", "ingredients")
            if not isinstance(product, dict) or not all(field in product for field in fields):
                raise ValueError("Each catalogue record must include " + ", ".join(fields) + ".")
            if product["category"] == "moisturisers":
                product["category"] = "moisturizers"
        payload["catalogue"] = catalogue

    page = template.read_text(encoding="utf-8")
    if page.count(DATA_SLOT) != 1:
        raise ValueError("The SkinMatch template must contain one server data slot.")
    # Keep CSV and catalogue strings inside the inert JSON script element.
    json_text = json.dumps(payload, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
    slot = '<script id="skinmatch-server-data" type="application/json">' + json_text + '</script>'
    return page.replace(DATA_SLOT, slot, 1)


def main() -> None:
    import streamlit as st

    st.set_page_config(page_title="SkinMatch", layout="wide")
    st.markdown(
        """<style>
        header[data-testid="stHeader"] {display: none;}
        footer {display: none;}
        .block-container, [data-testid="stMainBlockContainer"] {padding: 0 !important; max-width: 100% !important;}
        [data-testid="stVerticalBlock"] {gap: 0 !important;}
        </style>""",
        unsafe_allow_html=True,
    )
    st.iframe(render_skinmatch(), height="content")


if __name__ == "__main__":
    main()
