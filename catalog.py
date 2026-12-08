"""Model catalog. Each file in models/ describes one mouse."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS_DIR = ROOT / "models"
sys.path.insert(0, str(ROOT / "open-inphic-driver"))

from open_inphic.hid import MODELS  # noqa: E402

DEFAULT_EFFECTS = (
    (1, "Apagado"),
    (2, "Parpadeo"),
    (3, "Respiración"),
    (4, "Neón"),
    (5, "Color fijo"),
    (6, "Arcoíris"),
    (7, "Carrera de luces"),
    (8, "Estrellas"),
)


@dataclass(frozen=True)
class MouseModel:
    fwid: int
    name: str
    vendor_name: str = ""
    effects: tuple[tuple[int, str], ...] = DEFAULT_EFFECTS
    contributed: bool = False

    @property
    def list_text(self) -> str:
        code = f"0x{self.fwid:08X}"
        if self.vendor_name and self.vendor_name.casefold() != self.name.casefold():
            return f"{self.name}\n{self.vendor_name} · {code}"
        return f"{self.name}\n{code}"

    def matches(self, query: str) -> bool:
        haystack = f"{self.name} {self.vendor_name} {self.fwid:08x} {self.fwid:x}".casefold()
        return query.casefold() in haystack


def _effects(raw) -> tuple[tuple[int, str], ...]:
    if not raw:
        return DEFAULT_EFFECTS
    return tuple((int(item["id"]), str(item["name"])) for item in raw)


def _from_json(path: Path) -> MouseModel:
    data = json.loads(path.read_text(encoding="utf-8"))
    fwid = int(str(data["fwid"]), 0)
    return MouseModel(
        fwid=fwid,
        name=str(data["name"]),
        vendor_name=str(data.get("vendor_name") or MODELS.get(fwid) or ""),
        effects=_effects(data.get("effects")),
        contributed=True,
    )


def load_models() -> list[MouseModel]:
    """Contributed files override the generic entry for the same identifier."""
    by_fwid: dict[int, MouseModel] = {}
    if MODELS_DIR.is_dir():
        for path in sorted(MODELS_DIR.glob("*.json")):
            model = _from_json(path)
            by_fwid[model.fwid] = model
    for fwid, name in MODELS.items():
        by_fwid.setdefault(fwid, MouseModel(fwid=fwid, name=name))
    return sorted(by_fwid.values(), key=lambda model: (not model.contributed, model.name.casefold()))


def model_by_fwid(fwid: int) -> MouseModel:
    for model in load_models():
        if model.fwid == fwid:
            return model
    return MouseModel(fwid=fwid, name=f"0x{fwid:08X}")
