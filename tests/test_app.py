"""Pruebas de la ventana de configuración, sin escribir en el mouse real."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import os
import sys
import time
import unittest
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "open-inphic-driver"))

import catalog  # noqa: E402
import i18n  # noqa: E402

i18n.set_language("es", save=False)
from open_inphic.hid import (  # noqa: E402
    AdvanceSetting,
    DeviceError,
    DeviceState,
    Led,
    Settings,
)

_LOADER = importlib.machinery.SourceFileLoader("configure_mouse", str(ROOT / "configure-mouse"))
_SPEC = importlib.util.spec_from_loader("configure_mouse", _LOADER)
appmod = importlib.util.module_from_spec(_SPEC)
sys.modules["configure_mouse"] = appmod
_LOADER.exec_module(appmod)


def sample_state(**overrides) -> DeviceState:
    state = DeviceState(
        receiver_firmware=0x0902,
        online=True,
        battery=40,
        charging=False,
        firmware=0xEC02,
        settings=Settings(
            mode=0,
            levels=(0, 1, 2, 3),
            usb_rates=(3, 2, 1, 0),
            wireless_rates=(1, 0, 2, 3),
            led=Led(4, 0, 3, 2, 0),
            advance=AdvanceSetting(2, 1, 2, 1, 1, ripple_control=True),
        ),
        dpi_codes=bytes([1, 2, 3, 4, 5, 6, 0xFF, 0xFF]),
        dpi_table={1: 800, 2: 1600, 3: 2400, 4: 3200, 5: 4800, 6: 12800},
        connection="2.4g",
        mouse_fwid=0x00710139,
        receiver_fwid=0x01660004,
    )
    return replace(state, **overrides)


class FakeMouse:
    def __init__(self, state: DeviceState):
        self.state_value = state
        self.calls: list[tuple] = []

    def state(self) -> DeviceState:
        self.calls.append(("state",))
        return self.state_value

    def _record(self, name: str, *args, **kwargs) -> None:
        self.calls.append((name, args, kwargs))

    def set_dpi(self, dpi: int, slot: int) -> None:
        self._record("set_dpi", dpi, slot)

    def set_slot(self, slot: int, mode: int) -> None:
        self._record("set_slot", slot, mode)

    def disable_slot(self, slot: int) -> None:
        self._record("disable_slot", slot)

    def set_rate(self, hz: int, mode: int) -> None:
        self._record("set_rate", hz, mode)

    def set_usb_rate(self, hz: int, mode: int) -> None:
        self._record("set_usb_rate", hz, mode)

    def set_mode(self, mode: int) -> None:
        self._record("set_mode", mode)

    def set_led(self, **kwargs) -> None:
        self._record("set_led", **kwargs)

    def set_advance(self, **kwargs) -> None:
        self._record("set_advance", **kwargs)


def names(calls: list[tuple]) -> list[str]:
    return [call[0] for call in calls]


class AppCase(unittest.TestCase):
    def setUp(self) -> None:
        self.notices: list[tuple[str, str]] = []
        self.confirms: list[str] = []
        self.app = appmod.App(load=False)
        self.app._aviso = lambda text, title: self.notices.append((title, text))
        self.app._confirm = lambda text: self.confirms.append(text) or False
        self.addCleanup(self._close)

    def _close(self) -> None:
        self.app.window.destroy()
        while GLib.MainContext.default().pending():
            GLib.MainContext.default().iteration(False)

    def load(self, state: DeviceState | None = None) -> DeviceState:
        state = sample_state() if state is None else state
        self.app._show_state(state)
        return state

    def slot_row(self, slot: int):
        for row in self.app.slots.get_children():
            if row.slot == slot:
                return row
        self.fail(f"no está el nivel {slot}")

    def test_window_fits_and_uses_system_frame(self) -> None:
        minimum, _natural = self.app.window.get_preferred_size()
        self.app.window.resize(minimum.width, minimum.height)
        while GLib.MainContext.default().pending():
            GLib.MainContext.default().iteration(False)
        origin = self.app.save_button.translate_coordinates(self.app.window, 0, 0)
        self.assertIsNotNone(origin)
        _x, y = origin
        bottom = y + self.app.save_button.get_allocated_height()
        self.assertGreater(self.app.window.get_allocated_height(), bottom - 1)
        self.assertLess(minimum.height, 700)
        self.assertTrue(self.app.window.get_resizable())
        self.assertTrue(self.app.window.get_decorated())
        self.assertIsNone(self.app.window.get_titlebar())

    def test_save_button_is_the_only_action(self) -> None:
        labels = []

        def walk(widget) -> None:
            if isinstance(widget, Gtk.Button) and not isinstance(widget, Gtk.CheckButton):
                labels.append(widget.get_label())
            if isinstance(widget, Gtk.Container):
                for child in widget.get_children():
                    walk(child)

        walk(self.app.window)
        self.assertEqual([label for label in labels if label], ["Modelos", "Guardar"])

    def test_loaded_state_fills_every_control(self) -> None:
        self.load()
        self.assertEqual(self.app.window.get_title(), "INPHIC Mouse Linux Config")
        self.assertEqual(self.app.model_label.get_text(), "INPHIC YC-CYBER")
        self.assertEqual(self.app.connection.get_text(), "INPHIC YC-CYBER · 2.4G")
        self.assertIn("800 DPI", self.app.summary.get_text())
        self.assertIn("neón", self.app.summary.get_text())
        self.assertEqual(self.app.effect.get_active_text(), "Neón")
        self.assertEqual(self.app.brightness.get_active_text(), "Máximo")
        self.assertEqual(self.app.speed.get_active_text(), "Media")
        self.assertEqual(self.app.direction.get_active_text(), "Inversa")
        self.assertEqual(self.app.profile.get_active_text(), "Perfil 1")
        self.assertEqual(self.app.wireless_rate.get_active_text(), "250 Hz")
        self.assertEqual(self.app.usb_rate.get_active_text(), "1000 Hz")
        self.assertEqual(self.app.active_slot.get_active_text(), "Nivel 1 · 800 DPI")
        self.assertEqual(self.app.sleep.get_active_text(), "1 minuto")
        self.assertEqual(self.app.deep_sleep.get_active_text(), "10 minutos")
        self.assertEqual(self.app.lift.get_active_text(), "2 mm")
        self.assertTrue(self.app.flags["ripple_control"].get_active())
        self.assertFalse(self.app.flags["ultra_low_power"].get_active())
        self.assertFalse(self.app.dirty)
        labels = [row.get_child().get_text() for row in self.app.slots.get_children()]
        self.assertEqual(labels[0], "Nivel 1 · 800 DPI")
        self.assertEqual(labels[6], "Nivel 7 · Desactivado")
        self.assertEqual(self.app.dpi_value.get_active_text(), "800")

    def test_titles_are_headings_and_notes_are_sentences(self) -> None:
        headings = []

        def walk(widget) -> None:
            if isinstance(widget, Gtk.Label) and widget.get_use_markup() and "weight" in widget.get_label():
                headings.append(widget.get_text())
            if isinstance(widget, Gtk.Container):
                for child in widget.get_children():
                    walk(child)

        walk(self.app.window)
        for heading in ("Configurando", "INPHIC YC-CYBER", "Iluminación", "Efecto", "Niveles de DPI", "Perfil activo", "Reposo profundo"):
            self.assertIn(heading, headings)
        self.assertTrue(self.app.summary.get_text()[:1].isupper())
        self.assertTrue(self.app.summary.get_text().endswith("."))

    def test_light_changes_stay_in_the_draft(self) -> None:
        self.load()
        self.app.effect.set_active_id("6")
        self.app.brightness.set_active_id("1")
        self.app.speed.set_active_id("0")
        self.app.direction.set_active_id("1")
        self.app._capture()
        self.assertEqual(self.app.draft.effect, 6)
        self.assertEqual(self.app.draft.brightness, 1)
        self.assertEqual(self.app.draft.speed, 0)
        self.assertEqual(self.app.draft.direction, 1)
        self.assertTrue(self.app.dirty)
        self.assertEqual(self.app.status.get_text(), "Hay cambios sin guardar.")

    def test_profile_edits_are_kept_when_switching(self) -> None:
        self.load()
        self.app.wireless_rate.set_active_id("1000")
        self.app.usb_rate.set_active_id("125")
        self.app.active_slot.set_active_id("3")
        self.app.profile.set_active_id("3")
        self.assertEqual(self.app.wireless_rate.get_active_text(), "500 Hz")
        self.assertEqual(self.app.usb_rate.get_active_text(), "250 Hz")
        self.assertEqual(self.app.active_slot.get_active_text(), "Nivel 3 · 2400 DPI")
        self.app.profile.set_active_id("1")
        self.assertEqual(self.app.wireless_rate.get_active_text(), "1000 Hz")
        self.assertEqual(self.app.usb_rate.get_active_text(), "125 Hz")
        self.assertEqual(self.app.draft.wireless, [1000, 125, 500, 1000])
        self.assertEqual(self.app.draft.usb, [125, 500, 250, 125])
        self.assertEqual(self.app.draft.active_slots[0], 3)
        self.assertEqual(self.app.draft.active_profile, 0)

    def test_selecting_another_dpi_level_is_what_save_activates(self) -> None:
        self.load()
        self.app.slots.select_row(self.slot_row(3))
        self.assertEqual(self.app.draft.active_slots[0], 3)
        self.assertEqual(self.app.active_slot.get_active_id(), "3")
        self.assertTrue(self.app.dirty)
        self.app._capture()
        mouse = FakeMouse(sample_state())
        self.app._apply(mouse)
        self.assertIn(("set_slot", (3, 0), {}), mouse.calls)

    def test_disabling_a_dpi_slot_updates_the_active_choice(self) -> None:
        self.load()
        self.app.slots.select_row(self.slot_row(1))
        self.app.dpi_value.set_active_id("off")
        self.assertIsNone(self.app.draft.slot_dpi[0])
        self.assertEqual(self.slot_row(1).get_child().get_text(), "Nivel 1 · Desactivado")
        self.assertNotEqual(self.app.active_slot.get_active_id(), "1")
        self.app._capture()
        self.assertIsNone(self.app._validate())

    def test_validation_rejects_a_profile_without_dpi(self) -> None:
        self.load()
        self.app.draft.slot_dpi = [None] * 8
        self.assertEqual(self.app._validate(), "Deja al menos un nivel de DPI activado.")
        self.app.draft.slot_dpi[1] = 1600
        self.app.draft.active_slots = [2, 2, 1, 2]
        self.assertIn("perfil 3", self.app._validate())

    def test_sleep_and_options_are_captured(self) -> None:
        self.load()
        self.app.sleep.set_active_id("0")
        self.app.deep_sleep.set_active_id("6")
        self.app.lift.set_active_id("3")
        self.app.bt_sleep.set_active_id("7")
        self.app.bt_deep.set_active_id("4")
        self.app.flags["move_wake_up"].set_active(True)
        self.app.flags["line_correct"].set_active(True)
        self.app._capture()
        self.assertEqual(self.app.draft.sleep, 0)
        self.assertEqual(self.app.draft.deep, 6)
        self.assertEqual(self.app.draft.lift, 3)
        self.assertEqual(self.app.draft.bt_sleep, 7)
        self.assertEqual(self.app.draft.bt_deep, 4)
        self.assertTrue(self.app.draft.flags["move_wake_up"])
        self.assertTrue(self.app.draft.flags["line_correct"])
        self.assertTrue(self.app.draft.flags["ripple_control"])

    def test_apply_writes_the_whole_configuration_in_order(self) -> None:
        self.load()
        self.app.effect.set_active_id("3")
        self.app.slots.select_row(self.slot_row(2))
        self.app.dpi_value.set_active_id("3200")
        self.app.profile.set_active_id("2")
        self.app.wireless_rate.set_active_id("1000")
        self.app._capture()
        mouse = FakeMouse(sample_state())
        result = self.app._apply(mouse)
        self.assertIs(result, mouse.state_value)
        called = names(mouse.calls)
        self.assertEqual(called[0], "state")
        self.assertEqual(called[-1], "state")
        self.assertIn(("set_dpi", (3200, 2), {}), mouse.calls)
        self.assertEqual(called.count("set_slot"), 4)
        self.assertEqual(called.count("set_rate"), 4)
        self.assertEqual(called.count("set_usb_rate"), 4)
        self.assertLess(called.index("set_dpi"), called.index("set_slot"))
        self.assertLess(called.index("set_slot"), called.index("disable_slot"))
        self.assertLess(called.index("disable_slot"), called.index("set_rate"))
        self.assertLess(called.index("set_usb_rate"), called.index("set_mode"))
        self.assertLess(called.index("set_mode"), called.index("set_led"))
        self.assertLess(called.index("set_led"), called.index("set_advance"))
        led = next(call for call in mouse.calls if call[0] == "set_led")
        self.assertEqual(led[2]["mode"], 3)
        advance = next(call for call in mouse.calls if call[0] == "set_advance")
        self.assertEqual(advance[2]["wireless_sleep"], 2)
        mode = next(call for call in mouse.calls if call[0] == "set_mode")
        self.assertEqual(mode[1], (1,))

    def test_apply_does_not_write_when_the_mouse_is_offline(self) -> None:
        self.load()
        mouse = FakeMouse(sample_state(online=False, settings=None))
        with self.assertRaises(appmod.ConnectionProblem):
            self.app._apply(mouse)
        self.assertEqual(names(mouse.calls), ["state"])

    def test_save_without_a_reading_warns_and_does_not_connect(self) -> None:
        self.app._save_all()
        self.assertEqual(self.notices[0][0], "Sin conexión")
        self.assertIn("no se leyó", self.notices[0][1])

    def test_save_reports_a_connection_failure(self) -> None:
        self.load()
        self.app.effect.set_active_id("2")

        @contextmanager
        def broken():
            raise DeviceError("未找到 2.4G 设备")
            yield  # pragma: no cover

        previous = appmod.connect
        appmod.connect = broken
        try:
            self.app._save_all()
            self.pump(lambda: self.notices)
        finally:
            appmod.connect = previous
        self.assertEqual(self.notices[-1][0], "Sin conexión")
        self.assertIn("No encuentro el mouse", self.notices[-1][1])
        self.assertEqual(self.app.connection.get_text(), "Sin conexión")
        self.assertFalse(self.app.busy)

    def test_save_confirms_and_reloads_the_result(self) -> None:
        self.load()
        self.app.effect.set_active_id("8")
        mouse = FakeMouse(sample_state())

        @contextmanager
        def connected():
            yield mouse

        previous = appmod.connect
        appmod.connect = connected
        try:
            self.app._save_all()
            self.pump(lambda: not self.app.busy and "guardada" in self.app.status.get_text())
        finally:
            appmod.connect = previous
        self.assertIn("set_led", names(mouse.calls))
        self.assertEqual(self.app.status.get_text(), "Configuración guardada. El mouse la confirmó.")
        self.assertFalse(self.app.dirty)
        self.assertEqual(self.notices, [])

    def test_low_power_needs_confirmation(self) -> None:
        self.load()
        self.app.flags["ultra_low_power"].set_active(True)
        self.app._save_all()
        self.assertTrue(any("125 Hz" in text for text in self.confirms))
        self.assertFalse(self.app.busy)

    def test_reload_can_keep_unsaved_changes(self) -> None:
        self.load()
        self.app.effect.set_active_id("5")
        self.app.reload(confirm=True)
        self.assertTrue(self.confirms)
        self.assertEqual(self.app.effect.get_active_id(), "5")
        self.assertFalse(self.app.busy)

    def test_catalog_offers_the_cyber_profile_and_other_models(self) -> None:
        models = catalog.load_models()
        cyber = catalog.model_by_fwid(0x00710139)
        self.assertEqual(cyber.name, "INPHIC YC-CYBER")
        self.assertTrue(cyber.contributed)
        self.assertIn("Neón", dict(cyber.effects).values())
        self.assertGreater(len(models), 1)
        self.assertTrue(cyber.matches("cyber"))
        self.assertTrue(cyber.matches("赛博"))

    def test_chooser_warns_before_leaving_the_menu(self) -> None:
        chosen = []
        notices = []

        def probe():
            return sample_state()

        chooser = appmod.Chooser(
            catalog.load_models(),
            lambda model: chosen.append(model.fwid),
            probe=probe,
        )
        self.addCleanup(chooser.window.destroy)
        chooser._aviso = lambda text: notices.append(text)
        for row in chooser.list.get_children():
            if row.model.fwid == 0x00710107:
                chooser.list.select_row(row)
                break
        chooser._choose()
        for _ in range(50):
            if notices:
                break
            time.sleep(0.02)
            while Gtk.events_pending():
                Gtk.main_iteration_do(False)
        self.assertIn("元创.赛博", notices[0])
        self.assertIn("A9", notices[0])
        self.assertEqual(chosen, [])
        self.assertTrue(chooser.window.get_visible())

    def test_chooser_filters_models(self) -> None:
        chosen = []
        chooser = appmod.Chooser(catalog.load_models(), chosen.append)
        self.addCleanup(chooser.window.destroy)
        chooser.search.set_text("yc-cyber")
        visible = [row.model.name for row in chooser.list.get_children()]
        self.assertEqual(visible, ["INPHIC YC-CYBER"])
        chooser._choose()
        self.assertEqual(chosen[0].fwid, 0x00710139)

    def test_connected_mouse_must_match_the_chosen_model(self) -> None:
        self.app.model = catalog.model_by_fwid(0x00710107)
        self.load()
        self.assertEqual(self.app.model_label.get_text(), "A9")
        self.assertIn("元创.赛博", self.app.connection.get_text())
        self.assertIn("A9", self.app.connection.get_text())
        self.assertEqual(self.notices[-1][0], "INPHIC Mouse Linux Config")
        self.assertIn("元创.赛博", self.notices[-1][1])

    def test_every_language_translates_the_same_labels(self) -> None:
        import string
        base = i18n.STRINGS["en"]
        fields = string.Formatter().parse
        for code, table in i18n.STRINGS.items():
            self.assertEqual(set(table), set(base), code)
            for key, text in table.items():
                expected = [item[1] for item in fields(base[key]) if item[1]]
                found = [item[1] for item in fields(text) if item[1]]
                self.assertEqual(found, expected, f"{code}.{key}")
        names = [name for _code, name in i18n.choices()]
        for name in ("Português", "简体中文", "廣東話", "日本語"):
            self.assertIn(name, names)

    def test_english_labels(self) -> None:
        i18n.set_language("en", save=False)
        self.addCleanup(lambda: i18n.set_language("es", save=False))
        window = appmod.App(load=False)
        self.addCleanup(window.window.destroy)
        window._show_state(sample_state())
        self.assertEqual(window.save_button.get_label(), "Save")
        self.assertEqual(window.effect.get_active_text(), "Neon")
        self.assertEqual(window.profile.get_active_text(), "Profile 1")
        self.assertIn("Battery at", window.summary.get_text())
        labels = []

        def walk(widget) -> None:
            if isinstance(widget, Gtk.Button) and widget.get_label():
                labels.append(widget.get_label())
            if isinstance(widget, Gtk.Container):
                for child in widget.get_children():
                    walk(child)

        walk(window.window)
        self.assertIn("Models", labels)
        self.assertIn("Save", labels)

    def test_error_messages_are_in_spanish(self) -> None:
        cases = [
            DeviceError("未找到"),
            DeviceError("已识别配置接口，但当前用户无权访问。"),
            DeviceError("鼠标离线，请移动或轻按鼠标唤醒。"),
            DeviceError("设备的 DPI 表没有 900 DPI。"),
            DeviceError("写入失败，已确认原值。"),
            PermissionError("denied"),
            appmod.ConnectionProblem("El mouse no responde."),
        ]
        for exc in cases:
            message = appmod.explain(exc)
            self.assertNotIn("未", message)
            self.assertTrue(message[0].isupper() or message[0] == "E")
        self.assertTrue(appmod.connection_failure(DeviceError("未找到")))
        self.assertFalse(appmod.connection_failure(DeviceError("DPI 表没有")))

    def pump(self, done, seconds: float = 3) -> None:
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            while GLib.MainContext.default().pending():
                GLib.MainContext.default().iteration(False)
            if done():
                return
            time.sleep(0.01)
        self.fail("la operación no terminó")


@unittest.skipUnless(os.environ.get("INPHIC_HARDWARE") == "1", "use run-tests --hardware for the real mouse")
class HardwareCase(unittest.TestCase):
    def test_mouse_answers_and_accepts_the_same_configuration(self) -> None:
        window = appmod.App(load=False)
        self.addCleanup(window.window.destroy)
        try:
            with appmod.connect() as mouse:
                state = appmod.read_online(mouse)
                window._show_state(state)
                window._capture()
                written = window._apply(mouse)
        except (DeviceError, appmod.ConnectionProblem) as exc:
            self.fail(appmod.explain(exc))
        self.assertEqual(written.mouse_fwid, 0x00710139)
        self.assertEqual(written.settings.led, state.settings.led)
        self.assertEqual(written.settings.levels, state.settings.levels)
        self.assertEqual(written.settings.wireless_rates, state.settings.wireless_rates)
        self.assertEqual(written.settings.usb_rates, state.settings.usb_rates)
        self.assertEqual(written.dpi_codes, state.dpi_codes)
        self.assertEqual(written.settings.advance, state.settings.advance)


if __name__ == "__main__":
    unittest.main(verbosity=2)
