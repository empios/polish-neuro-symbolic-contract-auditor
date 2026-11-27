"""Deterministyczny kompilator ustawowy w logice trójwartościowej (Kleene K3).

Zamiast zgadywać brakujące fakty (np. staż pracy pracownika lub status MŚP vs duży przedsiębiorca),
kompilator zwraca jeden z trzech statusów:
- ZGODNE
- NARUSZENIE
- WYMAGA_UZUPELNIENIA_FAKTOW (wraz z listą brakujących zmiennych i pytań kontrolnych dla prawnika)
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from audytor.rules.registry import RULES_REGISTRY


class AuditStatus(str, Enum):
    ZGODNE = "ZGODNE"
    NARUSZENIE = "NARUSZENIE"
    WYMAGA_UZUPELNIENIA_FAKTOW = "WYMAGA_UZUPELNIENIA_FAKTOW"
    NIE_DOTYCZY = "NIE_DOTYCZY"


class CompilerResult(BaseModel):
    status: AuditStatus
    missing_variables: list[str] = Field(default_factory=list)
    control_questions: list[str] = Field(default_factory=list)
    explanation: str = ""


def parse_tribool(value: Any) -> bool | None:
    """Konwertuje 'tak'/'nie'/'brak_danych' lub bool/None na bool | None."""
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        low = value.strip().lower()
        if low in {"tak", "true", "yes", "1"}:
            return True
        if low in {"nie", "false", "no", "0"}:
            return False
        if low in {"brak_danych", "unknown", "null", "none", "nieznane", "brak", ""}:
            return None
    return None


def parse_opt_int(value: Any) -> int | None:
    """Konwertuje int >= 0 na int; wartości ujemne (sentinel -1) lub None na None."""
    if value is None or isinstance(value, bool):
        return None
    try:
        iv = int(value)
    except (TypeError, ValueError):
        return None
    return None if iv < 0 else iv


def _kleene_and(a: bool | None, b: bool | None) -> bool | None:
    """Koniunkcja w logice Kleene'a K3: False AND Unknown = False."""
    if a is False or b is False:
        return False
    if a is True and b is True:
        return True
    return None


def _kleene_not(a: bool | None) -> bool | None:
    if a is None:
        return None
    return not a


def _missing_result(rule_id: str, missing_vars: list[str], explanation: str) -> CompilerResult:
    spec = RULES_REGISTRY[rule_id]
    q_map = {v.name: v.missing_question for v in spec.variables}
    questions = [q_map[m] for m in missing_vars if m in q_map]
    return CompilerResult(
        status=AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW,
        missing_variables=missing_vars,
        control_questions=questions,
        explanation=explanation,
    )


def weryfikuj_przepis_3val(rule_id: str, zmienne_stanu: dict[str, Any]) -> CompilerResult:
    """Deterministyczna ocena 3-wartościowa dla 12 skodyfikowanych norm."""
    if rule_id not in RULES_REGISTRY:
        return CompilerResult(
            status=AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW,
            explanation=f"Nieznany identyfikator reguły: {rule_id}",
        )
    if not isinstance(zmienne_stanu, dict):
        spec = RULES_REGISTRY[rule_id]
        return _missing_result(rule_id, spec.variable_names, "Brak poprawnych zmiennych stanu.")

    # --- 1. KC_483_KARA ---
    if rule_id == "KC_483_KARA":
        kara = parse_tribool(zmienne_stanu.get("zastrzezono_kare_umowna"))
        pien = parse_tribool(zmienne_stanu.get("dotyczy_platnosci_pienieznej"))
        verdict = _kleene_and(kara, pien)
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Zastrzeżono karę umowną za zobowiązanie pieniężne (art. 483 § 1 k.c.).",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Brak kary umownej za zobowiązanie pieniężne.",
            )
        missing = [
            name for name, val in [
                ("zastrzezono_kare_umowna", kara),
                ("dotyczy_platnosci_pienieznej", pien),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Nie można rozstrzygnąć charakteru świadczenia lub kary umownej.")

    # --- 2. KC_473_WINY_UMYSLNEJ ---
    if rule_id == "KC_473_WINY_UMYSLNEJ":
        wyl = parse_tribool(zmienne_stanu.get("wylaczenie_odpowiedzialnosci_za_szkode"))
        umysl = parse_tribool(zmienne_stanu.get("obejmuje_wine_umyslna"))
        verdict = _kleene_and(wyl, umysl)
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Klauzula wyłącza odpowiedzialność za szkodę wyrządzoną umyślnie (art. 473 § 2 k.c.).",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Klauzula nie wyłącza odpowiedzialności za winę umyślną.",
            )
        missing = [
            name for name, val in [
                ("wylaczenie_odpowiedzialnosci_za_szkode", wyl),
                ("obejmuje_wine_umyslna", umysl),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Brak jednoznacznej informacji o zakresie wyłączenia winy umyślnej.")

    # --- 3. TERMINY_ZAPLATY_B2B_60_DNI ---
    if rule_id == "TERMINY_ZAPLATY_B2B_60_DNI":
        asym = parse_tribool(zmienne_stanu.get("wierzyciel_msp_dluznik_duzy"))
        dni = parse_opt_int(zmienne_stanu.get("termin_zaplaty_dni"))
        if dni is not None and dni <= 60:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation=f"Termin zapłaty ({dni} dni) mieści się w limicie 60 dni.",
            )
        if asym is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Transakcja nie ma charakteru asymetrycznego (MŚP -> duży przedsiębiorca).",
            )
        if asym is True and dni is not None and dni > 60:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation=f"Termin zapłaty {dni} dni przekracza maksymalny limit 60 dni w transakcji asymetrycznej (art. 7 ust. 2a).",
            )
        missing = []
        if asym is None:
            missing.append("wierzyciel_msp_dluznik_duzy")
        if dni is None:
            missing.append("termin_zaplaty_dni")
        return _missing_result(
            rule_id,
            missing,
            f"Termin zapłaty ({dni if dni is not None else 'brak'} dni) wymaga potwierdzenia statusu stron (MŚP vs duży przedsiębiorca).",
        )

    # --- 4. PA_53_POLA_EKSPLOATACJI ---
    if rule_id == "PA_53_POLA_EKSPLOATACJI":
        przen = parse_tribool(zmienne_stanu.get("przeniesienie_praw_autorskich"))
        pola = parse_tribool(zmienne_stanu.get("wymieniono_pola_eksploatacji"))
        verdict = _kleene_and(przen, _kleene_not(pola))
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Przeniesienie autorskich praw majątkowych bez wyraźnego wyliczenia pól eksploatacji (art. 41 ust. 2 i art. 53 PrAut).",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Pola eksploatacji są wymienione lub klauzula nie przenosi praw autorskich.",
            )
        missing = [
            name for name, val in [
                ("przeniesienie_praw_autorskich", przen),
                ("wymieniono_pola_eksploatacji", pola),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Brak danych o przeniesieniu praw lub wyliczeniu pól eksploatacji.")

    # --- 5. PA_68_WYPOWIEDZENIE_LICENCJI ---
    if rule_id == "PA_68_WYPOWIEDZENIE_LICENCJI":
        lic = parse_tribool(zmienne_stanu.get("licencja_wylaczna_czas_nieoznaczony"))
        zakaz = parse_tribool(zmienne_stanu.get("calkowity_zakaz_wypowiedzenia"))
        verdict = _kleene_and(lic, zakaz)
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Całkowity zakaz wypowiedzenia bezterminowej licencji wyłącznej narusza art. 68 ust. 1 PrAut.",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Brak niedozwolonego całkowitego zakazu wypowiedzenia bezterminowej licencji wyłącznej.",
            )
        missing = [
            name for name, val in [
                ("licencja_wylaczna_czas_nieoznaczony", lic),
                ("calkowity_zakaz_wypowiedzenia", zakaz),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Brak danych o wyłączności, czasie trwania lub prawie wypowiedzenia licencji.")

    # --- 6. AI_ACT_B2B_LOGI ---
    if rule_id == "AI_ACT_B2B_LOGI":
        high_risk = parse_tribool(zmienne_stanu.get("system_ai_wysokiego_ryzyka"))
        wyl_logi = parse_tribool(zmienne_stanu.get("wylaczono_odpowiedzialnosc_za_logi"))
        verdict = _kleene_and(high_risk, wyl_logi)
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Umowne wyłączenie odpowiedzialności za logi systemu AI wysokiego ryzyka narusza art. 12 i 25 AI Act.",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Brak wyłączenia odpowiedzialności za logi systemu AI wysokiego ryzyka.",
            )
        missing = [
            name for name, val in [
                ("system_ai_wysokiego_ryzyka", high_risk),
                ("wylaczono_odpowiedzialnosc_za_logi", wyl_logi),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Wymagana weryfikacja klasyfikacji ryzyka systemu AI lub zakresu wyłączenia logów.")

    # --- 7. AI_ACT_50_DEEPFAKE_OZNACZENIE ---
    if rule_id == "AI_ACT_50_DEEPFAKE_OZNACZENIE":
        synth = parse_tribool(zmienne_stanu.get("generowanie_tresci_syntetycznych_ai"))
        zwol = parse_tribool(zmienne_stanu.get("zwolnienie_z_obowiazku_oznaczania"))
        verdict = _kleene_and(synth, zwol)
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Zwolnienie z obowiązku oznaczania treści syntetycznych/deepfake narusza art. 50 AI Act.",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Obowiązek oznaczania treści syntetycznych AI nie został wyłączony.",
            )
        missing = [
            name for name, val in [
                ("generowanie_tresci_syntetycznych_ai", synth),
                ("zwolnienie_z_obowiazku_oznaczania", zwol),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Wymagana weryfikacja, czy generowane są treści syntetyczne i czy oznaczanie zostało wyłączone.")

    # --- 8. RODO_28_PODPOWIERZENIE ---
    if rule_id == "RODO_28_PODPOWIERZENIE":
        dalsze = parse_tribool(zmienne_stanu.get("dalsze_powierzenie_danych"))
        zgoda = parse_tribool(zmienne_stanu.get("zgoda_administratora"))
        verdict = _kleene_and(dalsze, _kleene_not(zgoda))
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Dalsze powierzenie przetwarzania danych bez wymaganej zgody Administratora (art. 28 ust. 2 RODO).",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Dalsze powierzenie wymaga zgody Administratora lub nie jest przewidziane.",
            )
        missing = [
            name for name, val in [
                ("dalsze_powierzenie_danych", dalsze),
                ("zgoda_administratora", zgoda),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Brak jednoznacznego wskazania wymogu zgody Administratora na podpowierzenie.")

    # --- 9. RODO_33_ZGLOSZENIE_72H ---
    if rule_id == "RODO_33_ZGLOSZENIE_72H":
        godz = parse_opt_int(zmienne_stanu.get("limit_czasu_zgloszenia_godziny"))
        if godz is None:
            return _missing_result(
                rule_id,
                ["limit_czasu_zgloszenia_godziny"],
                "W klauzuli nie wskazano konkretnego limitu godzin na zgłoszenie naruszenia danych.",
            )
        if godz > 72:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation=f"Termin zgłoszenia naruszenia ({godz} h) przekracza ustawowy limit 72 godzin (art. 33 ust. 1 RODO).",
            )
        return CompilerResult(
            status=AuditStatus.ZGODNE,
            explanation=f"Termin zgłoszenia naruszenia ({godz} h) mieści się w limicie 72 godzin.",
        )

    # --- 10. KP_36_WYPOWIEDZENIE ---
    if rule_id == "KP_36_WYPOWIEDZENIE":
        staz = parse_opt_int(zmienne_stanu.get("staz_miesiecy"))
        okres = parse_opt_int(zmienne_stanu.get("okres_wypowiedzenia_tygodnie"))
        if okres is not None and okres >= 12:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation=f"Okres wypowiedzenia ({okres} tyg.) spełnia maksymalny wymóg ustawowy niezależnie od stażu.",
            )
        if okres is not None and okres < 2:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation=f"Okres wypowiedzenia ({okres} tyg.) jest krótszy niż ustawowe minimum 2 tygodni (art. 36 § 1 k.p.).",
            )
        if staz is None or okres is None:
            missing = []
            if staz is None:
                missing.append("staz_miesiecy")
            if okres is None:
                missing.append("okres_wypowiedzenia_tygodnie")
            return _missing_result(
                rule_id,
                missing,
                "Bez znajomości stażu pracy u pracodawcy (lub okresu wypowiedzenia) nie można ocenić zgodności z art. 36 § 1 k.p.",
            )
        if (staz >= 36 and okres < 12) or (6 <= staz < 36 and okres < 4) or (staz < 6 and okres < 2):
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation=f"Dla stażu {staz} mies. okres wypowiedzenia {okres} tyg. narusza art. 36 § 1 k.p.",
            )
        return CompilerResult(
            status=AuditStatus.ZGODNE,
            explanation=f"Dla stażu {staz} mies. okres wypowiedzenia {okres} tyg. jest zgodny z art. 36 § 1 k.p.",
        )

    # --- 11. KP_151_NADGODZINY_NOC ---
    if rule_id == "KP_151_NADGODZINY_NOC":
        noc = parse_tribool(zmienne_stanu.get("praca_nadliczbowa_w_nocy"))
        proc = parse_opt_int(zmienne_stanu.get("dodatek_procent"))
        if noc is False:
            return CompilerResult(status=AuditStatus.ZGODNE, explanation="Klauzula nie dotyczy nadgodzin w porze nocnej.")
        if proc is not None and proc >= 100:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation=f"Dodatek {proc}% spełnia minimum 100% z art. 151^1 § 1 k.p.",
            )
        if noc is True and proc is not None and proc < 100:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation=f"Dodatek {proc}% za nadgodziny w nocy jest niższy niż ustawowe 100% (art. 151^1 § 1 k.p.).",
            )
        missing = []
        if noc is None:
            missing.append("praca_nadliczbowa_w_nocy")
        if proc is None:
            missing.append("dodatek_procent")
        return _missing_result(rule_id, missing, "Brak jednoznacznych danych o stawce dodatku lub porze nocnej.")

    # --- 12. KP_101_ZAKAZ_KONKURENCJI ---
    if rule_id == "KP_101_ZAKAZ_KONKURENCJI":
        zakaz = parse_tribool(zmienne_stanu.get("zakaz_konkurencji_po_ustaniu_zatrudnienia"))
        proc = parse_opt_int(zmienne_stanu.get("odszkodowanie_procent_wynagrodzenia"))
        if zakaz is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Klauzula nie ustanawia zakazu konkurencji po ustaniu stosunku pracy.",
            )
        if proc is not None and proc >= 25:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation=f"Odszkodowanie {proc}% spełnia ustawowe minimum 25% (art. 101^2 § 3 k.p.).",
            )
        if zakaz is True and proc is not None and proc < 25:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation=f"Odszkodowanie {proc}% jest niższe niż ustawowe minimum 25% (art. 101^2 § 3 k.p.).",
            )
        missing = []
        if zakaz is None:
            missing.append("zakaz_konkurencji_po_ustaniu_zatrudnienia")
        if proc is None:
            missing.append("odszkodowanie_procent_wynagrodzenia")
        return _missing_result(rule_id, missing, "Brak danych o obowiązywaniu zakazu po ustaniu zatrudnienia lub procencie odszkodowania.")

    # --- 13. TERMINY_ZAKAZ_CESJI_MSP ---
    if rule_id == "TERMINY_ZAKAZ_CESJI_MSP":
        asym = parse_tribool(zmienne_stanu.get("wierzyciel_msp_dluznik_duzy"))
        zakaz = parse_tribool(zmienne_stanu.get("zakaz_cesji_bez_wyjatku_opoznienia"))
        verdict = _kleene_and(asym, zakaz)
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Bezwzględny zakaz cesji wierzytelności wobec wierzyciela MŚP jest bezskuteczny po terminie płatności (art. 9a ustawy o terminach zapłaty).",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Zakaz cesji uwzględnia wyjątek z art. 9a lub transakcja nie jest asymetryczna (MŚP -> duży).",
            )
        missing = [
            name for name, val in [
                ("wierzyciel_msp_dluznik_duzy", asym),
                ("zakaz_cesji_bez_wyjatku_opoznienia", zakaz),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Wymagane potwierdzenie statusu MŚP vs duży przedsiębiorca przy umownym zakazie cesji.")

    # --- 14. PA_74_PRAWA_ZALEZNE_IT ---
    if rule_id == "PA_74_PRAWA_ZALEZNE_IT":
        it_code = parse_tribool(zmienne_stanu.get("dotyczy_oprogramowania_lub_kodu"))
        wyl_zal = parse_tribool(zmienne_stanu.get("wylaczono_prawa_zalezne"))
        verdict = _kleene_and(it_code, wyl_zal)
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Wyłączenie praw zależnych do oprogramowania/kodu źródłowego blokuje jego modyfikację i rozwój (art. 46 i art. 74 ust. 4 pkt 2 PrAut).",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Prawa zależne do oprogramowania zostały przyznane lub klauzula ich nie wyłącza.",
            )
        missing = [
            name for name, val in [
                ("dotyczy_oprogramowania_lub_kodu", it_code),
                ("wylaczono_prawa_zalezne", wyl_zal),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Brak jednoznacznej informacji o prawach zależnych do kodu źródłowego.")

    # --- 15. UOKIK_385_JEDNOSTRONNA_ZMIANA ---
    if rule_id == "UOKIK_385_JEDNOSTRONNA_ZMIANA":
        zmiana = parse_tribool(zmienne_stanu.get("jednostronna_zmiana_umowy_lub_cennika"))
        wazne = parse_tribool(zmienne_stanu.get("wskazano_wazne_przyczyny_i_wypowiedzenie"))
        verdict = _kleene_and(zmiana, _kleene_not(wazne))
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Jednostronna zmiana umowy/cennika bez wskazania ważnych przyczyn i prawa wypowiedzenia stanowi klauzulę abuzywną (art. 385^3 pkt 10 k.c.).",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Klauzula zmiany umowy zawiera katalog ważnych przyczyn lub nie przewiduje jednostronnej zmiany.",
            )
        missing = [
            name for name, val in [
                ("jednostronna_zmiana_umowy_lub_cennika", zmiana),
                ("wskazano_wazne_przyczyny_i_wypowiedzenie", wazne),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Wymagana weryfikacja, czy umowa określa katalog ważnych przyczyn zmiany i prawo wypowiedzenia.")

    # --- 16. UOKIK_385_AUTO_PRZEDLUZENIE ---
    if rule_id == "UOKIK_385_AUTO_PRZEDLUZENIE":
        auto = parse_tribool(zmienne_stanu.get("automatyczne_przedluzenie_na_czas_oznaczony"))
        utrud = parse_tribool(zmienne_stanu.get("razaco_utrudniona_rezygnacja"))
        verdict = _kleene_and(auto, utrud)
        if verdict is True:
            return CompilerResult(
                status=AuditStatus.NARUSZENIE,
                explanation="Automatyczne przedłużenie umowy na czas oznaczony z rażąco utrudnioną rezygnacją narusza art. 385^3 pkt 18 k.c.",
            )
        if verdict is False:
            return CompilerResult(
                status=AuditStatus.ZGODNE,
                explanation="Brak niedozwolonego mechanizmu automatycznego przedłużenia z rażąco krótkim terminem rezygnacji.",
            )
        missing = [
            name for name, val in [
                ("automatyczne_przedluzenie_na_czas_oznaczony", auto),
                ("razaco_utrudniona_rezygnacja", utrud),
            ] if val is None
        ]
        return _missing_result(rule_id, missing, "Wymagana weryfikacja terminu i formy złożenia oświadczenia o nieprzedłużaniu umowy.")

    return CompilerResult(status=AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW, explanation="Nieobsłużona reguła.")
