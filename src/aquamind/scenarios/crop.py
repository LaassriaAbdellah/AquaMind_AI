"""V08-03: FAO-56 crop water need from stated hypotheses. Not a recommendation."""

from datetime import date
import math


def _value(value, label, low, high, strict_low=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label} : nombre fini attendu")
    if value > high or value < low or (strict_low and value == low):
        raise ValueError(f"{label} : hors de l'intervalle autorisé ({low:g} à {high:g})")
    return float(value)


def crop_water_need(*, period_start, period_end, et0_mm, kc, effective_rain_mm, area_ha,
                    efficiency):
    """ETc = Kc x ET0 ; net = max(0, ETc - Peff) ; gross m3 = net x ha x 10 / efficiency."""
    if not (isinstance(period_start, date) and isinstance(period_end, date)):
        raise ValueError("Période : deux dates attendues")
    if period_end < period_start:
        raise ValueError("La fin de période précède son début")
    et0 = _value(et0_mm, "ET0 (mm sur la période)", 0, 5000)
    coefficient = _value(kc, "Kc", 0, 2)
    rain = _value(effective_rain_mm, "Pluie efficace (mm)", 0, 5000)
    area = _value(area_ha, "Surface (ha)", 0, 1e7)
    eta = _value(efficiency, "Efficacité", 0, 1, strict_low=True)
    etc = coefficient * et0
    net = max(0.0, etc - rain)
    return {"kind": "estimate_from_hypotheses", "period_start": period_start.isoformat(),
            "period_end": period_end.isoformat(), "et0_mm": et0, "kc": coefficient,
            "effective_rain_mm": rain, "area_ha": area, "efficiency": eta,
            "etc_mm": etc, "net_need_mm": net, "gross_volume_m3": net * area * 10 / eta}
