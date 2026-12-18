from dataclasses import dataclass, field
from pathlib import Path
import pandas as pd


@dataclass
class DatasetState:
    file_path: Path | None = None
    df: pd.DataFrame | None = None
    error: str | None = None
    summary_rows: list[dict] = field(default_factory=list)

    def load_csv(self, path_str: str) -> bool:
        self.error = None
        path = Path(path_str)

        if not path.exists() or not path.is_file():
            self.error = "The selected file could not be found."
            return False

        if path.suffix.lower() != ".csv":
            self.error = f"Unsupported file type '{path.suffix}'. Please select a .csv file."
            return False

        try:
            df = pd.read_csv(path)
        except pd.errors.EmptyDataError:
            self.error = "The CSV file is empty and contains no columns or rows."
            return False
        except pd.errors.ParserError as exc:
            self.error = f"Could not parse CSV formatting: {exc}"
            return False
        except UnicodeDecodeError:
            try:
                df = pd.read_csv(path, encoding="latin-1")
            except Exception as exc:
                self.error = f"Unable to read file encoding: {exc}"
                return False
        except Exception as exc:
            self.error = f"Unexpected error while reading file: {exc}"
            return False

        if df.empty or len(df.columns) == 0:
            self.error = "The CSV loaded with no rows or no columns."
            return False

        df = df.copy()
        df.columns = [str(c) for c in df.columns]
        self._try_parse_dates(df)

        self.file_path = path
        self.df = df
        self.summary_rows = self._build_summary(df)
        return True

    def _try_parse_dates(self, df: pd.DataFrame) -> None:
        for col in df.columns:
            if pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_string_dtype(df[col]):
                non_null = df[col].dropna()
                if non_null.empty:
                    continue
                sample = non_null.astype(str).head(25)
                has_date_hint = sample.str.contains(r"[-/]|:\d{2}", regex=True).mean() > 0.6
                if has_date_hint:
                    parsed = pd.to_datetime(df[col], errors="coerce")
                    if parsed.notna().sum() >= max(2, int(0.8 * len(non_null))):
                        df[col] = parsed

    def refresh_summary(self) -> None:
        if self.df is not None:
            self.summary_rows = self._build_summary(self.df)

    def _build_summary(self, df: pd.DataFrame) -> list[dict]:
        rows = []
        total_rows = len(df)
        for col in df.columns:
            series = df[col]
            missing = int(series.isna().sum())
            pct = (missing / total_rows * 100) if total_rows else 0.0
            inferred = self.infer_column_role(series)
            rows.append({
                "column": str(col),
                "dtype": str(series.dtype),
                "inferred": inferred,
                "missing": missing,
                "missing_pct": f"{pct:.1f}%",
                "unique": int(series.nunique(dropna=True)),
            })
        return rows

    @staticmethod
    def infer_column_role(series: pd.Series) -> str:
        if pd.api.types.is_numeric_dtype(series):
            return "Numeric"
        if pd.api.types.is_datetime64_any_dtype(series):
            return "Datetime"
        return "Categorical / Text"

    @staticmethod
    def is_likely_id(series: pd.Series) -> bool:
        name = str(series.name).strip().lower()
        id_tokens = {"id", "uuid", "guid", "code", "student_id", "user_id", "record_id"}
        if name in id_tokens or name.endswith("_id") or name.startswith("id_"):
            return True
        non_null = series.dropna()
        if len(non_null) >= 10 and non_null.nunique() == len(non_null):
            if not pd.api.types.is_numeric_dtype(series):
                return True
        return False