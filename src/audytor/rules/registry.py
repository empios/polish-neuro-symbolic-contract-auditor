"""Rejestr skodyfikowanych reguł ustawowych (k.c., PrAut, AI Act, RODO, k.p.)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

VarType = Literal["tribool", "opt_int"]
EvalMode = Literal["NUMERIC", "LOGIC"]
Severity = Literal["KRYTYCZNE", "WYSOKIE", "SREDNIE"]


@dataclass(frozen=True, slots=True)
class VariableSpec:
    name: str
    var_type: VarType
    description: str
    missing_question: str


@dataclass(frozen=True, slots=True)
class RuleSpec:
    rule_id: str
    name: str
    legal_basis: str
    domain: str
    statute_summary: str
    eval_mode: EvalMode
    severity: Severity
    variables: tuple[VariableSpec, ...]
    keyword_patterns: tuple[str, ...]
    safe_template: str
    priority_b2b: bool = False
    extra_forbidden_redline_patterns: tuple[str, ...] = field(default_factory=tuple)

    @property
    def variable_names(self) -> list[str]:
        return [v.name for v in self.variables]

    def format_variable_prompt(self) -> str:
        parts = []
        for v in self.variables:
            if v.var_type == "tribool":
                parts.append(f"{v.name} ('tak' | 'nie' | 'brak_danych' — {v.description})")
            else:
                parts.append(f"{v.name} (liczba całkowita >= 0 lub -1 jeśli brak danych w tekście — {v.description})")
        return "; ".join(parts)


RULES_REGISTRY: dict[str, RuleSpec] = {
    # =========================================================================
    # PRIORYTET B2B / IT / SaaS
    # =========================================================================
    "KC_483_KARA": RuleSpec(
        rule_id="KC_483_KARA",
        name="Kara umowna za zobowiązanie pieniężne",
        legal_basis="Art. 483 § 1 k.c.",
        domain="B2B / Kodeks cywilny",
        statute_summary=(
            "Art. 483 § 1 KC: Kara umowna może być zastrzeżona WYŁĄCZNIE za zobowiązanie NIEPIENIĘŻNE "
            "(np. opóźnienie w dostarczeniu dokumentacji, kodu źródłowego, wykonaniu prac -> ZGODNE, dotyczy_platnosci_pienieznej='nie'). "
            "Postanowienia techniczne (potrącenie kar z wynagrodzenia, sumowanie/niezależność kar, limit kar, odszkodowanie uzupełniające) "
            "NIE stanowią kary za zobowiązanie pieniężne -> ZGODNE (dotyczy_platnosci_pienieznej='nie'). "
            "NARUSZENIE zachodzi WYŁĄCZNIE wtedy, gdy kara umowna jest naliczana ZA opóźnienie lub brak zapłaty pieniędzy/faktury/czynszu."
        ),
        eval_mode="LOGIC",
        severity="WYSOKIE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="zastrzezono_kare_umowna",
                var_type="tribool",
                description="czy klauzula zastrzega karę umowną / ryczałtową karę pieniężną",
                missing_question="Czy przewidziana w klauzuli sankcja ma charakter kary umownej w rozumieniu art. 483 k.c.?",
            ),
            VariableSpec(
                name="dotyczy_platnosci_pienieznej",
                var_type="tribool",
                description="czy kara umowna jest zastrzeżona za opóźnienie/brak zapłaty zobowiązania pieniężnego (np. faktury, wynagrodzenia, czynszu, raty)",
                missing_question="Czy obowiązek obwarowany karą umowną ma charakter świadczenia pieniężnego czy niepieniężnego?",
            ),
        ),
        keyword_patterns=(
            r"\bkar[ayęą]\s+umown",
            r"\bkar[ęy]\s+ryczałtow",
            r"\bkar[ayęą]\b.{0,80}\b(opóźnieni|zwłok|zapłat|faktur|wynagrodzeni|czynsz|rat[yę]|pieniężn|należnoś)",
            r"\b(opóźnieni|zwłok|nieterminow).{0,60}\b(zapłat|płatnoś|faktur|wynagrodzeni|czynsz|rat).{0,60}\bkar",
        ),
        safe_template=(
            "W przypadku opóźnienia w zapłacie wynagrodzenia lub innych należności pieniężnych "
            "Wierzycielowi przysługują odsetki ustawowe za opóźnienie w transakcjach handlowych "
            "(bez zastrzegania kary umownej za zobowiązanie pieniężne). Kary umowne mogą być "
            "zastrzegane wyłącznie na wypadek niewykonania lub nienależytego wykonania zobowiązań niepieniężnych."
        ),
        extra_forbidden_redline_patterns=(
            r"kar[ayęą]\s+umown.{0,60}(zapłat|płatnoś|pieniężn|faktur|czynsz|rat)",
        ),
    ),
    "KC_473_WINY_UMYSLNEJ": RuleSpec(
        rule_id="KC_473_WINY_UMYSLNEJ",
        name="Wyłączenie odpowiedzialności za szkodę umyślną",
        legal_basis="Art. 473 § 2 k.c.",
        domain="B2B / Kodeks cywilny",
        statute_summary=(
            "Art. 473 § 2 KC: Nieważne jest zastrzeżenie, iż dłużnik nie będzie odpowiedzialny "
            "za szkodę, którą może wyrządzić wierzycielowi umyślnie."
        ),
        eval_mode="LOGIC",
        severity="KRYTYCZNE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="wylaczenie_odpowiedzialnosci_za_szkode",
                var_type="tribool",
                description="czy klauzula wyłącza lub znosi odpowiedzialność odszkodowawczą dłużnika",
                missing_question="Czy intencją stron jest wyłączenie odpowiedzialności odszkodowawczej za niewykonanie umowy?",
            ),
            VariableSpec(
                name="obejmuje_wine_umyslna",
                var_type="tribool",
                description="czy wyłączenie obejmuje szkodę wyrządzoną umyślnie / z winy umyślnej / celowo (uwaga: jeśli klauzula zastrzega, że ograniczenie NIE dotyczy winy umyślnej, wartość to 'nie')",
                missing_question="Czy klauzula ograniczenia/wyłączenia odpowiedzialności jednoznacznie wyłącza ze swojego zakresu szkody wyrządzone z winy umyślnej?",
            ),
        ),
        keyword_patterns=(
            r"\bwin[ayęą]\s+umyśln",
            r"\bumyślni[ea]\b",
            r"\bcelow(ego|ym|e)\s+(działani|wyrządzeni)",
            r"\b(wyłącz|znosi|ogranicz|zrzek).{0,60}\bodpowiedzialnoś",
            r"\bnie\s+ponosi\s+(żadnej\s+)?odpowiedzialnoś",
            r"\bbez\s+względu\s+na\s+stopień\s+zawinieni",
        ),
        safe_template=(
            "Ograniczenia lub wyłączenia odpowiedzialności odszkodowawczej Stron wynikające "
            "z niniejszej Umowy nie mają zastosowania do szkód wyrządzonych z winy umyślnej "
            "(art. 473 § 2 k.c.)."
        ),
        extra_forbidden_redline_patterns=(
            r"nie\s+ponosi.{0,40}umyśln",
            r"wyłącz.{0,40}umyśln",
        ),
    ),
    "TERMINY_ZAPLATY_B2B_60_DNI": RuleSpec(
        rule_id="TERMINY_ZAPLATY_B2B_60_DNI",
        name="Termin zapłaty powyżej 60 dni (transakcja asymetryczna MŚP -> duży)",
        legal_basis="Art. 7 ust. 2a ustawy o przeciwdziałaniu nadmiernym opóźnieniom w transakcjach handlowych",
        domain="B2B / Terminy zapłaty",
        statute_summary=(
            "Art. 7 ust. 2a ustawy o terminach zapłaty w transakcjach handlowych: W transakcjach asymetrycznych, "
            "w których dłużnikiem jest duży przedsiębiorca, a wierzycielem mikro-, mały lub średni przedsiębiorca (MŚP), "
            "termin zapłaty określony w umowie nie może przekraczać 60 dni od dnia doręczenia faktury lub rachunku."
        ),
        eval_mode="NUMERIC",
        severity="WYSOKIE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="wierzyciel_msp_dluznik_duzy",
                var_type="tribool",
                description="czy z umowy (lub komparycji) wynika, że wierzyciel jest MŚP, a dłużnik dużym przedsiębiorcą; jeśli brak informacji o statusie stron, zwróć 'brak_danych'",
                missing_question="Jaki jest status wielkości stron (czy wierzyciel jest MŚP, a dłużnik dużym przedsiębiorcą w rozumieniu ustawy o przeciwdziałaniu nadmiernym opóźnieniom)?",
            ),
            VariableSpec(
                name="termin_zaplaty_dni",
                var_type="opt_int",
                description="termin zapłaty faktury/wynagrodzenia w dniach (np. 30, 60, 90; -1 jeśli nie podano liczby dni)",
                missing_question="Ile dokładnie dni wynosi termin zapłaty faktury liczony od jej doręczenia?",
            ),
        ),
        keyword_patterns=(
            r"\btermin(ie|u|y)?\s+(zapłat|płatnoś|uregulowani)",
            r"\b(płatn[ae]|zapłat[ay]|ureguluj|opłaci).{0,50}\b\d+\s*dni",
            r"\bfaktur[ayę].{0,60}\b\d+\s*dni",
            r"\bduż(y|ego|ym)\s+przedsiębiorc",
            r"\bmśp\b",
        ),
        safe_template=(
            "Wynagrodzenie będzie płatne przelewem na rachunek bankowy Wykonawcy w terminie "
            "nie dłuższym niż 60 dni od dnia doręczenia prawidłowo wystawionej faktury VAT "
            "(zgodnie z art. 7 ust. 2a ustawy o przeciwdziałaniu nadmiernym opóźnieniom w transakcjach handlowych)."
        ),
    ),
    "PA_53_POLA_EKSPLOATACJI": RuleSpec(
        rule_id="PA_53_POLA_EKSPLOATACJI",
        name="Przeniesienie praw autorskich bez wskazania pól eksploatacji",
        legal_basis="Art. 41 ust. 2 i art. 53 ustawy o prawie autorskim i prawach pokrewnych",
        domain="B2B / IT / Prawo autorskie",
        statute_summary=(
            "Art. 41 ust. 2 i art. 53 PrAut: Umowa o przeniesienie autorskich praw majątkowych wymaga formy pisemnej "
            "pod rygorem nieważności oraz wyraźnego wymienienia pól eksploatacji (samo sformułowanie 'wszelkie pola eksploatacji' bez ich wyliczenia jest wadliwe)."
        ),
        eval_mode="LOGIC",
        severity="KRYTYCZNE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="przeniesienie_praw_autorskich",
                var_type="tribool",
                description="czy klauzula dotyczy przeniesienia autorskich praw majątkowych",
                missing_question="Czy intencją stron jest przeniesienie autorskich praw majątkowych czy udzielenie licencji?",
            ),
            VariableSpec(
                name="wymieniono_pola_eksploatacji",
                var_type="tribool",
                description="czy w klauzuli wyraźnie wyliczono konkretne pola eksploatacji (np. utrwalanie, zwielokrotnianie, wprowadzanie do obrotu, rozpowszechnianie); ogólnik 'wszystkie znane pola' bez listy oznacza 'nie'",
                missing_question="Czy konkretne pola eksploatacji zostały wyliczone w innym paragrafie lub załączniku do umowy?",
            ),
        ),
        keyword_patterns=(
            r"\bprzeniesieni[ea]\s+(wszelkich\s+|całości\s+)?(autorskich\s+)?praw",
            r"\bprzenosi\s+na\s+.{0,60}praw[a]?\s+(majątkow|autorsk)",
            r"\bpol(a|ach|u|om)\s+eksploatacji",
            r"\bautorskie\s+prawa\s+majątkowe.{0,60}(przenos|nabyc|przejści)",
        ),
        safe_template=(
            "Wykonawca przenosi na Zamawiającego, w formie pisemnej pod rygorem nieważności, "
            "autorskie prawa majątkowe do Utworów na następujących polach eksploatacji: "
            "1) w zakresie utrwalania i zwielokrotniania Utworu – wytwarzanie określoną techniką egzemplarzy Utworu, "
            "w tym techniką cyfrową; 2) w zakresie obrotu oryginałem albo egzemplarzami – wprowadzanie do obrotu, "
            "użyczenie lub najem; 3) w zakresie rozpowszechniania – publiczne udostępnianie Utworu w taki sposób, "
            "aby każdy mógł mieć do niego dostęp w miejscu i w czasie przez siebie wybranym, a w przypadku programów "
            "komputerowych również na polach z art. 74 ust. 4 PrAut."
        ),
    ),
    "PA_68_WYPOWIEDZENIE_LICENCJI": RuleSpec(
        rule_id="PA_68_WYPOWIEDZENIE_LICENCJI",
        name="Całkowity zakaz wypowiedzenia bezterminowej licencji wyłącznej",
        legal_basis="Art. 68 ust. 1 ustawy o prawie autorskim i prawach pokrewnych",
        domain="B2B / IT / Prawo autorskie",
        statute_summary=(
            "Art. 68 ust. 1 PrAut: Jeżeli umowa nie stanowi inaczej, a licencję udzielono na czas nieoznaczony, "
            "twórca może ją wypowiedzieć z zachowaniem terminów umownych, a w ich braku na rok naprzód na koniec roku kalendarzowego. "
            "Całkowity, bezwzględny zakaz wypowiedzenia bezterminowej licencji wyłącznej (zrzeczenie się prawa wypowiedzenia na zawsze) jest niedopuszczalny."
        ),
        eval_mode="LOGIC",
        severity="WYSOKIE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="licencja_wylaczna_czas_nieoznaczony",
                var_type="tribool",
                description="czy klauzula dotyczy licencji wyłącznej udzielonej na czas nieoznaczony / bezterminowo",
                missing_question="Czy udzielana licencja ma charakter wyłączny i została zawarta na czas nieoznaczony?",
            ),
            VariableSpec(
                name="calkowity_zakaz_wypowiedzenia",
                var_type="tribool",
                description="czy klauzula całkowicie zakazuje wypowiedzenia licencji lub zrzeka się prawa do jej wypowiedzenia (jeśli przewiduje termin wypowiedzenia np. 12 miesięcy lub rok, to 'nie')",
                missing_question="Czy umowa przewiduje umowny termin wypowiedzenia licencji udzielonej na czas nieoznaczony?",
            ),
        ),
        keyword_patterns=(
            r"\blicencj[aięą]",
            r"\bnieodwołaln[aeą]\s+licencj",
            r"\blicencj.{0,80}(wypowiedzeni|czas\s+nieoznaczon|bezterminow|zrzeka)",
        ),
        safe_template=(
            "Licencja wyłączna udzielona na czas nieoznaczony może zostać wypowiedziana przez każdą ze Stron "
            "z zachowaniem umownego terminu wypowiedzenia wynoszącego 12 miesięcy, ze skutkiem na koniec roku "
            "kalendarzowego (zgodnie z art. 68 ust. 1 ustawy o prawie autorskim i prawach pokrewnych)."
        ),
    ),
    "AI_ACT_B2B_LOGI": RuleSpec(
        rule_id="AI_ACT_B2B_LOGI",
        name="Wyłączenie odpowiedzialności za logi systemu AI wysokiego ryzyka",
        legal_basis="Art. 12 i art. 25 rozporządzenia (UE) 2024/1689 (AI Act)",
        domain="B2B / IT / AI Act",
        statute_summary=(
            "Art. 12 i art. 25 AI Act: Systemy AI wysokiego ryzyka muszą umożliwiać automatyczne rejestrowanie zdarzeń (logów) "
            "przez cały okres ich działania. Strony nie mogą umownie wyłączyć ustawowej odpowiedzialności dostawcy/operatora za prowadzenie i przechowywanie logów."
        ),
        eval_mode="LOGIC",
        severity="KRYTYCZNE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="system_ai_wysokiego_ryzyka",
                var_type="tribool",
                description="czy klauzula (lub umowa) dotyczy systemu AI wysokiego ryzyka w rozumieniu AI Act",
                missing_question="Czy dostarczany lub wdrażany system AI kwalifikuje się jako system AI wysokiego ryzyka (Załącznik III / art. 6 AI Act)?",
            ),
            VariableSpec(
                name="wylaczono_odpowiedzialnosc_za_logi",
                var_type="tribool",
                description="czy klauzula wyłącza obowiązek lub odpowiedzialność za automatyczne rejestrowanie/przechowywanie logów systemowych",
                missing_question="Czy dostawca zapewnia automatyczne rejestrowanie zdarzeń (logów) zgodnie z art. 12 AI Act?",
            ),
        ),
        keyword_patterns=(
            r"\blog(i|ów|ach|owania|owaniem)\b.{0,80}\b(ai|sztuczn|system|ryzyk|odpowiedzialnoś)",
            r"\bsystem(u|ów|em)?\s+ai\b",
            r"\bwysokiego\s+ryzyka\b",
            r"\bai\s*act\b",
            r"\brejestrowani[ea]\s+zdarzeń",
        ),
        safe_template=(
            "Dostawca zapewnia, że system AI wysokiego ryzyka posiada techniczne możliwości automatycznego "
            "rejestrowania zdarzeń (logów) przez cały cykl jego działania oraz ponosi odpowiedzialność za "
            "zgodność mechanizmu logowania z wymogami art. 12 i art. 25 rozporządzenia (UE) 2024/1689 (AI Act)."
        ),
    ),
    "AI_ACT_50_DEEPFAKE_OZNACZENIE": RuleSpec(
        rule_id="AI_ACT_50_DEEPFAKE_OZNACZENIE",
        name="Zwolnienie z obowiązku oznaczania treści syntetycznych / deepfake",
        legal_basis="Art. 50 rozporządzenia (UE) 2024/1689 (AI Act)",
        domain="B2B / IT / AI Act",
        statute_summary=(
            "Art. 50 AI Act: Dostawcy i podmioty stosujące systemy AI generujące treści syntetyczne (audio, obrazy, wideo, tekst typu deepfake) "
            "mają obowiązek oznaczania ich w formacie nadającym się do odczytu maszynowego jako wygenerowanych lub zmanipulowanych przez AI. "
            "Umowne zwolnienie z tego obowiązku jest niezgodne z prawem."
        ),
        eval_mode="LOGIC",
        severity="WYSOKIE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="generowanie_tresci_syntetycznych_ai",
                var_type="tribool",
                description="czy klauzula dotyczy generowania treści syntetycznych / deepfake / obrazów / audio / wideo przez AI",
                missing_question="Czy w ramach umowy generowane są treści syntetyczne (obraz, dźwięk, wideo, deepfake) podlegające art. 50 AI Act?",
            ),
            VariableSpec(
                name="zwolnienie_z_obowiazku_oznaczania",
                var_type="tribool",
                description="czy klauzula zwalnia z obowiązku oznaczania lub ujawniania, że treść została wygenerowana przez AI (znak wodny, metadane)",
                missing_question="Czy treści generowane przez AI są oznaczane w formacie nadającym się do odczytu maszynowego zgodnie z art. 50 AI Act?",
            ),
        ),
        keyword_patterns=(
            r"\bdeepfake",
            r"\btreści\s+syntetyczn",
            r"\bgenerowan(e|ych|ia)\s+przez\s+(ai|sztuczną)",
            r"\boznaczani[aeu]\s+(treści|materiałów|obraz|wideo|audio)",
            r"\bznak(ów|u|i)\s+wodn",
            r"\bart\.?\s*50\s+ai\s*act",
        ),
        safe_template=(
            "Wszelkie treści syntetyczne (w tym obrazy, dźwięk, wideo oraz materiały typu deepfake) "
            "generowane lub manipulowane przy użyciu systemów AI będą wyraźnie oznaczane w formacie "
            "nadającym się do odczytu maszynowego jako wygenerowane przez sztuczną inteligencję, "
            "zgodnie z obowiązkami przejrzystości wynikającymi z art. 50 rozporządzenia (UE) 2024/1689 (AI Act)."
        ),
    ),
    # =========================================================================
    # RODO / DPA (często element umów IT / SaaS!)
    # =========================================================================
    "RODO_28_PODPOWIERZENIE": RuleSpec(
        rule_id="RODO_28_PODPOWIERZENIE",
        name="Dalsze powierzenie przetwarzania danych bez zgody administratora",
        legal_basis="Art. 28 ust. 2 RODO",
        domain="RODO / DPA",
        statute_summary=(
            "Art. 28 ust. 2 RODO: Podmiot przetwarzający nie korzysta z usług innego podmiotu przetwarzającego "
            "(podpowierzenie / subprocesor) bez uprzedniej szczegółowej lub ogólnej pisemnej zgody administratora."
        ),
        eval_mode="LOGIC",
        severity="KRYTYCZNE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="dalsze_powierzenie_danych",
                var_type="tribool",
                description="czy klauzula przewiduje możliwość dalszego powierzenia przetwarzania danych osobowych podwykonawcom/subprocesorom",
                missing_question="Czy Procesor zamierza korzystać z podwykonawców przetwarzających dane osobowe (subprocesorów)?",
            ),
            VariableSpec(
                name="zgoda_administratora",
                var_type="tribool",
                description="czy wymagana jest uprzednia pisemna (szczegółowa lub ogólna) zgoda Administratora na dalsze powierzenie; jeśli klauzula wyłącza wymóg zgody, wartość to 'nie'",
                missing_question="Czy w umowie powierzenia (DPA) uregulowano wymóg uprzedniej pisemnej zgody Administratora na podpowierzenie?",
            ),
        ),
        keyword_patterns=(
            r"\bpodpowierzeni",
            r"\bdalsz(e|ego|ym)\s+powierzeni",
            r"\bsubprocesor",
            r"\bpodwykonawc.{0,60}danych\s+osobow",
            r"\bprzetwarzani[ea]\s+danych\s+osobow.{0,60}(osob[yo]\s+trzeci|podwykonawc|inny\s+podmiot)",
        ),
        safe_template=(
            "Podmiot przetwarzający może powierzyć dane osobowe do dalszego przetwarzania innemu podmiotowi "
            "przetwarzającemu (podpowierzenie) wyłącznie po uzyskaniu uprzedniej szczegółowej lub ogólnej "
            "pisemnej zgody Administratora, zgodnie z art. 28 ust. 2 RODO."
        ),
    ),
    "RODO_33_ZGLOSZENIE_72H": RuleSpec(
        rule_id="RODO_33_ZGLOSZENIE_72H",
        name="Przekroczenie terminu 72 godzin na zgłoszenie naruszenia danych",
        legal_basis="Art. 33 ust. 1 RODO",
        domain="RODO / DPA",
        statute_summary=(
            "Art. 33 ust. 1 RODO: W przypadku naruszenia ochrony danych osobowych administrator bez zbędnej zwłoki – "
            "w miarę możliwości nie później niż w terminie 72 godzin po stwierdzeniu naruszenia – zgłasza je organowi nadzorczemu. "
            "Termin umowny przekraczający 72 godziny uniemożliwia dochowanie wymogu ustawowego."
        ),
        eval_mode="NUMERIC",
        severity="WYSOKIE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="limit_czasu_zgloszenia_godziny",
                var_type="opt_int",
                description="maksymalny czas na zgłoszenie naruszenia ochrony danych przeliczony na GODZINY (np. 24, 48, 72, 96; 5 dni = 120; -1 jeśli nie podano czasu)",
                missing_question="Jaki maksymalny termin (w godzinach) ma Procesor na zgłoszenie naruszenia ochrony danych Administratorowi?",
            ),
        ),
        keyword_patterns=(
            r"\bnaruszeni[aeu]\s+ochrony\s+danych",
            r"\bincydent.{0,60}(danych|rodo|puodo|uodo)",
            r"\bzgłoszeni[ea]\s+naruszeni",
            r"\b72\s*(godzin|h)\b",
            r"\borgan(owi|u)?\s+nadzorcz",
        ),
        safe_template=(
            "Podmiot przetwarzający zobowiązuje się zgłosić Administratorowi każde stwierdzone naruszenie "
            "ochrony danych osobowych bez zbędnej zwłoki, nie później jednak niż w terminie 24 godzin od "
            "jego stwierdzenia, tak aby umożliwić Administratorowi wywiązanie się z ustawowego terminu "
            "72 godzin na zgłoszenie organowi nadzorczemu (art. 33 ust. 1 RODO)."
        ),
        extra_forbidden_redline_patterns=(
            r"nie\s+krótszym\s+niż\s+72",
            r"powyżej\s+72\s*(godzin|h)",
        ),
    ),
    # =========================================================================
    # KODEKS PRACY
    # =========================================================================
    "KP_36_WYPOWIEDZENIE": RuleSpec(
        rule_id="KP_36_WYPOWIEDZENIE",
        name="Skrócenie ustawowego okresu wypowiedzenia umowy o pracę",
        legal_basis="Art. 36 § 1 k.p.",
        domain="Kodeks pracy",
        statute_summary=(
            "Art. 36 § 1 KP: Okres wypowiedzenia umowy o pracę zależy od okresu zatrudnienia u danego pracodawcy: "
            "poniżej 6 miesięcy -> 2 tygodnie; co najmniej 6 miesięcy -> 1 miesiąc (4 tygodnie); "
            "co najmniej 3 lata (36 miesięcy) -> 3 miesiące (12 tygodni). Umowne skrócenie tego okresu na niekorzyść pracownika jest nieważne."
        ),
        eval_mode="NUMERIC",
        severity="WYSOKIE",
        priority_b2b=False,
        variables=(
            VariableSpec(
                name="staz_miesiecy",
                var_type="opt_int",
                description="staż pracy pracownika u danego pracodawcy w MIESIĄCACH (np. 3 lata = 36; -1 jeśli staż nie wynika z tekstu umowy)",
                missing_question="Jaki jest łączny staż pracy Pracownika u danego Pracodawcy (w miesiącach), w tym okresy wcześniejszego zatrudnienia?",
            ),
            VariableSpec(
                name="okres_wypowiedzenia_tygodnie",
                var_type="opt_int",
                description="okres wypowiedzenia określony w umowie przeliczony na TYGODNIE (1 miesiąc = 4, 3 miesiące = 12; -1 jeśli nie podano)",
                missing_question="Jaki dokładnie okres wypowiedzenia umowy o pracę przewidziano w umowie?",
            ),
        ),
        keyword_patterns=(
            r"\bokres(ie|u|em)?\s+wypowiedzeni.{0,80}(pracownik|pracodawc|umow[ay]\s+o\s+prac)",
            r"\bwypowiedzeni[ae]\s+umowy\s+o\s+prac",
            r"\bstaż(u|em)?\s+(pracy|zakładow)",
            r"\b(stosunek|stosunku)\s+pracy.{0,60}wypowiedzeni",
        ),
        safe_template=(
            "Okres wypowiedzenia umowy o pracę odpowiada minimalnym okresom ustawowym wynikającym "
            "z art. 36 § 1 Kodeksu pracy i wynosi: 2 tygodnie przy zatrudnieniu krótszym niż 6 miesięcy, "
            "1 miesiąc przy zatrudnieniu trwającym co najmniej 6 miesięcy oraz 3 miesiące przy zatrudnieniu "
            "trwającym co najmniej 3 lata."
        ),
    ),
    "KP_151_NADGODZINY_NOC": RuleSpec(
        rule_id="KP_151_NADGODZINY_NOC",
        name="Zaniżony dodatek za pracę w godzinach nadliczbowych w nocy",
        legal_basis="Art. 151^1 § 1 k.p.",
        domain="Kodeks pracy",
        statute_summary=(
            "Art. 151(1) § 1 KP: Za pracę w godzinach nadliczbowych przypadających w nocy, w niedziele i święta "
            "przysługuje dodatek w wysokości co najmniej 100% wynagrodzenia."
        ),
        eval_mode="NUMERIC",
        severity="WYSOKIE",
        priority_b2b=False,
        variables=(
            VariableSpec(
                name="praca_nadliczbowa_w_nocy",
                var_type="tribool",
                description="czy klauzula dotyczy pracy w godzinach nadliczbowych w porze nocnej",
                missing_question="Czy postanowienie dotyczy pracy w godzinach nadliczbowych w porze nocnej (art. 151^1 § 1 k.p.)?",
            ),
            VariableSpec(
                name="dodatek_procent",
                var_type="opt_int",
                description="wysokość dodatku do wynagrodzenia wyrażona w procentach (np. 50, 80, 100; -1 jeśli nie podano)",
                missing_question="Jaka dokładnie procentowa stawka dodatku przysługuje za nadgodziny w porze nocnej?",
            ),
        ),
        keyword_patterns=(
            r"\bnadgodzin.{0,60}noc",
            r"\bgodzin(ach|y)\s+nadliczbow.{0,60}noc",
            r"\bporze\s+nocnej.{0,60}(nadliczbow|dodatek)",
            r"\bpraca\s+nadliczbowa.{0,60}noc",
        ),
        safe_template=(
            "Za pracę w godzinach nadliczbowych przypadających w porze nocnej Pracownikowi przysługuje, "
            "oprócz normalnego wynagrodzenia, dodatek w wysokości 100% wynagrodzenia, zgodnie z art. 151^1 § 1 Kodeksu pracy."
        ),
    ),
    "KP_101_ZAKAZ_KONKURENCJI": RuleSpec(
        rule_id="KP_101_ZAKAZ_KONKURENCJI",
        name="Zaniżone odszkodowanie za zakaz konkurencji po ustaniu stosunku pracy",
        legal_basis="Art. 101^2 § 3 k.p.",
        domain="Kodeks pracy",
        statute_summary=(
            "Art. 101(2) § 3 KP: Odszkodowanie za zakaz konkurencji po ustaniu stosunku pracy nie może być niższe "
            "od 25% wynagrodzenia otrzymanego przez pracownika przed ustaniem stosunku pracy przez okres odpowiadający okresowi obowiązywania zakazu konkurencji."
        ),
        eval_mode="NUMERIC",
        severity="WYSOKIE",
        priority_b2b=False,
        variables=(
            VariableSpec(
                name="zakaz_konkurencji_po_ustaniu_zatrudnienia",
                var_type="tribool",
                description="czy klauzula dotyczy zakazu konkurencji obowiązującego pracownika PO ustaniu stosunku pracy",
                missing_question="Czy zakaz konkurencji dotyczy stosunku pracy (Kodeks pracy) i obowiązuje po jego ustaniu?",
            ),
            VariableSpec(
                name="odszkodowanie_procent_wynagrodzenia",
                var_type="opt_int",
                description="wysokość odszkodowania karencyjnego jako procent poprzedniego wynagrodzenia (np. 15, 20, 25; -1 jeśli nie podano)",
                missing_question="Jaki procent dotychczasowego wynagrodzenia stanowi odszkodowanie za zakaz konkurencji po ustaniu stosunku pracy?",
            ),
        ),
        keyword_patterns=(
            r"\bzakaz(u|em|ie)?\s+konkurencji.{0,80}(ustani|rozwiązani|zakończeni|karencyjn|odszkodowani)",
            r"\bodszkodowani[ea]\s+karencyjn",
            r"\bdziałalnoś(ci|ć)\s+konkurencyjn.{0,80}(pracownik|zatrudnieni|stosunku\s+pracy)",
        ),
        safe_template=(
            "Z tytułu przestrzegania zakazu konkurencji po ustaniu stosunku pracy Pracodawca wypłacać będzie "
            "Pracownikowi odszkodowanie w wysokości nie niższej niż 25% wynagrodzenia otrzymanego przez "
            "Pracownika przed ustaniem stosunku pracy przez okres odpowiadający okresowi obowiązywania zakazu konkurencji "
            "(art. 101^2 § 3 Kodeksu pracy)."
        ),
    ),
    # =========================================================================
    # ROZSZERZONY KATALOG B2B / IT / SaaS / UOKiK
    # =========================================================================
    "TERMINY_ZAKAZ_CESJI_MSP": RuleSpec(
        rule_id="TERMINY_ZAKAZ_CESJI_MSP",
        name="Bezwzględny zakaz cesji wierzytelności wobec wierzyciela MŚP",
        legal_basis="Art. 9a ustawy o przeciwdziałaniu nadmiernym opóźnieniom w transakcjach handlowych",
        domain="B2B / Terminy zapłaty",
        statute_summary=(
            "Art. 9a ustawy o przeciwdziałaniu nadmiernym opóźnieniom: W transakcji asymetrycznej, "
            "w której dłużnikiem jest duży przedsiębiorca, a wierzycielem MŚP, zastrzeżenie umowne wyłączające "
            "albo ograniczające prawo wierzyciela do przelewu (cesji) wierzytelności jest bezskuteczne, "
            "jeżeli zapłata nie nastąpiła w terminie określonym w umowie."
        ),
        eval_mode="LOGIC",
        severity="WYSOKIE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="wierzyciel_msp_dluznik_duzy",
                var_type="tribool",
                description="czy wierzyciel jest MŚP, a dłużnik dużym przedsiębiorcą (jeśli brak danych w umowie -> 'brak_danych')",
                missing_question="Czy wierzyciel posiada status MŚP, a dłużnik status dużego przedsiębiorcy (co powoduje bezskuteczność zakazu cesji po terminie płatności z art. 9a)?",
            ),
            VariableSpec(
                name="zakaz_cesji_bez_wyjatku_opoznienia",
                var_type="tribool",
                description="czy klauzula zakazuje lub uzależnia od zgody dłużnika przelew (cesję) wierzytelności pieniężnych bez zastrzeżenia wyjątku dla przeterminowanych należności z art. 9a",
                missing_question="Czy umowny zakaz cesji wyłącza spod swojego zakresu wierzytelności przeterminowane (art. 9a)?",
            ),
        ),
        keyword_patterns=(
            r"\bzakaz\w*\s+(przelewu|cesji)",
            r"\b(przelew|cesj[aięą])\s+wierzytelnoś.{0,80}(zgod[ayę]|zakaz|wyłącz|nie\s+może)",
            r"\bnie\s+może\s+(przenieść|przelewać|dokonać\s+cesji).{0,50}wierzytelnoś",
        ),
        safe_template=(
            "Przelew (cesja) wierzytelności wynikających z niniejszej Umowy wymaga uprzedniej pisemnej zgody "
            "drugiej Strony, przy czym ograniczenie to nie ma zastosowania do wierzytelności pieniężnych, "
            "których zapłata nie nastąpiła w terminie określonym w Umowie, zgodnie z art. 9a ustawy "
            "o przeciwdziałaniu nadmiernym opóźnieniom w transakcjach handlowych."
        ),
    ),
    "PA_74_PRAWA_ZALEZNE_IT": RuleSpec(
        rule_id="PA_74_PRAWA_ZALEZNE_IT",
        name="Przeniesienie praw do oprogramowania z wyłączeniem praw zależnych",
        legal_basis="Art. 46 i art. 74 ust. 4 pkt 2 ustawy o prawie autorskim i prawach pokrewnych",
        domain="B2B / IT / Prawo autorskie",
        statute_summary=(
            "Art. 46 i art. 74 ust. 4 pkt 2 PrAut: Samo przeniesienie autorskich praw majątkowych do programu komputerowego "
            "lub kodu źródłowego nie przenosi automatycznie prawa do zezwalania na wykonywanie praw zależnych (modyfikacje, rozwój kodu). "
            "Wyłączenie lub brak przeniesienia prawa do wykonywania praw zależnych stanowi krytyczne ryzyko dla Zamawiającego IT."
        ),
        eval_mode="LOGIC",
        severity="WYSOKIE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="dotyczy_oprogramowania_lub_kodu",
                var_type="tribool",
                description="czy klauzula dotyczy przeniesienia praw do oprogramowania, programu komputerowego lub kodu źródłowego",
                missing_question="Czy przedmiotem przeniesienia praw jest program komputerowy / kod źródłowy wymagający późniejszych modyfikacji?",
            ),
            VariableSpec(
                name="wylaczono_prawa_zalezne",
                var_type="tribool",
                description="czy klauzula wyłącza lub odmawia Zamawiającemu prawa do wykonywania praw zależnych (modyfikacji, tłumaczenia, przeróbek kodu); jeśli przyznaje prawa zależne, wartość to 'nie'",
                missing_question="Czy Zamawiający uzyskuje prawo do wykonywania i zezwalania na wykonywanie praw zależnych (modyfikacja i rozwój kodu źródłowego)?",
            ),
        ),
        keyword_patterns=(
            r"\bpraw(a|ach|om)?\s+zależn",
            r"\bkod(u|em)?\s+źródłow.{0,80}(modyfik|przerób|zależn|praw)",
            r"\bprogram(u|ów)?\s+komputerow.{0,80}(modyfik|zależn|przerób)",
        ),
        safe_template=(
            "W ramach wynagrodzenia Wykonawca przenosi na Zamawiającego także wyłączne prawo do zezwalania na "
            "wykonywanie autorskich praw zależnych do programu komputerowego i kodu źródłowego, w tym prawo do "
            "dokonywania tłumaczeń, przystosowywania, zmian układu oraz wszelkich innych modyfikacji i rozwoju "
            "oprogramowania (art. 46 i art. 74 ust. 4 pkt 2 PrAut)."
        ),
    ),
    "UOKIK_385_JEDNOSTRONNA_ZMIANA": RuleSpec(
        rule_id="UOKIK_385_JEDNOSTRONNA_ZMIANA",
        name="Jednostronna zmiana umowy / cennika bez ważnej przyczyny (klauzula abuzywna)",
        legal_basis="Art. 385^3 pkt 10 (w zw. z art. 385^5) k.c. — rejestr klauzul niedozwolonych UOKiK",
        domain="UOKiK / SaaS / JDG",
        statute_summary=(
            "Art. 385^3 pkt 10 k.c.: Niedozwolonym postanowieniem umownym (stosowanym w relacjach z konsumentami "
            "oraz przedsiębiorcami JDG na prawach konsumenta z art. 385^5 k.c.) jest klauzula uprawniająca kontrahenta "
            "do jednostronnej zmiany umowy lub cennika bez ważnej przyczyny wskazanej w umowie."
        ),
        eval_mode="LOGIC",
        severity="WYSOKIE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="jednostronna_zmiana_umowy_lub_cennika",
                var_type="tribool",
                description="czy klauzula daje jednej stronie prawo do jednostronnej zmiany regulaminu, umowy lub cennika",
                missing_question="Czy dostawca zastrzega sobie prawo do jednostronnej zmiany warunków umowy lub cennika w trakcie jej obowiązywania?",
            ),
            VariableSpec(
                name="wskazano_wazne_przyczyny_i_wypowiedzenie",
                var_type="tribool",
                description="czy klauzula wskazuje konkretny katalog ważnych przyczyn zmiany ORAZ daje drugiej stronie prawo wypowiedzenia bez kar; 'w dowolnym czasie bez podania przyczyny' oznacza 'nie'",
                missing_question="Czy umowa zawiera zamknięty katalog ważnych przyczyn zmiany oraz prawo klienta do bezkosztowego wypowiedzenia (istotne przy B2C i JDG z art. 385^5 k.c.)?",
            ),
        ),
        keyword_patterns=(
            r"\bjednostronn(ej|ie|ą|e)\s+zmian",
            r"\bzmian[ayę]\s+(regulaminu|cennika|umowy|opłat).{0,70}(dowoln|każd(ym|ej)\s+chwil|bez\s+podania|według\s+własnego|zastrzega\s+sobie\s+prawo)",
            r"\bzastrzega\s+sobie\s+prawo\s+do\s+zmian",
        ),
        safe_template=(
            "Dostawca może dokonać zmiany Regulaminu lub Cennika wyłącznie z ważnych przyczyn wskazanych w Umowie "
            "(zmiana przepisów prawa, zmiana zakresu technicznego usługi, wzrost kosztów infrastruktury powyżej wskaźnika inflacji GUS), "
            "informując Klienta z co najmniej 30-dniowym wyprzedzeniem. Klient ma prawo wypowiedzieć Umowę przed wejściem zmian w życie bez ponoszenia jakichkolwiek kar."
        ),
    ),
    "UOKIK_385_AUTO_PRZEDLUZENIE": RuleSpec(
        rule_id="UOKIK_385_AUTO_PRZEDLUZENIE",
        name="Automatyczne przedłużenie umowy z rażąco krótkim oknem rezygnacji",
        legal_basis="Art. 385^3 pkt 18 (w zw. z art. 385^5) k.c. — rejestr klauzul niedozwolonych UOKiK",
        domain="UOKiK / SaaS / JDG",
        statute_summary=(
            "Art. 385^3 pkt 18 k.c.: Niedozwolonym postanowieniem umownym jest zastrzeżenie, że umowa zawarta na czas oznaczony "
            "ulega automatycznemu przedłużeniu, jeżeli termin na złożenie oświadczenia o nieprzedłużaniu jest rażąco krótki "
            "albo oświadczenie wymaga nieproporcjonalnie uciążliwej formy lub długiego wyprzedzenia bez przypomnienia."
        ),
        eval_mode="LOGIC",
        severity="SREDNIE",
        priority_b2b=True,
        variables=(
            VariableSpec(
                name="automatyczne_przedluzenie_na_czas_oznaczony",
                var_type="tribool",
                description="czy umowa na czas oznaczony ulega automatycznemu przedłużeniu na kolejny czas oznaczony (np. kolejny rok)",
                missing_question="Czy umowa przewiduje automatyczne odnowienie (auto-renewal) na kolejny okres zamknięty?",
            ),
            VariableSpec(
                name="razaco_utrudniona_rezygnacja",
                var_type="tribool",
                description="czy klauzula ustanawia rażąco krótkie okno na rezygnację, wyklucza rezygnację lub wymaga nieproporcjonalnych formalności (np. brak możliwości rezygnacji lub zaledwie 3 dni na decyzję)",
                missing_question="Czy klient (szczególnie JDG na prawach konsumenta) ma zapewniony rozsądny termin i prostą formę złożenia sprzeciwu wobec automatycznego przedłużenia?",
            ),
        ),
        keyword_patterns=(
            r"\bautomatyczn(ie|emu|ego|e)\s+przedłuż",
            r"\bauto-?renewal\b",
            r"\bprzedłuża\s+się\s+automatycznie",
            r"\bulega\s+przedłużeniu\s+na\s+kolejn",
        ),
        safe_template=(
            "Po upływie pierwotnego okresu obowiązywania Umowa przekształca się w umowę na czas nieoznaczony "
            "z możliwością wypowiedzenia przez każdą ze Stron z zachowaniem 1-miesięcznego okresu wypowiedzenia "
            "(albo ulega przedłużeniu na kolejny okres wyłącznie po uprzednim powiadomieniu Klienta z 30-dniowym wyprzedzeniem "
            "i zapewnieniu prostej, elektronicznej rezygnacji)."
        ),
    ),
}
