#set document(
  title: "Neuro-symboliczny audyt umów i trójwartościowa weryfikacja pełnych dokumentów dla prawa polskiego oraz AI Act bez ręcznego etykietowania danych",
  author: ("mgr inż. Paweł Włodarczyk",),
  keywords: ("AI w prawie", "neuro-symboliczna AI", "RLVR", "GRPO", "Bielik-4.5B", "Rules-as-Code", "logika Kleene'a", "AI Act", "GBNF", "prawo polskie")
)

#set page(
  paper: "a4",
  margin: (top: 1.75cm, bottom: 1.70cm, left: 1.95cm, right: 1.95cm),
  header: context {
    if here().page() > 1 [
      #set text(font: "Segoe UI", size: 7.7pt, fill: luma(105))
      #grid(
        columns: (auto, 1fr),
        align(left)[mgr inż. Paweł Włodarczyk (CodeWorks, codeworks-it.pl)],
        align(right)[Neuro-symboliczny audyt umów bez ręcznego etykietowania danych]
      )
      #v(-4pt)
      #line(length: 100%, stroke: 0.45pt + rgb("#cbd5e1"))
    ]
  },
  footer: context {
    set text(font: "Segoe UI", size: 7.8pt, fill: luma(105))
    align(center)[Strona #counter(page).display("1 z 1", both: true)]
  }
)

#set text(
  font: "Libertinus Serif",
  size: 9.6pt,
  lang: "pl",
  hyphenate: true,
  fill: rgb("#111827")
)

#set par(
  justify: true,
  leading: 0.56em,
  first-line-indent: 0pt,
  spacing: 0.62em
)

#show raw: set text(
  font: "Consolas",
  size: 8.3pt,
  fill: rgb("#1e3a5f")
)

#set math.equation(numbering: "(1)", supplement: [Wzór])
#show table: set par(justify: false)
#show table: set text(size: 8.4pt)

#show figure.caption: it => {
  set text(font: "Segoe UI", size: 8.1pt, fill: rgb("#334155"))
  set par(justify: false, leading: 0.46em)
  it
}

#set heading(numbering: "1.1.")
#show heading: it => {
  set text(font: "Segoe UI", weight: "bold", fill: rgb("#0f172a"))
  let num = if it.numbering != none [#counter(heading).display() #h(4pt)] else []
  if it.level == 1 {
    v(0.95em, weak: true)
    block(below: 0.45em, breakable: false, sticky: true)[
      #text(size: 11.4pt, fill: rgb("#1e3a5f"))[#num#it.body]
      #v(-5pt)
      #line(length: 100%, stroke: 0.6pt + rgb("#cbd5e1"))
    ]
  } else if it.level == 2 {
    v(0.70em, weak: true)
    block(below: 0.34em, breakable: false, sticky: true)[
      #text(size: 10.0pt, fill: rgb("#1e293b"))[#num#it.body]
    ]
  } else {
    v(0.55em, weak: true)
    block(below: 0.25em, breakable: false, sticky: true)[
      #text(size: 9.5pt, style: "italic")[#num#it.body]
    ]
  }
}

// Nagłówek artykułu
#block(width: 100%, breakable: false)[
  #line(length: 100%, stroke: 2.0pt + rgb("#1e3a5f"))
  #v(6pt)
  #text(font: "Segoe UI", size: 7.8pt, weight: "semibold", fill: rgb("#475569"), tracking: 0.5pt)[
    ARTYKUŁ BADAWCZY | NEURO-SYMBOLICZNA AI I PRAWO POLSKIE
  ]
  #v(3pt)
  #text(font: "Segoe UI", size: 14.5pt, weight: "bold", fill: rgb("#0f172a"))[
    #set par(justify: false, leading: 0.48em)
    Neuro-symboliczny audyt umów i trójwartościowa weryfikacja\
    pełnych dokumentów dla prawa polskiego oraz AI Act
  ]
  #v(6pt)
  #text(font: "Segoe UI", size: 11.0pt, weight: "semibold", fill: rgb("#1e3a5f"))[
    mgr inż. Paweł Włodarczyk
  ]
  #v(2pt)
  #text(font: "Segoe UI", size: 8.1pt, fill: rgb("#64748b"))[
    Niezależny badacz | CodeWorks (#raw("https://codeworks-it.pl")) | Kod i dane: #raw("https://github.com/empios/polish-neuro-symbolic-contract-auditor")
  ]
  #v(7pt)
  #block(
    width: 100%,
    fill: rgb("#f8fafc"),
    inset: (left: 11pt, right: 11pt, top: 8pt, bottom: 8pt),
    stroke: (left: 2.5pt + rgb("#1e3a5f"), rest: 0.5pt + rgb("#cbd5e1")),
    radius: (right: 3pt),
    [
      #text(font: "Segoe UI", weight: "bold", size: 8.8pt, fill: rgb("#1e3a5f"))[Streszczenie]
      #v(2pt)
      #set text(size: 8.85pt)
      #set par(justify: true, leading: 0.51em)
      Małe modele językowe (SLM) uruchamiane lokalnie ze względu na tajemnicę zawodową często odwracają kierunek nierówności liczbowych i gubią się w podwójnych zaprzeczeniach prawa stanowionego. Strojenie metodą uczenia ze wzmocnieniem na ocenach ludzi (RLHF) wymaga kosztownej pracy prawników i sprzyja temu, by model obchodził funkcję nagrody. Polski model `speakleash/Bielik-4.5B-v3.0-Instruct` (4-bitowa adaptacja QLoRA, $r=32, alpha=32$) połączono z deterministycznym kompilatorem ustawowym w Pythonie (`weryfikuj_przepis`). Kompilator daje weryfikowalną nagrodę w treningu DAPO-GRPO bez modelu krytyka i bez kary KL ($beta=0,0$, $G=4$, 150 kroków). Podczas wnioskowania w `llama.cpp` płaskie gramatyki GBNF budowane osobno dla każdej reguły usuwają błędy polskich znaków w kluczach JSON (50,0-54,2% wobec 100,0% poprawnych kluczy) bez błędów pamięci C++ przy schematach `$defs`. Na karcie RTX 3090 ($N=120$ przykładów z rozkładu treningowego i $N=48$ rozłącznych klauzul granicznych OOD) ograniczenia architektoniczne podniosły trafność hybrydową z 71,7% do 91,7% (test McNemara $p < 0,0001$). Krótkie strojenie GRPO przyspieszyło wnioskowanie 1,51 raza (1 488 ms wobec 2 243 ms, $p < 10^(-20)$) i podniosło zgodność prawną w audycie 96 klauzul zastępczych z 54,2% do 70,8% ($p = 0,34$). Druga część pracy rozszerza system z oceny pojedynczych zdań z zadaną regułą do pełnego lokalnego audytu wielostronicowych umów `DOCX` i `PDF` (16 reguł). Dodano dwuetapowy router wieloetykietowy, rozwiązywanie odesłań wewnątrzumownych (`§ X / ust. Y`), silną logikę trójwartościową Kleene'a $K_3$ dla brakujących faktów pozatekstowych (np. statusu MŚP czy stażu pracy) i pętlę weryfikacji zwrotnej `Verify-the-Redline`. Na 4 pełnych umowach testowych bez podawania `rule_id` router osiągnął 100,0% (22/22) czułości, a dokładność trójwartościowa wyniosła 90,9% (20/22). Na 4 autentycznych umowach publicznych z `gov.pl` (74 strony PDF, 528 jednostek, 167,3 s) system odfiltrował 88,6% neutralnego tekstu i zbił fałszywe naruszenia na 14-stronicowej umowie IT z 8 do 0. Test na 28 klauzulach konsumenckich ze zbioru `PAC / UOKiK` (40,0% czułości, 69,2% specyficzności) wyznaczył granice transferu dla ogólnych klauzul B2C i inwersji ról podmiotów.
      #v(3pt)
      #text(font: "Segoe UI", size: 8.0pt, fill: rgb("#334155"))[*Słowa kluczowe:* AI w prawie, neuro-symboliczna AI, RLVR, GRPO, Bielik-4.5B, logika Kleene'a, GBNF, prawo polskie, AI Act.]
    ]
  )
]

= Wstęp i motywacja badawcza

Automatyczna kontrola zgodności umów z prawem wymaga, by dokładnie sprawdzać warunki logiczne i progi liczbowe. Badania na angielskich zbiorach porównawczych LexGLUE @chalkidis2022lexglue i LegalBench @guha2023legalbench dowodzą, że modele neuronowe mylą się, gdy stosują normy prawne wieloetapowo. Duże modele chmurowe zdają ogólne egzaminy prawnicze @katz2024gpt4bar, ale wciąż brakuje odpowiedzi, jak radzą sobie lokalne modele przy ostrych limitach ustawowych.

O ważności klauzul w systemach prawa kontynentalnego rozstrzygają przepisy bezwzględnie obowiązujące (*ius cogens*). W Polsce tworzą je regulacje Kodeksu cywilnego (k.c.), Kodeksu pracy (k.p.) i Prawa autorskiego (PrAut). Równolegle obowiązują akty unijne: RODO @eu2016gdpr i rozporządzenie (UE) 2024/1689 (AI Act) @eu2024aiact. Przy audycie pojedynczego paragrafu często wystarczy sprawdzić konkretne liczby i wyjątki. Przykładem są termin 72 godzin na zgłoszenie naruszenia danych, dodatek minimum 100% za pracę w nocy, odszkodowanie co najmniej 25% za zakaz konkurencji po ustaniu stosunku pracy czy maksymalnie 60 dni na zapłatę faktury wystawionej przez mikro, małego lub średniego przedsiębiorcę (MŚP) wobec dużego dłużnika.

Radcowie prawni i adwokaci podlegają tajemnicy zawodowej, która w wielu sprawach uniemożliwia wysyłanie umów do zewnętrznych chmur AI. Stąd rośnie popyt na małe modele uruchamiane lokalnie, takie jak polski `speakleash/Bielik-4.5B-v3.0-Instruct` @ociepa2025bielik. Na polskich przepisach model tej wielkości popełnia jednak trzy charakterystyczne błędy:
1. Odwraca kierunek nierówności matematycznych i podwójne zaprzeczenia. Zdarza się, że zgłoszenie naruszenia RODO w 48 godzin uznaje za naruszenie wymogu 72 godzin albo gubi sens zwrotu _„wyłączenie ... nie ma zastosowania do szkody umyślnej”_.
2. Obchodzi funkcję nagrody, gdy redaguje klauzule zastępcze (Auto-Redlining). Przy prostej nagrodzie za długość (`min_length=20`) kopiował nielegalny zapis słowo w słowo @skalse2022defining. Gdy narzucono minimalną długość tekstu, dopisywał bezprawne zastrzeżenia umowne, takie jak _„chyba że strony uzgodnią inaczej na piśmie”_.
3. Przekręca nazwy pól JSON pod ogólną gramatyką GGML Backus-Naur Form (GBNF) `dict` w wersjach skwantyzowanych (`Q4_K_M` GGUF w `llama.cpp`) @willard2023efficient. Składnia JSON pozostaje poprawna, lecz w nazwach kluczy pojawiają się polskie znaki diakrytyczne albo literówki (`„dlznik”`, `„eksloatacji”`), które przerywają odczyt danych w Pythonie.

Żeby usunąć te usterki bez ręcznej pracy zespołu prawników nad etykietami, w prezentowanej architekturze rozdzielono dwa zadania (Rysunek 1, Algorytm 1). Model `Bielik-4.5B` czyta klauzulę i wydobywa zmienne stanu, a ocenę prawną liczy deterministyczny kompilator `weryfikuj_przepis` w Pythonie. Ten sam kompilator dostarcza później dokładnej nagrody w algorytmie GRPO @shao2024deepseekmath @deepseek2025r1.

= Przegląd literatury i luka badawcza

Model `Bielik v3 Small` (1,5B i 4,5B parametrów), wytrenowany przez Ociepę i współpracowników @ociepa2025bielik na 292 miliardach polskich tokenów z tokenizatorem APT4, pozwolił sprawnie przetwarzać polszczyznę. Razem z adaptacją niskorangową LoRA @hu2022lora i 4-bitową kwantyzacją NormalFloat QLoRA @dettmers2023qlora pozwala dostrajać modele na pojedynczym układzie GPU. Brakowało jednak badań sprawdzających, jak zachowuje się po kwantyzacji GGUF na kontynentalnych normach ustawowych.

Równolegle w pracach DeepSeekMath @shao2024deepseekmath i DeepSeek-R1 @deepseek2025r1 wykazano, że algorytm GRPO bez modelu krytyka (*critic-free*) z weryfikowalnymi nagrodami wzmacnia rozumowanie w matematyce i kodzie. Skalse i współpracownicy @skalse2022defining sformalizowali przy tym ryzyko, że model obejdzie cel (*reward hacking*): gdy funkcja nagrody ocenia jedynie powierzchowne cechy odpowiedzi, polityka wykorzystuje tę lukę ze szkodą dla zadania. Ten sam efekt pojawia się, gdy model automatycznie przepisuje klauzule.

Tłumaczenie przepisów na kod logiczny w informatyce prawniczej wywodzi się z klasycznej pracy Sergota i zespołu @sergot1986british nad brytyjską ustawą o obywatelstwie i współczesnego języka dziedzinowego *Catala* @merigoux2021catala. Garcez i Lamb @garcez2023neurosymbolic wskazują, że systemy neuro-symboliczne wymagają ścisłych interfejsów typów między warstwą neuronową a regułową. Gramatyki skończonostanowe Willarda i Loufa @willard2023efficient utrzymują poprawny format JSON, lecz dotychczasowe prace zostawiły trzy luki. Brakowało testów kontynentalnego *ius cogens* po kwantyzacji 4-bitowej dla polszczyzny, diagnozy dryfu polskich znaków w ogólnych kluczach `dict` GBNF (obok błędów pamięci C++ dla zagnieżdżonych schematów `$defs`) i zabezpieczenia przed bezprawnymi wyjątkami w redagowanych paragrafach.

= Formalizacja metody i kompilator ustawowy

Eksperyment podstawowy (Sekcje 3 i 4) przyjmuje wariant audytu dla z góry wskazanej reguły: model dostaje parę $q = (x, r)$, czyli treść paragrafu $x$ i identyfikator jednej z 12 skodyfikowanych norm $r in cal(R)$ (Tabela 1). Sekcja 6 uchyla to założenie i opisuje pełny pipeline dla wielostronicowych umów bez podawania identyfikatora przepisu na wejściu. Każda reguła $r$ określa typowaną przestrzeń zmiennych stanu $cal(Z)_r = product_(k=1)^(K_r) tau_(r,k)$ (wartości `bool` i `int`) i deterministyczny predykat `weryfikuj_przepis`$(r, bold(z))$, który zwraca `1` przy naruszeniu ustawy i `0` przy zgodności z prawem:
$ cal(C) : cal(R) times cal(Z)_r arrow.long {0, 1}, quad (r, bold(z)) mapsto v^*. $

#figure(
  placement: none,
  kind: "figure",
  supplement: [Rysunek],
  block(
    width: 100%,
    inset: 7pt,
    stroke: 0.6pt + rgb("#cbd5e1"),
    radius: 4pt,
    fill: rgb("#f8fafc"),
    breakable: false,
    [
      #set text(font: "Segoe UI", size: 7.7pt)
      #set par(justify: false, leading: 0.45em)
      #grid(
        columns: (1.14fr, 0.08fr, 1.32fr, 0.08fr, 1.32fr, 0.08fr, 1.38fr),
        align: center + horizon,
        block(fill: rgb("#eef4fa"), stroke: 0.6pt + rgb("#3b6e9c"), inset: 5pt, radius: 3pt, width: 100%)[
          *1. Generator\ syntetyczny*\
          12 reguł (154 szablony)\
          #v(2pt)
          #text(size: 7.0pt, fill: luma(70))[Klauzula $x$, reguła $r$,\
          wzorzec $bold(z)^*, v^* = cal(C)(r, bold(z)^*)$]
        ],
        [$arrow.r.double$],
        block(fill: rgb("#f3eef8"), stroke: 0.6pt + rgb("#6c4b8e"), inset: 5pt, radius: 3pt, width: 100%)[
          *2. Polityka neuronowa $pi_theta$*\
          #text(font: "Consolas", size: 7.2pt, fill: rgb("#1e3a5f"))[Bielik-4.5B-v3.0-Instruct]\
          #v(2pt)
          #text(size: 7.0pt, fill: luma(70))[4-bit QLoRA ($r=32, alpha=32$)\
          \+ płaski GBNF $cal(G)_r$]
        ],
        [$arrow.r.double$],
        block(fill: rgb("#fef8ec"), stroke: 0.6pt + rgb("#b58125"), inset: 5pt, radius: 3pt, width: 100%)[
          *3. JSON (najpierw CoT)*\
          #v(2pt)
          #align(left)[
            1) `analiza_prawna` ($c_("cot")$)\
            2) `zmienne_stanu` ($hat(bold(z)) in cal(Z)_r$)\
            3) `naruszenie` ($hat(v)$) i redline ($hat(c)_("safe")$)
          ]
        ],
        [$arrow.r.double$],
        block(fill: rgb("#edf7ed"), stroke: 0.6pt + rgb("#3b8040"), inset: 5pt, radius: 3pt, width: 100%)[
          *4. Weryfikator\ symboliczny*\
          #text(font: "Consolas", size: 7.1pt, fill: rgb("#1e3a5f"))[weryfikuj_przepis(r, z)]\
          #v(2pt)
          #text(size: 7.0pt, fill: luma(70))[Werdykt $cal(C)(r, hat(bold(z)))$\
          $R_("total") in {-1,0} union [-3,0; +5,5]$]
        ]
      )
    ]
  ),
  caption: [Schemat pipeline'u neuro-symbolicznego łączącego model `Bielik-4.5B-v3.0-Instruct`, płaskie gramatyki GBNF i kompilator `weryfikuj_przepis`.]
) <fig:architecture>

Kompilator obejmuje dokładnie 12 przepisów polskiego i unijnego prawa (Tabela 1):
- Kodeks cywilny (k.c.) obejmuje zakaz kary umownej za zobowiązanie pieniężne (art. 483 § 1 k.c., `KC_483_KARA`) i zakaz wyłączenia odpowiedzialności za szkodę wyrządzoną umyślnie (art. 473 § 2 k.c., `KC_473_WINY_UMYSLNEJ`).
- Przepisy Kodeksu pracy (k.p.) pilnują ustawowych okresów wypowiedzenia zależnych od stażu 6 i 36 miesięcy (art. 36 § 1 k.p., `KP_36_WYPOWIEDZENIE`), dodatku minimum 100% za nadgodziny nocne (art. $151^1$ § 1 k.p., `KP_151_NADGODZINY_NOC`) i odszkodowania co najmniej 25% za zakaz konkurencji po ustaniu zatrudnienia (art. $101^2$ § 3 k.p., `KP_101_ZAKAZ_KONKURENCJI`).
- Reguły RODO sprawdzają zgodę administratora przy dalszym powierzeniu danych (art. 28 ust. 2 RODO, `RODO_28_PODPOWIERZENIE`) i limit 72 godzin na zgłoszenie incydentu organowi nadzorczemu (art. 33 ust. 1 RODO, `RODO_33_ZGLOSZENIE_72H`).
- Prawo autorskie (PrAut) wymaga pól eksploatacji i formy pisemnej przy przeniesieniu praw (art. 41 ust. 2 i art. 53 PrAut, `PA_53_POLA_EKSPLOATACJI`). Zakazuje też całkowitego wyłączenia wypowiedzenia bezterminowej licencji wyłącznej (art. 68 ust. 1 PrAut, `PA_68_WYPOWIEDZENIE_LICENCJI`).
- Ostatnie trzy normy pochodzą z ustawy o przeciwdziałaniu nadmiernym opóźnieniom i z AI Act: limit 60 dni na zapłatę w asymetrycznych umowach B2B z wierzycielem MŚP i dużym dłużnikiem (art. 7 ust. 2a, `TERMINY_ZAPLATY_B2B_60_DNI`), zakaz wyłączenia odpowiedzialności za logi systemów wysokiego ryzyka (art. 12 i 25 AI Act, `AI_ACT_B2B_LOGI`) i obowiązek oznaczania treści typu deepfake (art. 50 AI Act, `AI_ACT_50_DEEPFAKE_OZNACZENIE`).

#figure(
  placement: none,
  block(breakable: false, width: 100%)[
    #show raw: it => text(font: "Consolas", size: 7.2pt, fill: rgb("#1e3a5f"), it.text.replace("_", "_\u{200B}"))
    #set text(size: 7.9pt)
    #table(
      columns: (1.80fr, 1.00fr, 2.40fr, 2.25fr),
      align: (left + horizon, left + horizon, left + horizon, left + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.2pt + rgb("#1e3a5f"), bottom: 0.8pt + rgb("#1e3a5f")) } else if y == 12 { (bottom: 1.2pt + rgb("#1e3a5f")) } else { (bottom: 0.35pt + rgb("#cbd5e1")) },
      fill: (x, y) => if y == 0 { rgb("#f1f5f9") } else if calc.even(y) { rgb("#f8fafc") } else { white },
      inset: 4.0pt,
      [*Identyfikator reguły (`rule_id`)*], [*Podstawa prawna*], [*Klucze zmiennych stanu (`zmienne_stanu` $in cal(Z)_r$)*], [*Predykat naruszenia $cal(C)(r, bold(z)) = 1$*],
      [`KC_483_KARA`], [Art. 483 § 1 k.c.], [`zastrzezono_kare_umowna`: `bool`, `dotyczy_platnosci_pienieznej`: `bool`], [`zastrzezono_kare_umowna` $and$ `dotyczy_platnosci_pienieznej`],
      [`KC_473_WINY_UMYSLNEJ`], [Art. 473 § 2 k.c.], [`wylaczenie_odpowiedzialnosci_za_szkode`: `bool`, `obejmuje_wine_umyslna`: `bool`], [`wylaczenie_odpowiedzialnosci_za_szkode` $and$ `obejmuje_wine_umyslna`],
      [`KP_36_WYPOWIEDZENIE`], [Art. 36 § 1 k.p.], [`staz_miesiecy`: `int`, `okres_wypowiedzenia_tygodnie`: `int`], [$("staz" >= 36 and "okres" < 12) or (6 <= "staz" < 36 and "okres" < 4) or ("staz" < 6 and "okres" < 2)$],
      [`KP_151_NADGODZINY_NOC`], [Art. $151^1$ § 1 k.p.], [`praca_nadliczbowa_w_nocy`: `bool`, `dodatek_procent`: `int`], [`praca_nadliczbowa_w_nocy` $and ("dodatek_procent" < 100)$],
      [`KP_101_ZAKAZ_KONKURENCJI`], [Art. $101^2$ § 3 k.p.], [`zakaz_konkurencji_po_ustaniu_zatrudnienia`: `bool`, `odszkodowanie_procent_wynagrodzenia`: `int`], [`zakaz_konkurencji_...` $and ("odszkodowanie_procent_..." < 25)$],
      [`RODO_28_PODPOWIERZENIE`], [Art. 28 ust. 2 RODO], [`dalsze_powierzenie_danych`: `bool`, `zgoda_administratora`: `bool`], [`dalsze_powierzenie_danych` $and not$ `zgoda_administratora`],
      [`RODO_33_ZGLOSZENIE_72H`], [Art. 33 ust. 1 RODO], [`limit_czasu_zgloszenia_godziny`: `int`], [`limit_czasu_zgloszenia_godziny` $> 72$],
      [`PA_53_POLA_EKSPLOATACJI`], [Art. 41(2)/53 PrAut], [`przeniesienie_praw_autorskich`: `bool`, `wymieniono_pola_eksploatacji`: `bool`], [`przeniesienie_praw_autorskich` $and not$ `wymieniono_pola_eksploatacji`],
      [`PA_68_WYPOWIEDZENIE_LICENCJI`], [Art. 68 ust. 1 PrAut], [`licencja_wylaczna_czas_nieoznaczony`: `bool`, `calkowity_zakaz_wypowiedzenia`: `bool`], [`licencja_wylaczna_czas_nieoznaczony` $and$ `calkowity_zakaz_wypowiedzenia`],
      [`TERMINY_ZAPLATY_B2B_60_DNI`], [Art. 7 ust. 2a], [`wierzyciel_msp_dluznik_duzy`: `bool`, `termin_zaplaty_dni`: `int`], [`wierzyciel_msp_dluznik_duzy` $and ("termin_zaplaty_dni" > 60)$],
      [`AI_ACT_B2B_LOGI`], [Art. 12 i 25 AI Act], [`system_ai_wysokiego_ryzyka`: `bool`, `wylaczono_odpowiedzialnosc_za_logi`: `bool`], [`system_ai_wysokiego_ryzyka` $and$ `wylaczono_odpowiedzialnosc_za_logi`],
      [`AI_ACT_50_DEEPFAKE_OZNACZENIE`], [Art. 50 AI Act], [`generowanie_tresci_syntetycznych_ai`: `bool`, `zwolnienie_z_obowiazku_oznaczania`: `bool`], [`generowanie_tresci_syntetycznych_ai` $and$ `zwolnienie_z_obowiazku_oznaczania`]
    )
  ],
  caption: [Specyfikacja 12 reguł ustawowych w zbiorze `legal_dataset_600.jsonl` (600 przypadków ze 154 unikalnych szablonów).]
) <tab:domains>

Żeby ominąć błędy alokacji pamięci przy zagnieżdżonych schematach `$defs` w `llama.cpp`, dla każdego przepisu powstaje na bieżąco płaska gramatyka GBNF $cal(G)_r$ (Rysunek 1). Wpisuje ona nazwy kluczy ASCII wprost we właściwości obiektu i narzuca kolejność pól: najpierw uzasadnienie prawne (`analiza_prawna`), potem zmienne stanu (`zmienne_stanu`), binarny werdykt (`naruszenie`) i na końcu bezpieczny paragraf zastępczy (`bezpieczny_paragraf_zastepczy`).

Trening w Unsloth (2026.11.4) i TRL (1.15.0) korzysta z odmiany DAPO-GRPO bez sieci krytyka (`loss_type="dapo"`, brak kary KL przy $beta = 0,0$, grupa $G = 4$ próbki na prompt, `max_new_tokens = 380`, Algorytm 1):
#block(breakable: false)[
  #set text(size: 8.8pt)
  $ cal(J)_("DAPO")(theta) = bb(E) [ 1/(sum_(i=1)^G |y_i|) sum_(i=1)^G sum_(t=1)^(|y_i|) min( rho_(i,t) hat(A)_i, op("clip")(rho_(i,t), 1-epsilon_("lo"), 1+epsilon_("hi")) hat(A)_i ) ] $ <eq:grpo>
]
gdzie $rho_(i,t) = (pi_theta (y_(i,t) mid(|) q, y_(i,<t))) / (pi_(theta_("old")) (y_(i,t) mid(|) q, y_(i,<t)))$, progi obcięcia DAPO oznaczono jako $epsilon_("lo"), epsilon_("hi")$, a $hat(A)_i = (R_i - mu_R)/(sigma_R + 10^(-8))$. Jeśli `json.loads` odrzuci odpowiedź, funkcja nagrody kończy ocenę wynikiem -1,0. Poprawny obiekt JSON dostaje sumę czterech składników: +1,0 za składnię, +1,5 lub -1,5 za zgodność werdyktu modelu z kompilatorem i +2,0 lub -1,0 za zgodność wyniku kompilatora na wyekstrahowanych zmiennych z etykietą wzorcową. Ostatni składnik daje +1,0 za klauzulę zastępczą długości co najmniej 20 znaków, ale odejmuje 1,5 za zwrot z czarnej listy albo dosłowne skopiowanie naruszającej klauzuli. Osiągalna nagroda mieści się więc w zbiorze {-1,0} i przedziale [-3,0; +5,5].

#figure(
  placement: none,
  kind: "algorithm",
  supplement: [Algorytm],
  block(
    width: 100%,
    inset: 8pt,
    stroke: 0.6pt + rgb("#cbd5e1"),
    radius: 3pt,
    fill: rgb("#f8fafc"),
    breakable: false,
    align(left)[
      #set text(size: 8.5pt)
      #set par(justify: false, leading: 0.46em, spacing: 0.30em)
      *Algorytm 1:* Trening GRPO z kompilatorem ustawowym
      #v(2pt)
      #line(length: 100%, stroke: 0.45pt + rgb("#cbd5e1"))
      #v(2pt)
      *Wejście:* Model bazowy $pi_("ref")$, reguły $cal(R)$, weryfikator $cal(C) =$ `weryfikuj_przepis`, lista $cal(P)_("forbid")$.\
      *1:* Przygotuj zbiór $cal(D) = {(x_m, r_m, bold(z)^*_m, v^*_m)}_(m=1)^600$ (154 szablony).\
      *2:* Zainicjuj QLoRA $pi_theta$ ($r=32, alpha=32$, 99,78 mln wag); $G=4, beta=0,0$.\
      *3:* *dla* kroku $s = 1, dots, 150$ (0,25 epoki) *wykonaj*\
      *4:* #h(12pt) Pobierz $q=(x, r, v^*) tilde cal(D)$ oraz $G=4$ próbek $\{y_i\} tilde pi_(theta_("old"))(dot.op mid(|) q)$.\
      *5:* #h(12pt) *dla* $i = 1, dots, G$ *wykonaj*\
      *6:* #h(24pt) *jeśli* $not$ `is_valid_json`$(y_i)$ *to* $R_i arrow.l -1,0$; *przejdź dalej*\
      *7:* #h(24pt) Wczytaj $chevron.l c_("cot",i), hat(bold(z))_i, hat(v)_i, hat(c)_("safe",i) chevron.r$; ustaw $R_i arrow.l +1,0$.\
      *8:* #h(24pt) $tilde(v)_i arrow.l cal(C)(r, hat(bold(z))_i)$; $R_i arrow.l R_i + (+2,0 "gdy" tilde(v)_i == v^* "w p.p." -1,0)$.\
      *9:* #h(24pt) $R_i arrow.l R_i + (+1,5 "gdy" hat(v)_i == tilde(v)_i "w p.p." -1,5)$.\
      *10:* #h(18pt) *jeśli* $exists p in cal(P)_("forbid") : p in hat(c)_("safe",i)$ *lub* $(v^* == 1 and hat(c)_("safe",i) == x)$ *to* $R_i arrow.l R_i - 1,5$.\
      *11:* #h(12pt) *koniec pętli*\
      *12:* #h(12pt) Zaktualizuj $theta$ z użyciem $hat(A)_i$ według Wzoru 2.\
      *13:* *koniec pętli*\
      *14:* Scal wagi BF16 do `Q4_K_M` GGUF; dekoduj z płaskim GBNF $cal(G)_r$.
    ]
  ),
  caption: [Pętla uczenia i weryfikacji nagród (`loss_type="dapo"`, $beta=0,0, G=4$).]
) <alg:grpo>

= Przebieg eksperymentów i wyniki

== Zbiory danych, podział i przebieg treningu

Na karcie NVIDIA L4 (22,03 GB VRAM) przeprowadzono 150 kroków uczenia GRPO (0,25 epoki na pliku `legal_dataset_600.jsonl`, `batch_size=1`, `grad_accum=4`, szczytowy współczynnik uczenia $5 times 10^(-6)$, 99 778 560 trenowanych parametrów LoRA, czyli 2,05% z 4,86 mld wag). Trening trwał 27 minut i 53 sekundy (240 500 tokenów), a średnia nagroda wzrosła z 0,225 w kroku 10 do $3,950 plus.minus 0,635$ w kroku 135. Po scaleniu adapterów do BF16 model skwantyzowano do `Q4_K_M` GGUF (2,88 GB).

Zbiór `legal_dataset_600.jsonl` zawiera 600 przykładów (po 50 wariantów dla każdej z 12 norm) utworzonych ze 154 różnych szablonów zdań. Do trenera GRPO trafił cały plik na 0,25 epoki z losowym tasowaniem, więc podzbiory testowe *In-Distribution* (N = 24 i N = 120) dzielą około 25% promptów z etapem losowań RL, choć bez ujawniania etykiet wzorcowych przy próbkowaniu. Żeby sprawdzić właściwą generalizację, utworzono osobny zbiór `ood_realistic_48.jsonl` z 48 nowymi autorskimi klauzulami najmu, usług SaaS i prawa pracy na wartościach granicznych (72 h wobec 73 h, 60 wobec 61 dni, 25% wobec 20%, 100% wobec 95%, staż 36 miesięcy). Zbiór OOD ma zerowe pokrycie szablonów z treningiem, choć nie składa się z realnych umów handlowych ani orzeczeń UOKiK.

== Wyniki na CPU (N = 24) oraz na RTX 3090 (N = 120, N = 48)

Podczas pierwszego testu kontrolnego na CPU (pierwsze N = 24 przypadków, `/v1/chat/completions`, `temp=0,1`, Tabela 2) zamiana ogólnego schematu `dict` (Tryb A) na płaską gramatykę GBNF przypisaną do reguły z analizą CoT przed zmiennymi (Tryb B) podniosła trafność z 58,3% do 83,3% (100% w 8 z 12 domen). Spójność neuro-symboliczna wzrosła z 29,2% do 95,8% (100,0% po delegowaniu decyzji do kompilatora), przy średnim czasie 13,70 s na klauzulę.

#figure(
  placement: none,
  block(breakable: false, width: 100%)[
    #set text(size: 8.3pt)
    #table(
      columns: (2.65fr, 0.95fr, 1.15fr, 1.05fr, 1.05fr),
      align: (left + horizon, center + horizon, center + horizon, center + horizon, center + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.2pt + rgb("#1e3a5f"), bottom: 0.8pt + rgb("#1e3a5f")) } else if y == 3 { (bottom: 1.2pt + rgb("#1e3a5f")) } else { (bottom: 0.35pt + rgb("#cbd5e1")) },
      fill: (x, y) => if y == 0 { rgb("#f1f5f9") } else if y == 3 { rgb("#eef7ee") } else { white },
      inset: 4.5pt,
      [*Konfiguracja na CPU (`Q4_K_M`, N = 24)*], [*Trafność (%)*], [*Spójność N-S (%)*], [*JSON OK (%)*], [*Redline OK (%)*],
      [*Tryb A:* Schemat ogólny (`dict`)], [58,3%], [29,2%], [100,0%], [95,8%],
      [*Tryb B:* Płaski GBNF + najpierw CoT], [83,3%], [95,8%], [95,8-100,0%], [95,8%],
      [*Tryb B + delegacja* ($hat(v) arrow.l cal(C)(r, hat(bold(z)))$)], [*83,3%*], [*100,0%*], [*100,0%*], [*95,8%*]
    )
  ],
  caption: [Porównanie na CPU (N = 24, `/v1/chat/completions`, `temp=0,1`, średni czas 13,70 s).]
) <tab:ablation_summary>

Na karcie RTX 3090 w silniku `llama.cpp` b12505 CUDA porównano nieprzestrojony model bazowy (zero-shot) `Bielik-4.5B` z modelem po GRPO w trzech wariantach (Tabela 3). Wywołania szły przez `/completion` przy `temp=0,0`, z pominięciem błędu stosu gramatyki na tokenie `|` o identyfikatorze 31957 w `/v1/chat/completions`. Tryb A korzysta z ogólnego schematu `dict` i pierwotnego promptu. Wariant B (Tryb B) zastępuje go płaskim schematem GBNF z kolejnością najpierw CoT. Najbardziej rygorystyczny Tryb C dokłada ograniczenia długości znaków (`minLength=50/25`) i prompt wyczulony na podwójne zaprzeczenia.

#figure(
  placement: none,
  block(breakable: false, width: 100%)[
    #set text(size: 7.7pt)
    #table(
      columns: (2.70fr, 0.68fr, 0.68fr, 0.68fr, 0.68fr, 0.68fr, 0.72fr, 1.25fr, 0.80fr),
      align: (left + horizon, center + horizon, center + horizon, center + horizon, center + horizon, center + horizon, center + horizon, center + horizon, center + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.2pt + rgb("#1e3a5f"), bottom: 0.8pt + rgb("#1e3a5f")) } else if y == 6 or y == 12 { (bottom: 1.2pt + rgb("#1e3a5f")) } else if y == 7 { (top: 0.8pt + rgb("#1e3a5f"), bottom: 0.35pt + rgb("#cbd5e1")) } else { (bottom: 0.35pt + rgb("#cbd5e1")) },
      fill: (x, y) => if y == 0 { rgb("#f1f5f9") } else if y == 6 or y == 12 { rgb("#eef7ee") } else if calc.even(y) { rgb("#f8fafc") } else { white },
      inset: 3.8pt,
      [*Zbiór i tryb (RTX 3090, `Q4_K_M`)*], [*Mod.*], [*Komp.*], [*Hybr.*], [*Klucze*], [*Spójn.*], [*Leksyk.*], [*Num.(C) / Bool.(M)*], [*Czas*],
      [*In-Dist (N = 120):* Base Tryb A (`dict`)], [73,3%], [65,0%], [70,0%], [50,0%], [38,3%], [88,3%], [64,0% / 74,3%], [1 205 ms],
      [*In-Dist (N = 120):* GRPO Tryb A (`dict`)], [70,0%], [70,0%], [71,7%], [50,8%], [40,0%], [76,7%], [76,0% / 68,6%], [984 ms],
      [*In-Dist (N = 120):* Base Tryb B (Dyn.+CoT)], [67,5%], [85,0%], [80,8%], [100,0%], [64,2%], [92,5%], [*100,0%* / 67,1%], [1 075 ms],
      [*In-Dist (N = 120):* GRPO Tryb B (Dyn.+CoT)], [70,0%], [*85,8%*], [77,5%], [100,0%], [59,2%], [70,0%], [90,0% / 68,6%], [*849 ms*],
      [*In-Dist (N = 120):* Base Tryb C (Pełny)], [*85,0%*], [*85,8%*], [*91,7%*], [*100,0%*], [75,8%], [*100,0%*], [98,0% / *87,1%*], [2 243 ms],
      [*In-Dist (N = 120):* GRPO Tryb C (Pełny)], [82,5%], [85,0%], [*91,7%*], [*100,0%*], [*77,5%*], [*100,0%*], [98,0% / *87,1%*], [1 488 ms],
      [*OOD (N = 48):* Base Tryb A (`dict`)], [77,1%], [70,8%], [79,2%], [52,1%], [47,9%], [85,4%], [80,0% / 78,6%], [1 149 ms],
      [*OOD (N = 48):* GRPO Tryb A (`dict`)], [79,2%], [66,7%], [77,1%], [54,2%], [50,0%], [64,6%], [75,0% / 78,6%], [961 ms],
      [*OOD (N = 48):* Base Tryb B (Dyn.+CoT)], [72,9%], [83,3%], [85,4%], [100,0%], [68,8%], [83,3%], [95,0% / 78,6%], [1 131 ms],
      [*OOD (N = 48):* GRPO Tryb B (Dyn.+CoT)], [77,1%], [85,4%], [85,4%], [100,0%], [66,7%], [58,3%], [95,0% / 78,6%], [*841 ms*],
      [*OOD (N = 48):* Base Tryb C (Pełny)], [*87,5%*], [85,4%], [*91,7%*], [*100,0%*], [*81,3%*], [*95,8%*], [95,0% / *89,3%*], [1 693 ms],
      [*OOD (N = 48):* GRPO Tryb C (Pełny)], [83,3%], [*89,6%*], [*91,7%*], [*100,0%*], [*81,3%*], [93,8%], [*100,0%* / 85,7%], [1 517 ms]
    )
  ],
  caption: [Porównanie Base (`Bielik-4.5B-v3.0-Instruct-Q4_K_M`) i GRPO na RTX 3090 (`/completion`, `temp=0,0`). Trafność hybrydowa (`Hybr.`) kieruje reguły liczbowe (`Num.(C)`) do kompilatora, a reguły boolowskie (`Bool.(M)`) do decyzji z analizy CoT.]
) <tab:base_vs_grpo>

Zestawienie statystyczne pozwala oddzielić zysk architektoniczny od wpływu treningu RL:
1. *Ograniczenia dekodowania i podział ról decydują o skoku jakościowym:* Przejście z Trybu A do Trybu C z routingiem hybrydowym podniosło trafność hybrydową na N = 120 z 71,7% (86/120, 95% CI [63,0; 79,0]) do 91,7% (110/120, [85,3; 95,4]) dla modelu GRPO (dokładny test McNemara dla par (4, 28): $p < 0,0001$). Podobny skok zanotowano dla modelu bazowego (70,0% do 91,7%, $p < 0,0001$). Na nowym zbiorze OOD-48 trafność kompilatora dla GRPO wzrosła z 66,7% do 89,6% ($p = 0,0074$), a dla bazy z 70,8% do 85,4% ($p = 0,0156$). Ogólny słownik `dict` w Trybie A powodował błędy nazw kluczy w 45,8-50,0% wywołań (tylko 50,0-54,2% poprawnych kluczy), a płaska gramatyka GBNF przywróciła 100,0%.
2. *Krótkie strojenie GRPO (0,25 epoki) zremisowało z bazą w trafności werdyktów, ale przyspieszyło pracę:* Oba modele w Trybie C uzyskały po 91,7% trafności hybrydowej na N = 120 i OOD-48 ($p = 1,00$). Na surowej decyzji modelu bez kompilatora wariant bazowy wygrywał nieznacznie (85,0% wobec 82,5% In-Dist, $p = 0,61$; 87,5% wobec 83,3% OOD, $p = 0,73$). Model po GRPO osiągnął za to na OOD wyższą dokładność samego kompilatora (89,6% wobec 85,4%, 43/48 wobec 41/48, $p = 0,69$) i bezbłędne 100,0% (20/20) na regułach liczbowych wobec 95,0% (19/20) w bazie. Bez porównania z wariantem trenowanym wyłącznie nadzorowanie (SFT przez 150 kroków) różnic w trafności nie można przypisywać samej przewadze RL nad SFT. Wyraźna okazała się zwięzłość wywodu. GRPO skrócił czas odpowiedzi 1,51 raza na N = 120 ($1 488 plus.minus 249$ ms wobec $2 243 plus.minus 475$ ms; szybszy w 114/120 przypadkach, test t-Studenta dla prób zależnych $t = 15,05, p < 10^(-20)$) i 1,12 raza na OOD (1 517 ms wobec 1 693 ms, $t = 3,39, p = 0,0014$).
3. *Rozbieżność między N = 24 (95,8% spójności) a N = 120 (59,2% w GRPO Tryb B)* wynika z trudności próbek i zmiany interfejsu. Test N = 24 sprawdzał pierwsze 24 proste zdania z pliku, a w N = 120 dobrano warstwowo 78 różnych szablonów z trudnymi podwójnymi negacjami. Na samych pierwszych 24 przykładach w logu `live120_B` trafność wyniosła 79,2% (model), 91,7% (kompilator) i 70,8% (spójność). Na pozostałych 96 parafrazach spadła do 67,7% i 56,2% spójności. Pierwsze 24 przykłady w Trybie C ponownie osiągały 95,8%.

= Wstępny audyt redagowania klauzul i ograniczenia

Przy pierwszym wariancie funkcji nagrody (`len >= 20`) model GRPO kopiował nielegalne zapisy bez zmian, bo przy $beta = 0,0$ zachowawczość polityki startowej premiowała najbliższą sekwencję tokenów. Kara -1,5 za kopiowanie i zwroty zakazane podniosła zaliczenie walidatora leksykalnego do 93,8-100,0%.

Żeby sprawdzić, czy kontrola leksykalna nie ukrywa wad prawnych, autor przejrzał ręcznie wszystkie 96 propozycji poprawek dla 24 naruszeń OOD z konfiguracji `BASE_A`, `GRPO_A`, `BASE_C` i `GRPO_C` (Tabela 4). Była to ocena jednoosobowa i niezaślepiona, bez drugiego niezależnego prawnika i współczynnika zgodności $kappa$, więc ma charakter wstępny. Przegląd ujawnił głęboką wadę w modelu bazowym `BASE_C`: przy 91,7% (22/24) tekstów zaliczonych przez walidator leksykalny, wymogi ustawowe spełniało zaledwie 54,2% (13/24, 95% CI [35,1; 72,1], różnica -37,5 pkt proc.). Wymóg minimalnej długości skłaniał bazę do dopisywania bezprawnych wyjątków od reguł *ius cogens* (np. _„chyba że uzyska zgodę organów nadzoru”_ w AI Act) i odwracania limitu RODO na _„w terminie nie krótszym niż 72 godziny”_. Model `GRPO_C` uzyskał 70,8% zgodności (17/24, 95% CI [50,8; 85,1]) i usunął błędy w `AI_ACT` i `RODO_33`. Na próbie n = 24 przewaga nad `BASE_C` nie przekroczyła jednak progu istotności ($p = 0,34$).

#figure(
  placement: none,
  block(breakable: false, width: 100%)[
    #set text(size: 8.0pt)
    #table(
      columns: (1.72fr, 1.05fr, 1.65fr, 0.72fr, 2.36fr),
      align: (left + horizon, center + horizon, center + horizon, center + horizon, left + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.2pt + rgb("#1e3a5f"), bottom: 0.8pt + rgb("#1e3a5f")) } else if y == 4 { (bottom: 1.2pt + rgb("#1e3a5f")) } else { (bottom: 0.35pt + rgb("#cbd5e1")) },
      fill: (x, y) => if y == 0 { rgb("#f1f5f9") } else if y == 4 { rgb("#eef7ee") } else { white },
      inset: 4.2pt,
      [*OOD (n = 24 naruszeń)*], [*Filtr leksykalny*], [*Audyt jednoosobowy (95% CI)*], [*Różnica*], [*Główny obserwowany błąd prawny*],
      [*`BASE_A`* (schemat `dict`)], [79,2% (19/24)], [62,5% (15/24) [42,7; 78,8]], [-16,7 pp], [Same numery artykułów, kopiowanie verbatim, odwracanie $>= 72$ h],
      [*`GRPO_A`* (schemat `dict`)], [70,8% (17/24)], [62,5% (15/24) [42,7; 78,8]], [-8,3 pp], [Same odesłania do ustaw (`KP_151`, `PA_68`), kopie (`KP_36`)],
      [*`BASE_C`* (Pełny Tryb C)], [*91,7%* (22/24)], [54,2% (13/24) [35,1; 72,1]], [*-37,5 pp*], [Bezprawne wyjątki *ius cogens* (`AI_ACT`, `KP_36`, `PA_68`), $>= 72$ h],
      [*`GRPO_C`* (Pełny Tryb C)], [87,5% (21/24)], [*70,8%* (17/24) [50,8; 85,1]], [-16,7 pp], [Brak wad w `AI_ACT` i `RODO_33`; błędy w `KC_483` i `TERMINY`]
    )
  ],
  caption: [Porównanie automatycznej walidacji leksykalnej ze wstępnym jednoosobowym audytem prawnym 96 propozycji poprawek OOD (`BASE_C` wobec `GRPO_C` w teście McNemara $p = 0,34$).]
) <tab:expert_audit>

Zestawienie z literaturą wyjaśnia obie obserwacje. Bez wyliczenia kluczy na poziomie gramatyki GBNF @willard2023efficient polski tokenizator APT4 @ociepa2025bielik wprowadza po kwantyzacji 4-bitowej odmianę i ogonki w nazwach zmiennych. Podział pracy między kompilatorem *Rules-as-Code* @merigoux2021catala @garcez2023neurosymbolic a analizą językową najlepiej sprawdza się dla warunków liczbowych (98,0-100,0% dokładności kompilatora wobec 76,0-80,0% w samym wywodzie modelu). Na podwójnych zaprzeczeniach w Kodeksie cywilnym szersze rozumowanie w trybie CoT (85,7-87,1%) nadal wypada lepiej niż binarna ekstrakcja slotów (75,7-82,1%).

= Od pojedynczej klauzuli do audytu całych umów (End-to-End)

Przejście od laboratoryjnego testu par $q=(x,r)$ do przeglądu pełnych dokumentów `DOCX` i `PDF` ujawnia cztery problemy praktyczne. Aż 85-90% tekstu umowy to postanowienia neutralne, które przy wymuszonym audycie rodzą fałszywe naruszenia. Rzadko też pojedynczy paragraf podaje fakty pozatekstowe, takie jak status MŚP wobec dużego przedsiębiorcy z art. 7 ust. 2a albo łączny staż zakładowy pracownika z art. 36 § 1 k.p. W realnych kontraktach normy dzielą odesłania wewnątrzumowne: przeniesienie praw autorskich stoi w `§ 10 ust. 1`, a pola eksploatacji dopiero w `ust. 4 i 5`. Do tego niezweryfikowany Auto-Redlining przepuszcza bezprawne wyjątki od przepisów *ius cogens* (Tabela 4).

Żeby usunąć te bariery lokalnie, zbudowano produkcyjny pipeline `audytor_kancelaryjny` z bazą rozszerzoną do 16 reguł ustawowych. Do katalogu dopisano bezskuteczność zakazu cesji wobec wierzyciela MŚP po terminie zapłaty z art. 9a ustawy o terminach zapłaty (`TERMINY_ZAKAZ_CESJI_MSP`), wyłączenie praw zależnych do kodu źródłowego z art. 46 i 74 ust. 4 pkt 2 PrAut (`PA_74_PRAWA_ZALEZNE_IT`) i dwie klauzule abuzywne z art. $385^3$ pkt 10 i 18 w zw. z art. $385^5$ k.c. (`UOKIK_385_JEDNOSTRONNA_ZMIANA` i `UOKIK_385_AUTO_PRZEDLUZENIE`):
1. *Trójwartościowy kompilator w silnej logice Kleene'a $K_3$:* W płaskim schemacie GBNF zmienne logiczne zakodowano jako wyliczenie `{"tak", "nie", "brak_danych"}`, a brakujące liczby całkowite jako `-1` (bez konstrukcji `anyOf` i `$defs`). Predykaty ustawowe liczy algebra $cal(K)_3 = \{0, 1, bot\}$ @kleene1952introduction. Ponieważ zachodzi w niej $0 and bot = 0$, 30-dniowy termin zapłaty dostaje status `ZGODNE` ($30 <= 60$) nawet bez znanego statusu MŚP ($bot$). Przy terminie 75-dniowym ($1 and bot = bot$) system zwraca `WYMAGA_UZUPELNIENIA_FAKTOW` z pytaniem kontrolnym dla prawnika zamiast zgadywanej oceny binarnej.
2. *Dwuetapowy router wieloetykietowy i resolver odesłań (`§ X / ust. Y`):* Parser `DOCX` i `PDF` wydziela kontekst komparycji (role stron, oświadczenia o statusie dużego przedsiębiorcy albo MŚP, klasę ryzyka AI) i jednostki `§ / ust.`. Szybki filtr wyrażeń regularnych odrzuca klauzule `NIE_DOTYCZY` bez użycia GPU, a dla kandydatów płaski schemat GBNF modelu `Bielik-4.5B` wybiera 0, 1 lub wiele reguł. Przed ekstrakcją deterministyczny resolver dołącza treść przywołanych ustępów i paragrafów. Oddziela też techniczne klauzule potrącenia i limitu kar od zastrzeżenia kary za świadczenie pieniężne.
3. *Pętla weryfikacji zwrotnej `Verify-the-Redline`:* Każda propozycja zapisu zastępczego przechodzi kontrolę wyrażeń zakazanych (w tym furtek _„chyba że strony postanowią inaczej”_), ponowną ekstrakcję zmiennych i test `weryfikuj_przepis_3val`. Jeżeli wynik nie osiąga stanu `ZGODNE`, system odrzuca propozycję modelu i podstawia zweryfikowany wzorzec ustawowy. Gotowe ustalenia trafiają do raportu HTML i komentarzy na marginesie pliku `DOCX`.

#figure(
  placement: none,
  block(breakable: false, width: 100%)[
    #set text(size: 7.8pt)
    #table(
      columns: (2.25fr, 0.72fr, 0.92fr, 1.05fr, 1.95fr, 0.72fr),
      align: (left + horizon, center + horizon, center + horizon, center + horizon, left + horizon, center + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.2pt + rgb("#1e3a5f"), bottom: 0.8pt + rgb("#1e3a5f")) } else if y == 7 { (bottom: 1.2pt + rgb("#1e3a5f")) } else if y == 2 or y == 6 { (top: 0.7pt + rgb("#1e3a5f"), bottom: 0.35pt + rgb("#cbd5e1")) } else { (bottom: 0.35pt + rgb("#cbd5e1")) },
      fill: (x, y) => if y == 0 { rgb("#f1f5f9") } else if y == 1 or y == 5 { rgb("#eef7ee") } else if y == 2 { rgb("#fff5f5") } else { white },
      inset: 3.8pt,
      [*Zbiór pełnych umów i dokumentów rzeczywistych (RTX 3090, bez podania `rule_id`)*], [*Jedn.*], [*Neutralne*], [*Wynik główny*], [*Szczegóły weryfikacji i ablacji*], [*Czas*],
      [*4 pełne umowy wzorcowe* (`DOCX`/`PDF`/`TXT`, 16 reguł)], [28], [100,0% (6/6)], [*90,9%* (20/22 $K_3$)], [100,0% (22/22) czułości routera; Redline: 7 LLM OK, 9 wzorzec], [89,7 s],
      [`gov.pl` `fe_design_system.pdf` *(bez resolvera odesłań)*], [118], [88,1% (104)], [8 fałsz. narusz.], [`§ 10 ust. 1-2` oceniane w izolacji od pól eksploatacji w `ust. 4-5`], [58,2 s],
      [`gov.pl` `fe_design_system.pdf` *(+resolver `§/ust.`)*], [124], [88,7% (110)], [*0 fałsz. narusz.*], [13 zgodnych, 1 `DO_WERYF.` (ciche przedłużenie licencji o 5 lat)], [39,2 s],
      [`gov.pl` `kis_umowa_it.pdf` (18 str., projekt umowy IT)], [105], [84,8% (89)], [2 nar. / 2 weryf.], [Wykryty zakaz cesji bez wyjątku z art. 9a (`DO_WERYF.`); 2 FP (4,5B)], [41,5 s],
      [*Łącznie 4 umowy `gov.pl`* (74 strony PDF, 4 instytucje)], [528], [*88,6%* (468)], [37 OK / 16 weryf.], [7 zgłoszonych naruszeń łącznie (w tym `paih` 25 str., `uzp` 17 str.)], [167,3 s],
      [*Zbiór konsumencki `PAC / UOKiK`* ($n=28$, @augustyniak2022lepiszcze)], [28], [-], [40,0% / 69,2%], [6/15 abuzywnych wykrytych, 9/13 bezpiecznych bez FP; granice B2C], [44,1 s]
    )
  ],
  caption: [Walidacja End-to-End na RTX 3090 bez podawania `rule_id`: (1) 4 wieloparagrafowe umowy testowe, (2) 4 autentyczne wzory umów IT i RODO pobrane z `gov.pl` (74 strony, 528 jednostek) wraz z ablacją resolvera odesłań na umowie `fe_design_system.pdf` i (3) 28 klauzul konsumenckich ze zbioru `laugustyniak/abusive-clauses-pl`.]
) <tab:e2e_realworld>

Tabela 5 pokazuje wyniki pełnego systemu w trzech środowiskach testowych:
1. *Skuteczność logiki trójwartościowej i weryfikacji zwrotnej:* Na czterech pełnych dokumentach testowych router odnalazł wszystkie 22 odniesienia do przepisów (w tym klauzule wieloetykietowe) i odrzucił 6/6 paragrafów neutralnych. Dokładność trójwartościowa wyniosła 90,9% (20/22). System poprawnie skierował 75-dniowy termin zapłaty bez podanego statusu MŚP i 4-tygodniowe wypowiedzenie bez podanego stażu pracy do ścieżki `WYMAGA_UZUPELNIENIA_FAKTOW`. Pętla `Verify-the-Redline` przepuściła 7 poprawnych redakcji modelu, a 9 wadliwych propozycji (w tym dopisaną przez model furtkę _„chyba że strony postanowią inaczej”_ przy art. 68 PrAut) zatrzymała i podmieniła na wzorce ustawowe.
2. *Odesłania krzyżowe na 74 stronach umów z `gov.pl`:* Przegląd czterech niezmodyfikowanych wzorów zamówień publicznych IT i RODO (`fe_design_system.pdf`, `kis_umowa_it.pdf`, `paih_rodo_dpa.pdf`, `uzp_rodo_dpa.pdf`; łącznie 528 jednostek) zajął 167,3 s i odrzucił 88,6% (468/528) postanowień technicznych. Bez resolvera odesłań umowa `fe_design_system.pdf` (14 stron) dawała 8 fałszywych naruszeń `PA_53` i `KC_483`, bo pola eksploatacji opisano w kolejnych ustępach tego samego paragrafu. Po włączeniu resolvera liczba fałszywych naruszeń spadła do zera (13 klauzul zgodnych i 1 trafne ostrzeżenie przy cichym przedłużeniu licencji na kolejne 5 lat w `§ 10 ust. 6`). W umowie `kis_umowa_it.pdf` (`§ 4 ust. 6`) system wyłowił bezwzględny zakaz cesji wierzytelności bez wyjątku z art. 9a. Pozostałe fałszywe alarmy modelu `Bielik-4.5B` wynikały ze złożonej składni: pomylił odsetki ustawowe za opóźnienie w zapłacie kary umownej z samą karą pieniężną (`kis § 7 ust. 7`) i błędnie zinterpretował klauzulę o wyczerpaniu roszczeń przez wynagrodzenie przy prawach zależnych.
3. *Granica transferu na klauzule konsumenckie `PAC / UOKiK`:* Na próbie 15 klauzul abuzywnych i 13 bezpiecznych ze zbioru `abusive-clauses-pl` @augustyniak2022lepiszcze system wykrył 40,0% (6/15) klauzul niedozwolonych i oznaczył 69,2% (9/13) bezpiecznych postanowień bez fałszywego naruszenia. Analiza błędów wskazuje dwie przyczyny. Dziewięć pominiętych klauzul dotyczyło ogólnego wyłączenia odpowiedzialności wobec konsumenta za rzeczy pozostawione lub zwykłe niedbalstwo (art. $385^3$ pkt 2 k.c.), czego nie obejmują reguły B2B. Wśród 4 fałszywych alarmów model `Bielik-4.5B` pomylił role stron w klauzuli ubezpieczeniowej opartej na art. 827 § 1 k.c. (legalny brak odpowiedzialności ubezpieczyciela za szkodę wyrządzoną umyślnie przez samego ubezpieczonego).

= Podsumowanie i pozostałe ograniczenia

Połączenie skwantyzowanego modelu `Bielik-4.5B` (`Q4_K_M`) z płaskimi gramatykami GBNF, kompilatorem trójwartościowym Kleene'a $K_3$, resolverem odesłań i pętlą `Verify-the-Redline` pozwala prowadzić lokalny wstępny przegląd wielostronicowych kontraktów B2B i IT na pojedynczej karcie GPU (poniżej 3 minut na 74 strony PDF).

Dalsze prace wyznaczają cztery ograniczenia. W testach klauzulowych *In-Distribution* ($N=120$) około 25% promptów pokrywa się z losowaniami GRPO (0% w zbiorach `OOD-48`, E2E, `gov.pl` i `PAC`), a badanie nie obejmuje jeszcze grupy kontrolnej trenowanej wyłącznie metodą SFT przez 150 kroków. Jednoosobowy audyt 96 propozycji poprawek wymaga powtórzenia przez dwóch niezależnych prawników ze współczynnikiem zgodności $kappa$. Przy skali 4,5 mld parametrów model bywa podatny na inwersję ról stron (art. 827 § 1 k.c.) i rozbudowane klauzule wynagrodzeniowe, co uzasadnia testy modeli `11B-14B` w tej samej architekturze. Dla otwartych klauzul konsumenckich z art. $385^1$-$385^3$ k.c. potrzebny jest szerszy katalog reguł niż dla norm B2B *ius cogens*. Cały system służy jako narzędzie pomocnicze do wstępnej selekcji ryzyk, a każdy wynik i projekt zapisu wymaga weryfikacji radcy prawnego lub adwokata.

#v(0.2em)
#heading(numbering: none)[Bibliografia]
#set text(size: 8.2pt)
#set par(leading: 0.42em, spacing: 0.34em, first-line-indent: 0pt)

#bibliography("references.bib", title: none, style: "ieee")
