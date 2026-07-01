import argparse
import json
import os
from typing import Optional, Tuple, List, Any, Dict

import pandas as pd
import re
from shapely.geometry import Point, shape
from shapely.prepared import prep

try:
    import geopandas as gpd  # type: ignore
    HAS_GPD = True
except Exception:
    gpd = None  # type: ignore
    HAS_GPD = False


def detect_coordinate_columns(column_names: List[str]) -> Tuple[Optional[str], Optional[str]]:
    lower_names = [name.lower() for name in column_names]

    # Heuristics: choose columns whose names contain lat/lon-like tokens,
    # but avoid substring false-positives like "population".
    # We tokenize the name and match whole-word tokens.
    def tokenize(name: str) -> List[str]:
        return re.findall(r"[a-zA-Z]+", name.lower())

    lat_candidates: List[str] = []
    lon_candidates: List[str] = []
    for original, lower in zip(column_names, lower_names):
        tokens = set(tokenize(lower))
        # Latitude tokens
        if (
            ("lat" in tokens) or ("latitude" in tokens)
            or ("y" in tokens) or ("ycoord" in tokens)
            or lower.endswith("_y") or lower.endswith(" y")
        ):
            lat_candidates.append(original)
        # Longitude tokens
        if (
            ("lon" in tokens) or ("lng" in tokens)
            or ("long" in tokens) or ("longitude" in tokens)
            or ("x" in tokens) or ("xcoord" in tokens)
            or lower.endswith("_x") or lower.endswith(" x")
        ):
            lon_candidates.append(original)

    # Fallback: exact common names
    if not lat_candidates:
        for name in column_names:
            if name in {"lat", "LAT", "Latitude", "latitude", "Y", "y"}:
                lat_candidates.append(name)
                break
    if not lon_candidates:
        for name in column_names:
            if name in {"lon", "LON", "lng", "LONG", "long", "Longitude", "longitude", "X", "x"}:
                lon_candidates.append(name)
                break

    lat_col = lat_candidates[0] if lat_candidates else None
    lon_col = lon_candidates[0] if lon_candidates else None
    return lat_col, lon_col


def pick_region_property_from_columns(columns: List[str]) -> Optional[str]:
    candidates = [
        "reg_name", "name", "NAME", "NOME", "NOME_REG", "DEN_REG", "den_reg", "Regione", "REGIONE",
        "name_it", "nuts_name", "nuts_id", "NUTS_NAME", "NUTS_ID", "ISTAT", "COD_REG", "CODICE_REG",
        "SIGLA", "sigla", "reg_istat_code_num", "reg_istat_code"
    ]
    for candidate in candidates:
        if candidate in columns:
            return candidate
    return None


def pick_region_property_gdf(regions_gdf: "gpd.GeoDataFrame") -> Tuple[str, str]:
    prop = pick_region_property_from_columns(list(regions_gdf.columns))
    if prop is not None:
        return prop, "Region"
    regions_gdf["region_id"] = regions_gdf.index.astype(str)
    return "region_id", "Region"


def load_regions_geojson_shapely(geojson_path: str) -> Tuple[List[Any], List[Optional[str]], str]:
    """
    Load regions using pure json+shapely. Returns (prepared_geoms, region_values, output_col_name)
    region_values[i] aligns with prepared_geoms[i].
    """
    with open(geojson_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if data.get("type") != "FeatureCollection":
        raise ValueError("GeoJSON must be a FeatureCollection")

    features: List[Dict[str, Any]] = data.get("features", [])
    if not features:
        raise ValueError("GeoJSON has no features")

    # Decide region property by scanning first feature's properties
    first_props = features[0].get("properties", {}) or {}
    prop_candidate = pick_region_property_from_columns(list(first_props.keys()))
    output_col = "Region"

    prepared_geoms: List[Any] = []
    region_values: List[Optional[str]] = []
    for idx, feat in enumerate(features):
        geom = feat.get("geometry")
        if geom is None:
            continue
        shp = shape(geom)
        prepared_geoms.append(prep(shp))
        val: Optional[str]
        if prop_candidate and "properties" in feat and feat["properties"] is not None:
            val = str(feat["properties"].get(prop_candidate)) if feat["properties"].get(prop_candidate) is not None else None
        else:
            val = str(idx)
        region_values.append(val)

    return prepared_geoms, region_values, output_col


def main():
    parser = argparse.ArgumentParser(description="Assign Italian region to store points using a GeoJSON boundary file.")
    parser.add_argument("--excel", required=True, help="Path to the Excel file containing stores")
    parser.add_argument("--geojson", required=True, help="Path to the Italian regions GeoJSON file")
    parser.add_argument("--sheet", default=None, help="Sheet name (default: first sheet)")
    parser.add_argument("--lat-col", default=None, help="Latitude column name (auto-detect if omitted)")
    parser.add_argument("--lon-col", default=None, help="Longitude column name (auto-detect if omitted)")
    parser.add_argument("--epsg", default="4326", help="EPSG for input coordinates (default: 4326/WGS84)")
    parser.add_argument("--out", default=None, help="Output Excel path (default: <excel>_with_regions.xlsx)")
    args = parser.parse_args()

    if not os.path.exists(args.excel):
        raise FileNotFoundError(f"Excel not found: {args.excel}")
    if not os.path.exists(args.geojson):
        raise FileNotFoundError(f"GeoJSON not found: {args.geojson}")

    # Read Excel
    df = pd.read_excel(args.excel, sheet_name=(args.sheet if args.sheet is not None else 0))
    original_index_name = df.index.name

    lat_col = args.lat_col
    lon_col = args.lon_col
    if lat_col is None or lon_col is None:
        auto_lat, auto_lon = detect_coordinate_columns(list(df.columns))
        lat_col = lat_col or auto_lat
        lon_col = lon_col or auto_lon

    if lat_col is None or lon_col is None:
        raise ValueError(
            "Could not detect latitude/longitude columns. Please pass --lat-col and --lon-col explicitly."
        )

    # Build GeoDataFrame of points
    # Coerce to numeric and drop invalid rows
    df["_lat_numeric"] = pd.to_numeric(df[lat_col], errors="coerce")
    df["_lon_numeric"] = pd.to_numeric(df[lon_col], errors="coerce")
    valid = df[df["_lat_numeric"].notna() & df["_lon_numeric"].notna()].copy()

    if valid.empty:
        raise ValueError("No valid rows with numeric coordinates after parsing lat/lon columns.")

    result = df.copy()

    if HAS_GPD:
        points = gpd.GeoDataFrame(
            valid.drop(columns=[]),
            geometry=[Point(xy) for xy in zip(valid["_lon_numeric"], valid["_lat_numeric"])],
            crs=f"EPSG:{args.epsg}"
        )

        regions = gpd.read_file(args.geojson)
        if regions.crs is None:
            regions = regions.set_crs("EPSG:4326")
        if str(regions.crs).lower() != f"epsg:{args.epsg}".lower():
            regions = regions.to_crs(points.crs)

        region_prop, output_col = pick_region_property_gdf(regions)
        regions_for_join = regions[[region_prop, "geometry"]].copy()

        joined = gpd.sjoin(points, regions_for_join, how="left", predicate="within")
        missing_mask = joined[region_prop].isna()
        if missing_mask.any():
            boundary_hits = gpd.sjoin(points[missing_mask], regions_for_join, how="left", predicate="intersects")
            joined.loc[missing_mask, region_prop] = boundary_hits[region_prop].values

        region_series = joined[region_prop]
        region_series.index = valid.index
        result["Region"] = region_series
    else:
        # Pure shapely path
        prepared_geoms, region_values, output_col = load_regions_geojson_shapely(args.geojson)
        assigned: Dict[int, Optional[str]] = {}
        for idx, (lon, lat) in valid[["_lon_numeric", "_lat_numeric"]].iterrows():
            pt = Point(float(lon), float(lat))
            assigned_val: Optional[str] = None
            # with ~20 regions, linear scan is fine
            for prep_geom, region_val in zip(prepared_geoms, region_values):
                if prep_geom.contains(pt) or prep_geom.intersects(pt):
                    assigned_val = region_val
                    break
            assigned[idx] = assigned_val
        # Map back
        region_col = pd.Series(assigned, name=output_col)
        result[output_col] = region_col

    # Clean temp columns
    result = result.drop(columns=["_lat_numeric", "_lon_numeric"])
    if original_index_name is None:
        result.index.name = None
    else:
        result.index.name = original_index_name

    # Output
    out_path = args.out
    if out_path is None:
        base, ext = os.path.splitext(args.excel)
        out_path = f"{base}_with_regions.xlsx"

    # Also write CSV alongside for convenience
    csv_out = os.path.splitext(out_path)[0] + ".csv"

    # Write
    result.to_excel(out_path, index=False)
    result.to_csv(csv_out, index=False, encoding="utf-8")

    print(f"Wrote: {out_path}")
    print(f"Wrote: {csv_out}")


if __name__ == "__main__":
    main()


