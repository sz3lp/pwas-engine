"""
High-Performance Indexed SQLite Chemical Compliance Database.
Supports sub-millisecond CAS lookup, statutory verification, and cross-jurisdictional rule checks.
"""

import os
import re
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "chemicals.db"
CAS_REGEX = re.compile(r"^\s*([0-9]{2,7})-([0-9]{2})-([0-9])\s*$")


def validate_cas_checksum(cas: str) -> bool:
    """
    Validate CAS Registry Number check-digit algorithm.
    R-C-D where D is check digit: sum(i * d_i from right to left) % 10 == D.
    """
    m = CAS_REGEX.match(cas)
    if not m:
        return False
    digits = m.group(1) + m.group(2)
    check_digit = int(m.group(3))
    
    total = 0
    weight = 1
    for ch in reversed(digits):
        total += int(ch) * weight
        weight += 1
    return (total % 10) == check_digit


def normalize_cas(cas: str) -> Optional[str]:
    """Normalize and validate a CAS number string."""
    if not cas or not isinstance(cas, str):
        return None
    cleaned = cas.strip()
    m = CAS_REGEX.match(cleaned)
    if not m:
        return None
    norm = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    return norm


class ChemicalDatabase:
    """Thread-safe SQLite Chemical Database wrapper with in-memory caching."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path) if db_path else DEFAULT_DB_PATH
        self._conn = None

    def get_connection(self) -> sqlite3.Connection:
        if self._conn is None:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            conn.row_factory = sqlite3.Row
            # Fast pragmas
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("PRAGMA synchronous = NORMAL;")
            conn.execute("PRAGMA cache_size = -32000;")  # 32MB cache
            self._conn = conn
        return self._conn

    def close(self):
        if self._conn:
            self._conn.close()
            self._conn = None

    def init_schema(self):
        """Initialize chemical database tables and indexes."""
        conn = self.get_connection()
        with conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS chemicals (
                    cas_number TEXT PRIMARY KEY,
                    chemical_name TEXT NOT NULL,
                    synonyms TEXT,
                    formula TEXT,
                    is_pfas INTEGER DEFAULT 0,
                    in_tsca INTEGER DEFAULT 0,
                    in_wa INTEGER DEFAULT 0,
                    in_mn INTEGER DEFAULT 0,
                    in_ca INTEGER DEFAULT 0,
                    in_eu INTEGER DEFAULT 0,
                    statutory_citation_tsca TEXT,
                    statutory_citation_wa TEXT,
                    statutory_citation_mn TEXT,
                    statutory_citation_ca TEXT,
                    statutory_citation_eu TEXT,
                    restriction_type TEXT,
                    hazard_classification TEXT,
                    scope_notes TEXT
                );

                CREATE TABLE IF NOT EXISTS synonyms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cas_number TEXT NOT NULL,
                    synonym_norm TEXT NOT NULL,
                    synonym_display TEXT NOT NULL,
                    FOREIGN KEY (cas_number) REFERENCES chemicals (cas_number) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_chemicals_cas ON chemicals(cas_number);
                CREATE INDEX IF NOT EXISTS idx_chemicals_pfas ON chemicals(is_pfas);
                CREATE INDEX IF NOT EXISTS idx_chemicals_tsca ON chemicals(in_tsca);
                CREATE INDEX IF NOT EXISTS idx_chemicals_wa ON chemicals(in_wa);
                CREATE INDEX IF NOT EXISTS idx_chemicals_mn ON chemicals(in_mn);
                CREATE INDEX IF NOT EXISTS idx_chemicals_ca ON chemicals(in_ca);
                CREATE INDEX IF NOT EXISTS idx_chemicals_eu ON chemicals(in_eu);
                CREATE INDEX IF NOT EXISTS idx_synonyms_norm ON synonyms(synonym_norm);
                CREATE INDEX IF NOT EXISTS idx_synonyms_cas ON synonyms(cas_number);
            """)

    def lookup_cas(self, cas: str) -> Optional[Dict[str, Any]]:
        """Sub-millisecond lookup by exact CAS number."""
        norm = normalize_cas(cas)
        if not norm:
            return None
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM chemicals WHERE cas_number = ?", (norm,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

    def lookup_synonym(self, name: str) -> List[Dict[str, Any]]:
        """Lookup chemicals by trade name or synonym."""
        if not name or not isinstance(name, str):
            return []
        norm_name = name.strip().lower()
        if not norm_name:
            return []
        conn = self.get_connection()
        cursor = conn.cursor()
        # First try exact match
        cursor.execute("""
            SELECT c.* FROM chemicals c
            JOIN synonyms s ON c.cas_number = s.cas_number
            WHERE s.synonym_norm = ?
            LIMIT 10
        """, (norm_name,))
        rows = cursor.fetchall()
        if rows:
            return [dict(r) for r in rows]
        # Fallback to contains match
        cursor.execute("""
            SELECT DISTINCT c.* FROM chemicals c
            JOIN synonyms s ON c.cas_number = s.cas_number
            WHERE s.synonym_norm LIKE ?
            LIMIT 10
        """, (f"%{norm_name}%",))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]

    def search(self, query: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Search chemicals by CAS number, chemical name, or synonym substring."""
        if not query or not isinstance(query, str):
            return []
        q = query.strip()
        conn = self.get_connection()
        cursor = conn.cursor()

        # If it looks like a CAS prefix or exact CAS
        if re.search(r"\d", q):
            cursor.execute("""
                SELECT * FROM chemicals
                WHERE cas_number LIKE ?
                ORDER BY cas_number ASC
                LIMIT ?
            """, (f"%{q}%", limit))
            results = [dict(r) for r in cursor.fetchall()]
            if results:
                return results

        # Otherwise search by name or synonym
        cursor.execute("""
            SELECT DISTINCT c.* FROM chemicals c
            LEFT JOIN synonyms s ON c.cas_number = s.cas_number
            WHERE c.chemical_name LIKE ? OR s.synonym_norm LIKE ?
            LIMIT ?
        """, (f"%{q}%", f"%{q.lower()}%", limit))
        return [dict(r) for r in cursor.fetchall()]

    def get_stats(self) -> Dict[str, Any]:
        """Return total counts and jurisdiction breakdowns."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                COUNT(*) as total_chemicals,
                SUM(is_pfas) as total_pfas,
                SUM(in_tsca) as tsca_count,
                SUM(in_wa) as wa_count,
                SUM(in_mn) as mn_count,
                SUM(in_ca) as ca_count,
                SUM(in_eu) as eu_count
            FROM chemicals
        """)
        row = cursor.fetchone()
        if not row:
            return {
                "total_chemicals": 0, "total_pfas": 0,
                "tsca_count": 0, "wa_count": 0, "mn_count": 0, "ca_count": 0, "eu_count": 0
            }
        return {
            "total_chemicals": row["total_chemicals"] or 0,
            "total_pfas": row["total_pfas"] or 0,
            "tsca_count": row["tsca_count"] or 0,
            "wa_count": row["wa_count"] or 0,
            "mn_count": row["mn_count"] or 0,
            "ca_count": row["ca_count"] or 0,
            "eu_count": row["eu_count"] or 0,
        }

    def benchmark_lookup_latency(self, iterations: int = 1000) -> float:
        """Measure average lookup latency in milliseconds."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT cas_number FROM chemicals LIMIT 50")
        sample_cases = [r["cas_number"] for r in cursor.fetchall()]
        if not sample_cases:
            return 0.0

        start = time.perf_counter()
        for i in range(iterations):
            cas = sample_cases[i % len(sample_cases)]
            cursor.execute("SELECT * FROM chemicals WHERE cas_number = ?", (cas,))
            _ = cursor.fetchone()
        duration = time.perf_counter() - start
        avg_ms = (duration / iterations) * 1000.0
        return avg_ms


# Global singleton instance
_default_db: Optional[ChemicalDatabase] = None


def get_chemical_db(db_path: Optional[Path] = None) -> ChemicalDatabase:
    """Get or create singleton chemical database instance."""
    global _default_db
    if db_path is not None:
        return ChemicalDatabase(db_path)
    if _default_db is None:
        _default_db = ChemicalDatabase()
    return _default_db
