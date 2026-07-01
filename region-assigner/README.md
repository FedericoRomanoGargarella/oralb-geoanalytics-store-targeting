## Region Assigner

Assigns Italian regions to point rows in an Excel file using a regions GeoJSON.

### Prerequisites
- Python 3.10+
- Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Note: GeoPandas is optional. If not installed, the script uses Shapely and still works.

### Input data expectations
- Your Excel must contain latitude and longitude in degrees (WGS84 / EPSG:4326).
- Auto-detection looks for columns named like "Latitude" and "Longitude".
  - If columns have different names, pass them explicitly with `--lat-col` and `--lon-col`.
  - If your coordinates are scaled/standardized (e.g., very small numbers around 0), unscale them first or tell the script the correct columns with real degree values.

### Usage
From the `Region Assigner` directory:

```bash
python assign_regions.py --excel "<input.xlsx>" --geojson "limits_IT_regions.geojson"
```

Options:
- `--sheet <name>`: Sheet name (default: first sheet)
- `--lat-col <col>`: Latitude column name
- `--lon-col <col>`: Longitude column name
- `--epsg <code>`: EPSG of your input coordinates (default: 4326)
- `--out <path>`: Output Excel path (default: `<excel>_with_regions.xlsx`)

Outputs:
- An Excel file `<input>_with_regions.xlsx` with a new `Region` column
- A CSV file alongside: `<input>_with_regions.csv`

### Examples

```bash
# Auto-detect lat/lon
python assign_regions.py --excel "completedataafterprediction.xlsx" --geojson "limits_IT_regions.geojson"

# If auto-detect fails, specify columns explicitly
python assign_regions.py --excel "geoanalyticsinput.xlsx" --geojson "limits_IT_regions.geojson" --lat-col "Latitude" --lon-col "Longitude"

# Specify a sheet and a custom output path
python assign_regions.py --excel "geoanalyticsuse.xlsx" --sheet "default_1" --geojson "limits_IT_regions.geojson" --out "geoanalyticsuse_regions.xlsx"
```

### Troubleshooting
- Empty `Region` values:
  - Verify the script detected the correct lat/lon columns (use `--lat-col` and `--lon-col` if needed).
  - Ensure lat/lon are valid degrees within Italy (lat ~ 35–48, lon ~ 6–19).
  - Check for missing/invalid numbers in the coordinate columns.
  - Points exactly on boundaries may be assigned via a secondary intersects step; a few still might be `NaN` if coordinates are invalid.

### Files
- `assign_regions.py`: Main script
- `limits_IT_regions.geojson`: Italian regions boundaries
- `requirements.txt`: Minimal dependencies (pandas, shapely, openpyxl)


