# openFDA root_cause_description (43 sınıf) → 6 üst kategori. None = eğitimden çıkarılır.
# Eşleme Docs/Internal/02_Data.md §4'te onaylandı (2026-11-29).

MANUFACTURING = "Manufacturing Process"
DESIGN = "Design"
SUPPLIER = "Supplier/Material"
PACKAGING = "Packaging/Storage"
SOFTWARE = "Software"
LABELING = "Labeling"

CATEGORIES = [MANUFACTURING, DESIGN, SUPPLIER, PACKAGING, SOFTWARE, LABELING]

ROOT_CAUSE_MAP = {
    "Process control": MANUFACTURING,
    "Process design": MANUFACTURING,
    "Process change control": MANUFACTURING,
    "Employee error": MANUFACTURING,
    "Equipment maintenance": MANUFACTURING,
    "Environmental control": MANUFACTURING,
    "Manufacturing material removal": MANUFACTURING,
    "Reprocessing Controls": MANUFACTURING,
    "Finished device change control": MANUFACTURING,
    "Device Design": DESIGN,
    "Component design/selection": DESIGN,
    "Nonconforming Material/Component": SUPPLIER,
    "Material/Component Contamination": SUPPLIER,
    "Component change control": SUPPLIER,
    "Mixed-up of materials/components": SUPPLIER,
    "Vendor change control": SUPPLIER,
    "Release of Material/Component prior to receiving test results": SUPPLIER,
    "Counterfeit": SUPPLIER,
    "Packaging": PACKAGING,
    "Packaging process control": PACKAGING,
    "Package design/selection": PACKAGING,
    "Packaging change control": PACKAGING,
    "Storage": PACKAGING,
    "Software design": SOFTWARE,
    "Software Design Change": SOFTWARE,
    "Software change control": SOFTWARE,
    "Software Manufacturing/Software Deployment": SOFTWARE,
    "Software design (manufacturing process)": SOFTWARE,
    "Software in the Use Environment": SOFTWARE,
    "Error in labeling": LABELING,
    "Labeling design": LABELING,
    "Labeling Change Control": LABELING,
    "Labeling mix-ups": LABELING,
    "Labeling False and Misleading": LABELING,
    "Incorrect or no expiration date": LABELING,
    # Belirsiz, idari veya üretim dışı: kök neden bilgisi taşımıyor
    "Other": None,
    "Under Investigation by firm": None,
    "Unknown/Undetermined by firm": None,
    "Pending": None,
    "No Marketing Application": None,
    "PMA": None,
    "Radiation Control for Health and Safety Act": None,
    "Use error": None,
}


def map_root_cause(raw):
    """Ham FDA sınıfını üst kategoriye çevirir; bilinmeyen sınıfta hata verir ki yeni FDA sınıfı sessizce kaybolmasın."""
    if raw is None or not str(raw).strip():
        return None
    raw = str(raw).strip()
    if raw not in ROOT_CAUSE_MAP:
        raise KeyError(f"Eşlenmemiş root_cause_description: {raw!r}")
    return ROOT_CAUSE_MAP[raw]
