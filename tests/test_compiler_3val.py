"""Testy jednostkowe 3-wartościowego kompilatora ustawowego (Kleene K3)."""

from audytor.rules.compiler import AuditStatus, weryfikuj_przepis_3val


def test_b2b_60_days_missing_sme_status_over_60():
    res = weryfikuj_przepis_3val(
        "TERMINY_ZAPLATY_B2B_60_DNI",
        {"wierzyciel_msp_dluznik_duzy": "brak_danych", "termin_zaplaty_dni": 90},
    )
    assert res.status == AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW
    assert "wierzyciel_msp_dluznik_duzy" in res.missing_variables
    assert len(res.control_questions) == 1


def test_b2b_60_days_compliant_under_60_even_without_sme_status():
    res = weryfikuj_przepis_3val(
        "TERMINY_ZAPLATY_B2B_60_DNI",
        {"wierzyciel_msp_dluznik_duzy": "brak_danych", "termin_zaplaty_dni": 30},
    )
    assert res.status == AuditStatus.ZGODNE
    assert not res.missing_variables


def test_b2b_60_days_violation_when_asymmetric_and_over_60():
    res = weryfikuj_przepis_3val(
        "TERMINY_ZAPLATY_B2B_60_DNI",
        {"wierzyciel_msp_dluznik_duzy": "tak", "termin_zaplaty_dni": 61},
    )
    assert res.status == AuditStatus.NARUSZENIE


def test_kp_36_missing_seniority_when_4_weeks():
    res = weryfikuj_przepis_3val(
        "KP_36_WYPOWIEDZENIE",
        {"staz_miesiecy": -1, "okres_wypowiedzenia_tygodnie": 4},
    )
    assert res.status == AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW
    assert "staz_miesiecy" in res.missing_variables


def test_kp_36_compliant_12_weeks_without_seniority():
    res = weryfikuj_przepis_3val(
        "KP_36_WYPOWIEDZENIE",
        {"staz_miesiecy": -1, "okres_wypowiedzenia_tygodnie": 12},
    )
    assert res.status == AuditStatus.ZGODNE


def test_kc_483_kleene_false_and_unknown_is_compliant():
    res = weryfikuj_przepis_3val(
        "KC_483_KARA",
        {"zastrzezono_kare_umowna": "nie", "dotyczy_platnosci_pienieznej": "brak_danych"},
    )
    assert res.status == AuditStatus.ZGODNE


def test_kc_473_violation_and_unknown():
    r1 = weryfikuj_przepis_3val(
        "KC_473_WINY_UMYSLNEJ",
        {"wylaczenie_odpowiedzialnosci_za_szkode": "tak", "obejmuje_wine_umyslna": "tak"},
    )
    assert r1.status == AuditStatus.NARUSZENIE

    r2 = weryfikuj_przepis_3val(
        "KC_473_WINY_UMYSLNEJ",
        {"wylaczenie_odpowiedzialnosci_za_szkode": "tak", "obejmuje_wine_umyslna": "brak_danych"},
    )
    assert r2.status == AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW


def test_rodo_33_numeric_thresholds():
    assert weryfikuj_przepis_3val("RODO_33_ZGLOSZENIE_72H", {"limit_czasu_zgloszenia_godziny": 72}).status == AuditStatus.ZGODNE
    assert weryfikuj_przepis_3val("RODO_33_ZGLOSZENIE_72H", {"limit_czasu_zgloszenia_godziny": 73}).status == AuditStatus.NARUSZENIE
    assert weryfikuj_przepis_3val("RODO_33_ZGLOSZENIE_72H", {"limit_czasu_zgloszenia_godziny": -1}).status == AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW


def test_extended_b2b_it_uokik_rules():
    # Art. 9a zakaz cesji
    r_cesja_missing = weryfikuj_przepis_3val(
        "TERMINY_ZAKAZ_CESJI_MSP",
        {"wierzyciel_msp_dluznik_duzy": "brak_danych", "zakaz_cesji_bez_wyjatku_opoznienia": "tak"},
    )
    assert r_cesja_missing.status == AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW
    assert (
        weryfikuj_przepis_3val(
            "TERMINY_ZAKAZ_CESJI_MSP",
            {"wierzyciel_msp_dluznik_duzy": "tak", "zakaz_cesji_bez_wyjatku_opoznienia": "tak"},
        ).status
        == AuditStatus.NARUSZENIE
    )

    # Art. 74 PrAut prawa zależne IT
    assert (
        weryfikuj_przepis_3val(
            "PA_74_PRAWA_ZALEZNE_IT",
            {"dotyczy_oprogramowania_lub_kodu": "tak", "wylaczono_prawa_zalezne": "tak"},
        ).status
        == AuditStatus.NARUSZENIE
    )
    assert (
        weryfikuj_przepis_3val(
            "PA_74_PRAWA_ZALEZNE_IT",
            {"dotyczy_oprogramowania_lub_kodu": "tak", "wylaczono_prawa_zalezne": "nie"},
        ).status
        == AuditStatus.ZGODNE
    )

    # UOKiK 385^3 pkt 10 i pkt 18
    assert (
        weryfikuj_przepis_3val(
            "UOKIK_385_JEDNOSTRONNA_ZMIANA",
            {"jednostronna_zmiana_umowy_lub_cennika": "tak", "wskazano_wazne_przyczyny_i_wypowiedzenie": "nie"},
        ).status
        == AuditStatus.NARUSZENIE
    )
    assert (
        weryfikuj_przepis_3val(
            "UOKIK_385_AUTO_PRZEDLUZENIE",
            {"automatyczne_przedluzenie_na_czas_oznaczony": "tak", "razaco_utrudniona_rezygnacja": "tak"},
        ).status
        == AuditStatus.NARUSZENIE
    )
