"""
client_library_coverage.py
===========================
For the breaking changes (BCs) detected by each LLM / context-variant config,
reports how many unique client projects and unique libraries (and library
categories) are covered.

Inputs (already local, no /Volumes dependency):
  RQ2_data/Stats/bc_detection_per_instance.csv   — per-instance metadata (client, library, ...)
  RQ2_data/Stats/detected_bc_across_models.csv   — long format, one row per (custom_id, model, context_variant)
                                                    that had bc_detected == True
  RQ2_data/Stats/library_category_verified.csv   — dependencyArtifactID -> Maven library category,
                                                    manually verified against Maven Central. This is a
                                                    local copy of the LibraryCategory column from
                                                    FinalCandidateBUMPUsed.csv (drive: ConfigFiles/).

Outputs (written to RQ2_data/Stats/ClientLibraryCoverage/):
  coverage_by_model_context.csv   — unique clients/libraries/categories per (model, context_variant)
  coverage_by_model.csv           — same, aggregated across context variants per model
  coverage_by_context.csv         — same, aggregated across models per context variant
  coverage_overall.csv            — single row, aggregated across every detected BC
  library_category_map.csv        — dependencyArtifactID -> verified Maven category -> paper
                                     (Table II) category, for auditing
"""

import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_CSV = BASE_DIR / "RQ2_data" / "Stats" / "bc_detection_per_instance.csv"
DETECTED_CSV = BASE_DIR / "RQ2_data" / "Stats" / "detected_bc_across_models.csv"
CATEGORY_CSV = BASE_DIR / "RQ2_data" / "Stats" / "library_category_verified.csv"
OUTPUT_DIR = BASE_DIR / "RQ2_data" / "Stats" / "ClientLibraryCoverage"

# Paper (Table II) row order: "Library categories in the retained dataset".
TABLE2_CATEGORY_ORDER = [
    "JSON Libraries",
    "Logging API",
    "Application framework",
    "Web server / Servlet",
    "Parser generation",
    "Other Utilities",
    "Mocking library",
    "Maven Plugins",
    "HTTP Clients",
]

# Maven category (library_category_verified.csv, manually verified against Maven
# Central) -> Table II category. Every Maven category maps 1:1 by name except
# the six singleton categories (one instance each) folded into "Other Utilities".
MAVEN_TO_TABLE2 = {
    "JSON Libraries":        "JSON Libraries",
    "Logging API":           "Logging API",
    "Application Framework": "Application framework",
    "Web Servers":           "Web server / Servlet",
    "Parser Generator":      "Parser generation",
    "Mocking":               "Mocking library",
    "Maven Plugins":         "Maven Plugins",
    "Http Clients":          "HTTP Clients",
    "Data Binding":          "Other Utilities",
    "PDF Utilities":         "Other Utilities",
    "SSH Libraries":         "Other Utilities",
    "XML Processing":        "Other Utilities",
    "Parser Library":        "Other Utilities",
    "Database":              "Other Utilities",
}


def load_category_map() -> dict:
    cat = pd.read_csv(CATEGORY_CSV)
    mapping = {}
    for artifact, maven_cat in zip(cat["dependencyArtifactID"], cat["LibraryCategory"]):
        if maven_cat not in MAVEN_TO_TABLE2:
            raise ValueError(f"No Table II grouping for Maven category: {maven_cat!r} ({artifact})")
        mapping[artifact] = MAVEN_TO_TABLE2[maven_cat]
    return mapping


ARTIFACT_TABLE_CATEGORY = load_category_map()


def load_merged() -> pd.DataFrame:
    inst = pd.read_csv(INSTANCE_CSV)
    det = pd.read_csv(DETECTED_CSV)

    missing = set(det["custom_id"]) - set(inst["custom_id"])
    if missing:
        raise ValueError(f"detected custom_ids missing from instance metadata: {missing}")

    merged = det.merge(
        inst[["custom_id", "clientProject", "clientProjectOrganisation", "dependencyArtifactID"]],
        on="custom_id",
        how="left",
    )

    merged["library_category"] = merged["dependencyArtifactID"].map(ARTIFACT_TABLE_CATEGORY)
    unmapped = merged.loc[merged["library_category"].isna(), "dependencyArtifactID"].unique()
    if len(unmapped):
        raise ValueError(f"No library_category mapping for: {sorted(unmapped)}")

    return merged


def coverage_stats(df: pd.DataFrame) -> dict:
    return {
        "detected_bcs":            df["custom_id"].nunique(),
        "unique_clients":          df["clientProject"].nunique(),
        "unique_libraries":        df["dependencyArtifactID"].nunique(),
        "unique_library_categories": df["library_category"].nunique(),
        "library_categories":      "|".join(sorted(df["library_category"].unique())),
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    merged = load_merged()

    # ── Per (model, context_variant) ──────────────────────────────────────
    by_model_context = (
        merged.groupby(["model", "context_variant"])
        .apply(lambda g: pd.Series(coverage_stats(g)), include_groups=False)
        .reset_index()
    )
    by_model_context.to_csv(OUTPUT_DIR / "coverage_by_model_context.csv", index=False)

    # ── Per model (all context variants combined) ─────────────────────────
    by_model = (
        merged.groupby("model")
        .apply(lambda g: pd.Series(coverage_stats(g)), include_groups=False)
        .reset_index()
    )
    by_model.to_csv(OUTPUT_DIR / "coverage_by_model.csv", index=False)

    # ── Per context variant (all models combined) ─────────────────────────
    by_context = (
        merged.groupby("context_variant")
        .apply(lambda g: pd.Series(coverage_stats(g)), include_groups=False)
        .reset_index()
    )
    by_context.to_csv(OUTPUT_DIR / "coverage_by_context.csv", index=False)

    # ── Overall (every detected BC, any model/context) ────────────────────
    overall = pd.DataFrame([coverage_stats(merged)])
    overall.to_csv(OUTPUT_DIR / "coverage_overall.csv", index=False)

    # ── Library category map used (for auditing) ──────────────────────────
    maven_cat = pd.read_csv(CATEGORY_CSV).set_index("dependencyArtifactID")["LibraryCategory"]
    cat_map_df = pd.DataFrame(
        [
            (artifact, maven_cat.get(artifact, ""), table_cat)
            for artifact, table_cat in sorted(ARTIFACT_TABLE_CATEGORY.items())
        ],
        columns=["dependencyArtifactID", "maven_category", "library_category"],
    )
    cat_map_df.to_csv(OUTPUT_DIR / "library_category_map.csv", index=False)

    print("=== Overall ===")
    print(overall.to_string(index=False))
    print("\n=== By model ===")
    print(by_model.to_string(index=False))
    print("\n=== By context ===")
    print(by_context.to_string(index=False))
    print("\n=== By model x context ===")
    print(by_model_context.to_string(index=False))
    print(f"\nWritten to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
