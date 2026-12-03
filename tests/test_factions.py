import sqlite3
import unittest

from evesde.processors.factions_processor import FactionsProcessor


class FactionReferenceTests(unittest.TestCase):
    def test_import_and_upgrade_preserve_optional_references(self):
        processor = FactionsProcessor.__new__(FactionsProcessor)
        processor.factions_data = {
            500001: {"name": {"en": "Caldari State"}, "corporationID": 1000035, "solarSystemID": 30000145},
            500021: {"name": {"en": "Unknown"}, "solarSystemID": 30005286},
            500099: {"name": {"en": "Missing references"}},
        }
        for legacy in ((), ("corporation_id",), ("solar_system_id",),
                       ("corporation_id", "solar_system_id")):
            with self.subTest(legacy=legacy):
                db = sqlite3.connect(":memory:")
                self.addCleanup(db.close)
                cursor = db.cursor()
                processor.create_factions_table(cursor)
                for column in legacy:
                    cursor.execute(f"ALTER TABLE factions DROP COLUMN {column}")
                for _ in range(2):
                    processor.create_factions_table(cursor)
                    processor.process_factions_to_db(cursor)
                    self.assertEqual(
                        cursor.execute(
                            "SELECT id, en_name, corporation_id, solar_system_id FROM factions ORDER BY id"
                        ).fetchall(),
                        [(500001, "Caldari State", 1000035, 30000145),
                         (500021, "Unknown", None, 30005286),
                         (500099, "Missing references", None, None)],
                    )
