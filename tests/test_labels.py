import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.labels import CATEGORIES, ROOT_CAUSE_MAP, map_root_cause

assert len(ROOT_CAUSE_MAP) == 43
assert set(v for v in ROOT_CAUSE_MAP.values() if v) == set(CATEGORIES)
assert map_root_cause("Vendor change control") == "Supplier/Material"
assert map_root_cause(" Software design ") == "Software"
assert map_root_cause("Other") is None
assert map_root_cause("") is None and map_root_cause(None) is None
try:
    map_root_cause("Brand new FDA class")
    raise AssertionError("bilinmeyen sınıf hata vermeli")
except KeyError:
    pass
print("test_labels OK")
