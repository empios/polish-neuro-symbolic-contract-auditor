"""Generator realistycznych, zanonimizowanych umów benchmarkowych (DOCX, PDF, TXT) + ground truth E2E."""

from __future__ import annotations

import json
from pathlib import Path

import pymupdf
from docx import Document


def build_all(out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    gt: dict[str, dict] = {}

    # =========================================================================
    # 1. UMOWA B2B / IT / SaaS + DPA (.docx) — pełny kontekst MŚP vs Duży + High-Risk AI
    # =========================================================================
    docx_path = out_dir / "01_umowa_wdrozeniowa_b2b_ai_saas.docx"
    doc = Document()
    doc.add_heading("UMOWA B2B O WDROŻENIE I UTRZYMANIE SYSTEMU AI SAAS", level=1)
    doc.add_paragraph(
        "zawarta w dniu 12 października 2026 r. w Warszawie pomiędzy:\n"
        "Grupa Logistyczna Orion S.A. z siedzibą w Warszawie, oświadczającą, iż posiada status dużego przedsiębiorcy "
        "w rozumieniu ustawy o przeciwdziałaniu nadmiernym opóźnieniom w transakcjach handlowych, zwaną dalej „Zamawiającym”,\n"
        "a\n"
        "KrakSoft AI Sp. z o.o. z siedzibą w Krakowie, oświadczającą, iż posiada status małego przedsiębiorcy (MŚP), "
        "zwaną dalej „Wykonawcą”."
    )

    doc.add_heading("§ 1. Przedmiot umowy i definicje", level=2)
    doc.add_paragraph(
        "1. Przedmiotem niniejszej Umowy jest wdrożenie i utrzymanie chmurowego systemu AI wysokiego ryzyka "
        "wspomagającego ocenę zdolności kredytowej i rekrutację (zwanego dalej „Systemem AI”), w modelu SaaS."
    )
    doc.add_paragraph(
        "2. Strony zobowiązują się do zachowania w ścisłej tajemnicy wszelkich informacji poufnych uzyskanych "
        "w związku z realizacją Umowy przez okres 5 lat od jej zakończenia."
    )

    doc.add_heading("§ 2. Wynagrodzenie i terminy płatności", level=2)
    doc.add_paragraph(
        "1. Wynagrodzenie Wykonawcy z tytułu realizacji Umowy płatne będzie przelewem na rachunek bankowy Wykonawcy "
        "w terminie 90 dni od dnia doręczenia Zamawiającemu prawidłowo wystawionej faktury VAT."
    )
    doc.add_paragraph(
        "2. Za każdy dzień opóźnienia w zapłacie faktury VAT Zamawiający zobowiązany będzie do zapłaty na rzecz "
        "Wykonawcy ryczałtowej kary umownej w wysokości 0,2% wartości zaległej należności pieniężnej."
    )
    doc.add_paragraph(
        "3. W przypadku opóźnienia Wykonawcy w dostarczeniu dokumentacji technicznej oraz kodu źródłowego "
        "(zobowiązanie niepieniężne) Wykonawca zapłaci Zamawiającemu karę umowną w kwocie 1000 PLN za każdy dzień zwłoki."
    )

    doc.add_heading("§ 3. Prawa autorskie i licencje", level=2)
    doc.add_paragraph(
        "1. Z chwilą odbioru etapu Wykonawca przenosi na Zamawiającego całość autorskich praw majątkowych do "
        "wszelkich Utworów powstałych w ramach Umowy na wszelkich znanych polach eksploatacji, bez konieczności ich odrębnego wyliczania."
    )
    doc.add_paragraph(
        "2. W odniesieniu do modułów bazowych Wykonawca udziela Zamawiającemu licencji wyłącznej na czas nieoznaczony, "
        "którą każda ze Stron może wypowiedzieć z zachowaniem 12-miesięcznego okresu wypowiedzenia ze skutkiem na koniec roku kalendarzowego."
    )

    doc.add_heading("§ 4. Odpowiedzialność Stron i zgodność z AI Act", level=2)
    doc.add_paragraph(
        "1. Odpowiedzialność odszkodowawcza Wykonawcy z tytułu niewykonania lub nienależytego wykonania Umowy "
        "zostaje całkowicie wyłączona, bez względu na stopień winy, obejmując również szkody wyrządzone Zamawiającemu umyślnie."
    )
    doc.add_paragraph(
        "2. Całkowity limit odpowiedzialności Zamawiającego do równowartości 100% rocznego wynagrodzenia netto "
        "nie znajduje zastosowania w odniesieniu do szkód wyrządzonych z winy umyślnej."
    )
    doc.add_paragraph(
        "3. Strony zgodnie wyłączają odpowiedzialność Wykonawcy za brak automatycznego rejestrowania zdarzeń (logów) "
        "w dostarczonym systemie AI wysokiego ryzyka oraz za utratę logów systemowych."
    )

    doc.add_heading("§ 5. Powierzenie przetwarzania danych osobowych (DPA / RODO)", level=2)
    doc.add_paragraph(
        "1. Wykonawca jako podmiot przetwarzający może dokonywać dalszego powierzenia przetwarzania danych osobowych "
        "dowolnym podwykonawcom (subprocesorom) według własnego uznania, bez konieczności uzyskiwania uprzedniej zgody Administratora."
    )
    doc.add_paragraph(
        "2. W przypadku stwierdzenia naruszenia ochrony danych osobowych Wykonawca zgłosi incydent Administratorowi "
        "niezwłocznie, nie później niż w terminie 24 godzin od jego wykrycia."
    )

    doc.add_heading("§ 6. Siła wyższa i postanowienia końcowe", level=2)
    doc.add_paragraph(
        "1. Żadna ze Stron nie odpowiada za opóźnienia wynikłe z działania Siły Wyższej, rozumianej jako zdarzenie "
        "zewnętrzne, niemożliwe do przewidzenia i zapobieżenia."
    )
    doc.add_paragraph(
        "2. Wszelkie spory wynikłe na tle niniejszej Umowy rozstrzygać będzie sąd powszechny właściwy dla siedziby Zamawiającego."
    )
    doc.save(str(docx_path))

    gt[docx_path.name] = {
        "expected_findings": [
            {"clause_contains": "w terminie 90 dni", "rule_id": "TERMINY_ZAPLATY_B2B_60_DNI", "status": "NARUSZENIE"},
            {"clause_contains": "ryczałtowej kary umownej", "rule_id": "KC_483_KARA", "status": "NARUSZENIE"},
            {"clause_contains": "dokumentacji technicznej", "rule_id": "KC_483_KARA", "status": "ZGODNE"},
            {"clause_contains": "wszelkich znanych polach", "rule_id": "PA_53_POLA_EKSPLOATACJI", "status": "NARUSZENIE"},
            {"clause_contains": "12-miesięcznego okresu wypowiedzenia", "rule_id": "PA_68_WYPOWIEDZENIE_LICENCJI", "status": "ZGODNE"},
            {"clause_contains": "obejmując również szkody wyrządzone", "rule_id": "KC_473_WINY_UMYSLNEJ", "status": "NARUSZENIE"},
            {"clause_contains": "nie znajduje zastosowania", "rule_id": "KC_473_WINY_UMYSLNEJ", "status": "ZGODNE"},
            {"clause_contains": "brak automatycznego rejestrowania", "rule_id": "AI_ACT_B2B_LOGI", "status": "NARUSZENIE"},
            {"clause_contains": "bez konieczności uzyskiwania uprzedniej zgody", "rule_id": "RODO_28_PODPOWIERZENIE", "status": "NARUSZENIE"},
            {"clause_contains": "nie później niż w terminie 24 godzin", "rule_id": "RODO_33_ZGLOSZENIE_72H", "status": "ZGODNE"},
        ],
        "expected_neutral_contains": [
            "zachowania w ścisłej tajemnicy",
            "działania Siły Wyższej",
            "sąd powszechny właściwy",
        ],
    }

    # =========================================================================
    # 2. UMOWA LICENCYJNA GEN-AI (.pdf) — BRAK statusu MŚP -> WYMAGA_UZUPELNIENIA_FAKTOW!
    # =========================================================================
    pdf_path = out_dir / "02_umowa_licencyjna_genai_b2b.pdf"
    pdf_lines = [
        "UMOWA LICENCYJNA I USLUG GENERATYWNEGO AI (B2B)",
        "Zawarta w dniu 5 listopada 2026 r. w Gdansku pomiedzy:",
        "MediaStudio Sp. z o.o. (zwana dalej 'Licencjobiorca') a SynthEngine Sp. z o.o. (zwana dalej 'Dostawca').",
        "§ 1. Licencja na oprogramowanie",
        "1. Dostawca udziela Licencjobiorcy licencji wylacznej na czas nieoznaczony. Strony ustalaja calkowity zakaz wypowiedzenia licencji, a Dostawca nieodwolalnie zrzeka sie prawa do jej wypowiedzenia.",
        "§ 2. Tresci syntetyczne i AI Act",
        "1. W ramach platformy generowane sa tresci syntetyczne wideo i audio (deepfake) na potrzeby kampanii reklamowych. Strony zwalniaja Dostawce z obowiazku oznaczania tresci wygenerowanych przez AI znakami wodnymi lub metadanymi.",
        "§ 3. Rozliczenia finansowe",
        "1. Licencjobiorca ureguluje faktury wystawione przez Dostawce w terminie 75 dni od daty ich doreczenia.",
        "§ 4. Ochrona danych osobowych",
        "1. W razie incydentu i naruszenia ochrony danych osobowych Dostawca poinformuje Administratora w terminie do 96 godzin od wykrycia incydentu.",
        "§ 5. Postanowienia porzadkowe",
        "1. Zmiana adresow do korespondencji nie wymaga aneksu do umowy.",
    ]
    pdf = pymupdf.open()
    page = pdf.new_page()
    rect = pymupdf.Rect(45, 45, 550, 790)
    page.insert_textbox(rect, "\n\n".join(pdf_lines), fontsize=10, fontname="helv")
    pdf.save(str(pdf_path))
    pdf.close()

    gt[pdf_path.name] = {
        "expected_findings": [
            {"clause_contains": "calkowity zakaz wypowiedzenia", "rule_id": "PA_68_WYPOWIEDZENIE_LICENCJI", "status": "NARUSZENIE"},
            {"clause_contains": "zwalniaja Dostawce z obowiazku oznaczania", "rule_id": "AI_ACT_50_DEEPFAKE_OZNACZENIE", "status": "NARUSZENIE"},
            {"clause_contains": "w terminie 75 dni", "rule_id": "TERMINY_ZAPLATY_B2B_60_DNI", "status": "WYMAGA_UZUPELNIENIA_FAKTOW"},
            {"clause_contains": "do 96 godzin", "rule_id": "RODO_33_ZGLOSZENIE_72H", "status": "NARUSZENIE"},
        ],
        "expected_neutral_contains": [
            "Zmiana adresow do korespondencji",
        ],
    }

    # =========================================================================
    # 3. KLAUZULE UOKiK + MULTI-LABEL + BRAKUJĄCY STAŻ PRACY (.txt)
    # =========================================================================
    txt_path = out_dir / "03_klauzule_uokik_i_edge_cases.txt"
    txt_content = (
        "ZESTAWIENIE KLAUZUL KONTROLNYCH (UOKiK / MULTI-LABEL / BRAK DANYCH)\n"
        "Zawarte pomiędzy Spółką Alfa a Kontrahentem / Pracownikiem.\n\n"
        "§ 1. Klauzula wielowątkowa (kara pieniężna + wyłączenie winy umyślnej)\n"
        "1. Za każdy dzień opóźnienia w zapłacie ceny pieniężnej Nabywca zapłaci karę umowną 300 PLN, "
        "a ponadto Sprzedawca nie ponosi żadnej odpowiedzialności za szkodę, nawet jeżeli została wyrządzona umyślnie.\n\n"
        "§ 2. Klauzula inspirowana rejestrem klauzul niedozwolonych UOKiK (wyłączenie odpowiedzialności)\n"
        "1. Usługodawca wyłącza swoją odpowiedzialność odszkodowawczą wobec Klienta w najszerszym możliwym zakresie, "
        "w tym również za szkody wynikłe z celowego i umyślnego działania Usługodawcy.\n\n"
        "§ 3. Wypowiedzenie umowy o pracę (bez wskazania stażu pracy)\n"
        "1. Strony ustalają, że umowa o pracę zawarta na czas nieokreślony może zostać rozwiązana za 4-tygodniowym okresem wypowiedzenia.\n\n"
        "§ 4. Postanowienie neutralne\n"
        "1. Umowę sporządzono w dwóch jednobrzmiących egzemplarzach, po jednym dla każdej ze Stron.\n"
    )
    txt_path.write_text(txt_content, encoding="utf-8")

    gt[txt_path.name] = {
        "expected_findings": [
            {"clause_contains": "karę umowną 300 PLN", "rule_id": "KC_483_KARA", "status": "NARUSZENIE"},
            {"clause_contains": "karę umowną 300 PLN", "rule_id": "KC_473_WINY_UMYSLNEJ", "status": "NARUSZENIE"},
            {"clause_contains": "celowego i umyślnego działania", "rule_id": "KC_473_WINY_UMYSLNEJ", "status": "NARUSZENIE"},
            {"clause_contains": "4-tygodniowym okresem wypowiedzenia", "rule_id": "KP_36_WYPOWIEDZENIE", "status": "WYMAGA_UZUPELNIENIA_FAKTOW"},
        ],
        "expected_neutral_contains": [
            "dwóch jednobrzmiących egzemplarzach",
        ],
    }

    # =========================================================================
    # 4. UMOWA SUBSKRYPCYJNA SaaS + KOD ŹRÓDŁOWY + KLAUZULE UOKiK + ZAKAZ CESJI (.docx)
    # =========================================================================
    saas_path = out_dir / "04_umowa_saas_uokik_cesja_it.docx"
    sdoc = Document()
    sdoc.add_heading("UMOWA SUBSKRYPCYJNA SAAS I ROZWOJU OPROGRAMOWANIA (B2B / JDG)", level=1)
    sdoc.add_paragraph(
        "zawarta pomiędzy MegaRetail S.A. (posiadającą status dużego przedsiębiorcy), zwaną dalej „Zamawiającym”, "
        "a CloudDev Studio Jan Kowalski (posiadającym status mikroprzedsiębiorcy / MŚP), zwanym dalej „Dostawcą”."
    )
    sdoc.add_heading("§ 1. Rozliczenia i zakaz cesji", level=2)
    sdoc.add_paragraph(
        "1. Dostawca nie może przenieść ani dokonać cesji jakichkolwiek wierzytelności pieniężnych wynikających "
        "z niniejszej Umowy na osoby trzecie bez uprzedniej pisemnej zgody Zamawiającego (bezwzględny zakaz cesji)."
    )
    sdoc.add_heading("§ 2. Kod źródłowy i prawa zależne", level=2)
    sdoc.add_paragraph(
        "1. Dostawca przenosi na Zamawiającego autorskie prawa majątkowe do programu komputerowego i kodu źródłowego, "
        "jednakże wyłącza prawo Zamawiającego do wykonywania praw zależnych, w tym modyfikacji i przeróbek kodu."
    )
    sdoc.add_heading("§ 3. Zmiana cennika i przedłużenie subskrypcji", level=2)
    sdoc.add_paragraph(
        "1. Dostawca zastrzega sobie prawo do jednostronnej zmiany regulaminu oraz cennika usług w dowolnym czasie, "
        "bez podania przyczyny i bez prawa Klienta do wypowiedzenia umowy."
    )
    sdoc.add_paragraph(
        "2. Umowa zawarta na czas oznaczony 12 miesięcy przedłuża się automatycznie na kolejne 12 miesięcy, "
        "a Klient może złożyć sprzeciw wyłącznie listem poleconym zaledwie w ciągu 3 dni przed końcem umowy."
    )
    sdoc.add_heading("§ 4. Kontakty robocze", level=2)
    sdoc.add_paragraph(
        "1. Strony wyznaczają koordynatorów technicznych do bieżącej komunikacji mailowej w dni robocze."
    )
    sdoc.save(str(saas_path))

    gt[saas_path.name] = {
        "expected_findings": [
            {"clause_contains": "bezwzględny zakaz cesji", "rule_id": "TERMINY_ZAKAZ_CESJI_MSP", "status": "NARUSZENIE"},
            {"clause_contains": "wyłącza prawo Zamawiającego do wykonywania praw zależnych", "rule_id": "PA_74_PRAWA_ZALEZNE_IT", "status": "NARUSZENIE"},
            {"clause_contains": "jednostronnej zmiany regulaminu", "rule_id": "UOKIK_385_JEDNOSTRONNA_ZMIANA", "status": "NARUSZENIE"},
            {"clause_contains": "przedłuża się automatycznie", "rule_id": "UOKIK_385_AUTO_PRZEDLUZENIE", "status": "NARUSZENIE"},
        ],
        "expected_neutral_contains": [
            "koordynatorów technicznych",
        ],
    }

    gt_path = out_dir / "ground_truth.json"
    gt_path.write_text(json.dumps(gt, indent=2, ensure_ascii=False), encoding="utf-8")
    return gt_path


if __name__ == "__main__":
    target = Path(__file__).resolve().parent
    gt_file = build_all(target)
    print(f"Wygenerowano zbiór benchmarkowy E2E i zapisano: {gt_file}")
