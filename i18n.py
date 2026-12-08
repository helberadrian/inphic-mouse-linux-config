"""Interface languages. Spanish is the default until a choice is saved."""

from __future__ import annotations

import os
from pathlib import Path

LANGUAGES = (("es", "Español"), ("en", "English"))
_LANGUAGE = "es"
_CONFIG = Path.home() / ".config" / "inphic-mouse-linux" / "language"

STRINGS = {
    "es": {
        "configuring": "Configurando",
        "models": "Modelos",
        "refresh": "Volver a leer el mouse",
        "searching": "Buscando el mouse…",
        "connect_hint": "Conecta el mouse en 2.4G o por cable.",
        "lights_tab": "Luces",
        "dpi_tab": "DPI",
        "profiles_tab": "Perfiles",
        "sleep_tab": "Reposo",
        "open_hint": "Al abrir se lee la configuración. Guardar la envía completa.",
        "save": "Guardar",
        "lighting": "Iluminación",
        "lighting_note": "El frontal y la parte trasera usan el mismo efecto. Si el mouse se queda quieto, las luces se apagan al entrar en reposo.",
        "effect": "Efecto",
        "brightness": "Brillo",
        "speed": "Velocidad",
        "direction": "Dirección",
        "dpi_levels": "Niveles de DPI",
        "dpi_note": "Elige un nivel y su valor. Desactivado lo quita del botón de DPI.",
        "value": "Valor",
        "profiles_title": "Perfil y tasas",
        "profiles_note": "Hay cuatro perfiles. Cada uno recuerda su nivel de DPI y las dos tasas de informe.",
        "active_profile": "Perfil activo",
        "active_level": "Nivel activo",
        "rate_wireless": "Tasa 2.4G",
        "rate_usb": "Tasa por cable",
        "sleep": "Reposo",
        "sleep_note": "El primer tiempo apaga las luces. El segundo entra en reposo profundo.",
        "deep_sleep": "Reposo profundo",
        "lift": "Altura del sensor",
        "options": "Opciones",
        "bluetooth": "Bluetooth",
        "bluetooth_note": "Estos códigos solo se usan en Bluetooth. Se guardan desde 2.4G o el cable.",
        "profile": "Perfil {n}",
        "level_dpi": "Nivel {slot} · {dpi} DPI",
        "level_off": "Nivel {slot} · Desactivado",
        "off": "Desactivado",
        "seconds": "{n} segundos",
        "one_minute": "1 minuto",
        "minutes": "{n} minutos",
        "code": "Código {n}",
        "brightness_0": "Mínimo",
        "brightness_1": "Bajo",
        "brightness_2": "Medio",
        "brightness_3": "Máximo",
        "speed_0": "Muy lenta",
        "speed_1": "Lenta",
        "speed_2": "Media",
        "speed_3": "Rápida",
        "direction_0": "Inversa",
        "direction_1": "Directa",
        "flag_ultra_low_delay": "Reduce la latencia al trazar líneas.",
        "flag_ultra_low_power": "Ahorra batería y deja la tasa fija en 125 Hz.",
        "flag_ripple_control": "Suaviza el temblor a alta velocidad.",
        "flag_move_wake_up": "Despierta el mouse al moverlo.",
        "flag_line_correct": "Facilita trazar líneas rectas.",
        "effect_1": "Apagado",
        "effect_2": "Parpadeo",
        "effect_3": "Respiración",
        "effect_4": "Neón",
        "effect_5": "Color fijo",
        "effect_6": "Arcoíris",
        "effect_7": "Carrera de luces",
        "effect_8": "Estrellas",
        "effect_n": "Efecto {n}",
        "link_usb": "cable USB",
        "link_bluetooth": "Bluetooth",
        "discard_changes": "Hay cambios sin guardar. Si continúas, se van a descartar.",
        "checking": "Comprobando la conexión…",
        "not_read": "Todavía no se leyó la configuración. Despierta el mouse y pulsa actualizar.",
        "no_connection": "Sin conexión",
        "check_settings": "Revisa la configuración",
        "not_saved": "No se guardó",
        "low_power_confirm": "El ahorro de batería deja la tasa de informe fija en 125 Hz.",
        "saving": "Guardando la configuración…",
        "battery_unknown": "sin dato de batería",
        "battery_value": "{value}%",
        "battery_charging": "{value}% y está cargando",
        "dpi_missing": "sin",
        "summary": "Batería al {battery}. Firmware {version}. Perfil {profile}, {dpi} DPI, luz en {effect}, {wireless} Hz por 2.4G y {usb} Hz por cable.",
        "checked": "Conexión comprobada. Esta es la configuración actual.",
        "saved": "Configuración guardada. El mouse la confirmó.",
        "unsaved": "Hay cambios sin guardar.",
        "missing_choice": "Falta elegir {label}.",
        "need_one_dpi": "Deja al menos un nivel de DPI activado.",
        "profile_disabled_dpi": "El perfil {profile} usa un nivel de DPI desactivado.",
        "connected": "Conectado: {detected} · {link}. Elegiste {name}.",
        "model_link": "{name} · {link}",
        "mismatch_open": "El mouse conectado es {detected}. La pantalla está preparada para {name}.",
        "choose_model": "Elige el modelo",
        "choose_note": "Haz clic en un modelo para configurarlo. Otro modelo se agrega con un archivo nuevo en la carpeta models.",
        "search": "Buscar modelo",
        "choose_status": "Al elegirlo se comprueba que sea el mouse conectado.",
        "probing": "Comprobando el mouse conectado…",
        "chosen_status": "Conectado: {detected}. Elegiste {name}.",
        "mismatch": "El mouse conectado es {detected}. No es {name}.",
        "language": "Idioma",
        "err_permission": "Sin permiso para abrir el mouse. Desconecta el receptor y vuelve a conectarlo.",
        "err_missing": "No encuentro el mouse. Ponlo en 2.4G o conéctalo por cable, y muévelo si está dormido.",
        "err_asleep": "El mouse está dormido. Muévelo o haz clic, y pulsa actualizar.",
        "err_dpi": "Ese DPI no está en la tabla del sensor.",
        "err_disabled": "Ese nivel de DPI está desactivado. Asígnale un valor para volver a usarlo.",
        "err_write": "El mouse no confirmó el cambio y se recuperó el valor anterior. Muévelo e inténtalo otra vez.",
        "err_generic": "No se pudo completar la operación. {detail}",
        "err_neither": "No encuentro el mouse en 2.4G ni por cable.",
        "err_receiver": "El receptor está conectado, pero el mouse no responde. Muévelo o haz clic y pulsa actualizar.",
        "label_effect": "el efecto",
        "label_brightness": "el brillo",
        "label_speed": "la velocidad",
        "label_direction": "la dirección",
        "label_sleep": "el reposo",
        "label_deep": "el reposo profundo",
        "label_lift": "la altura del sensor",
        "label_bt_sleep": "el reposo de Bluetooth",
        "label_bt_deep": "el reposo profundo de Bluetooth",
    },
    "en": {
        "configuring": "Configuring",
        "models": "Models",
        "refresh": "Read the mouse again",
        "searching": "Looking for the mouse…",
        "connect_hint": "Connect the mouse in 2.4G mode or with the cable.",
        "lights_tab": "Lights",
        "dpi_tab": "DPI",
        "profiles_tab": "Profiles",
        "sleep_tab": "Sleep",
        "open_hint": "Opening reads the configuration. Save sends all of it.",
        "save": "Save",
        "lighting": "Lighting",
        "lighting_note": "The front and the rear share one effect. If the mouse stays still, the lights turn off when it sleeps.",
        "effect": "Effect",
        "brightness": "Brightness",
        "speed": "Speed",
        "direction": "Direction",
        "dpi_levels": "DPI levels",
        "dpi_note": "Pick a level and its value. Off removes it from the DPI button.",
        "value": "Value",
        "profiles_title": "Profile and rates",
        "profiles_note": "There are four profiles. Each one remembers its DPI level and both report rates.",
        "active_profile": "Active profile",
        "active_level": "Active level",
        "rate_wireless": "2.4G rate",
        "rate_usb": "Cable rate",
        "sleep": "Sleep",
        "sleep_note": "The first timer turns the lights off. The second one enters deep sleep.",
        "deep_sleep": "Deep sleep",
        "lift": "Sensor height",
        "options": "Options",
        "bluetooth": "Bluetooth",
        "bluetooth_note": "These codes are used only on Bluetooth. They are saved from 2.4G or the cable.",
        "profile": "Profile {n}",
        "level_dpi": "Level {slot} · {dpi} DPI",
        "level_off": "Level {slot} · Off",
        "off": "Off",
        "seconds": "{n} seconds",
        "one_minute": "1 minute",
        "minutes": "{n} minutes",
        "code": "Code {n}",
        "brightness_0": "Minimum",
        "brightness_1": "Low",
        "brightness_2": "Medium",
        "brightness_3": "Maximum",
        "speed_0": "Very slow",
        "speed_1": "Slow",
        "speed_2": "Medium",
        "speed_3": "Fast",
        "direction_0": "Reverse",
        "direction_1": "Forward",
        "flag_ultra_low_delay": "Reduces latency while drawing lines.",
        "flag_ultra_low_power": "Saves battery and locks the report rate at 125 Hz.",
        "flag_ripple_control": "Smooths jitter at high speed.",
        "flag_move_wake_up": "Wakes the mouse when it moves.",
        "flag_line_correct": "Makes it easier to draw straight lines.",
        "effect_1": "Off",
        "effect_2": "Blink",
        "effect_3": "Breathing",
        "effect_4": "Neon",
        "effect_5": "Steady color",
        "effect_6": "Rainbow",
        "effect_7": "Light chase",
        "effect_8": "Stars",
        "effect_n": "Effect {n}",
        "link_usb": "USB cable",
        "link_bluetooth": "Bluetooth",
        "discard_changes": "There are unsaved changes. If you continue, they will be discarded.",
        "checking": "Checking the connection…",
        "not_read": "The configuration has not been read yet. Wake the mouse and refresh.",
        "no_connection": "No connection",
        "check_settings": "Check the configuration",
        "not_saved": "Not saved",
        "low_power_confirm": "Battery saving locks the report rate at 125 Hz.",
        "saving": "Saving the configuration…",
        "battery_unknown": "no battery reading",
        "battery_value": "{value}%",
        "battery_charging": "{value}% and charging",
        "dpi_missing": "no",
        "summary": "Battery at {battery}. Firmware {version}. Profile {profile}, {dpi} DPI, light on {effect}, {wireless} Hz over 2.4G and {usb} Hz over USB.",
        "checked": "Connection checked. This is the current configuration.",
        "saved": "Configuration saved. The mouse confirmed it.",
        "unsaved": "There are unsaved changes.",
        "missing_choice": "Choose {label}.",
        "need_one_dpi": "Leave at least one DPI level enabled.",
        "profile_disabled_dpi": "Profile {profile} uses a disabled DPI level.",
        "connected": "Connected: {detected} · {link}. You chose {name}.",
        "model_link": "{name} · {link}",
        "mismatch_open": "The connected mouse is {detected}. This screen is prepared for {name}.",
        "choose_model": "Choose the model",
        "choose_note": "Click a model to configure it. Another model is added with a new file in the models folder.",
        "search": "Search models",
        "choose_status": "Choosing a model checks that it is the connected mouse.",
        "probing": "Checking the connected mouse…",
        "chosen_status": "Connected: {detected}. You chose {name}.",
        "mismatch": "The connected mouse is {detected}. It is not {name}.",
        "language": "Language",
        "err_permission": "No permission to open the mouse. Unplug the receiver and plug it back in.",
        "err_missing": "The mouse was not found. Set it to 2.4G or connect the cable, and move it if it is asleep.",
        "err_asleep": "The mouse is asleep. Move it or click, then refresh.",
        "err_dpi": "That DPI is not in the sensor table.",
        "err_disabled": "That DPI level is disabled. Assign a value to use it again.",
        "err_write": "The mouse did not confirm the change and the previous value was restored. Move it and try again.",
        "err_generic": "The operation could not be completed. {detail}",
        "err_neither": "The mouse was not found on 2.4G or USB.",
        "err_receiver": "The receiver is connected, but the mouse does not answer. Move it or click, then refresh.",
        "label_effect": "the effect",
        "label_brightness": "the brightness",
        "label_speed": "the speed",
        "label_direction": "the direction",
        "label_sleep": "sleep",
        "label_deep": "deep sleep",
        "label_lift": "the sensor height",
        "label_bt_sleep": "Bluetooth sleep",
        "label_bt_deep": "Bluetooth deep sleep",
    },
}


def language() -> str:
    return _LANGUAGE


def choices() -> tuple[tuple[str, str], ...]:
    return LANGUAGES


def load() -> None:
    global _LANGUAGE
    try:
        saved = _CONFIG.read_text(encoding="utf-8").strip()
    except OSError:
        saved = ""
    if saved in STRINGS:
        _LANGUAGE = saved
        return
    locale = os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or ""
    if locale.lower().startswith("en"):
        _LANGUAGE = "en"


def set_language(code: str, save: bool = True) -> None:
    global _LANGUAGE
    if code not in STRINGS:
        return
    _LANGUAGE = code
    if not save:
        return
    _CONFIG.parent.mkdir(parents=True, exist_ok=True)
    _CONFIG.write_text(code + "\n", encoding="utf-8")


def t(key: str, **values) -> str:
    text = STRINGS[_LANGUAGE].get(key) or STRINGS["en"].get(key) or key
    return text.format(**values) if values else text


def effect_name(mode: int) -> str:
    key = f"effect_{mode}"
    if key in STRINGS[_LANGUAGE]:
        return t(key)
    return t("effect_n", n=mode)


load()
