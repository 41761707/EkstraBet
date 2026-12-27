/** Static copy for the /o-agentach page. Values match coupon_agent_config. */

export interface AgentRuleRow {
  label: string;
  value: string;
}

export interface AgentDocumentation {
  username: "agent-kuponowy" | "agent-single" | "agent-double";
  displayName: string;
  purpose: string;
  rules: AgentRuleRow[];
  playNotes: string[];
  limitations: string[];
}

export interface SharedAgentSection {
  id: string;
  title: string;
  paragraphs: string[];
  bullets: string[];
}

export const AGENT_DAY_LIMIT_ROWS: { matches: string; ako: string; short: string }[] =
  [
    { matches: "0–3", ako: "0", short: "0" },
    { matches: "4–7", ako: "0", short: "1" },
    { matches: "8–19", ako: "1", short: "1" },
    { matches: "20–29", ako: "1", short: "2" },
    { matches: "30–39", ako: "1", short: "3" },
    { matches: "40–49", ako: "2", short: "4" },
    { matches: "50–59", ako: "2", short: "5" },
    { matches: "60–89", ako: "3", short: "5" },
    { matches: "90–119", ako: "4", short: "5" },
    { matches: "120+", ako: "5", short: "5" },
  ];

export const SHARED_AGENT_SECTIONS: SharedAgentSection[] = [
  {
    id: "pula",
    title: "Skąd biorą zdarzenia",
    paragraphs: [
      "Każdy agent gra wyłącznie piłkę nożną i tylko mecze z aktualnego dnia. " +
        "Mecz musi mieć wystawioną predykcję modelu oraz kurs " +
        "i rozpoczynać się przed uruchomieniem procesu generowania kuponu. (zwykle 2:00 w nocy) ",
      "Agent nie wymyśla typu, bierze tylko te, które udostępniają modele predykcyjne. "
    ],
    bullets: [
      "Jedno zdarzenie per mecz, na jednym kuponie ten sam mecz nie może zostać zagrany drugi raz.",
      "Bet builder, czyli dwa zdarzenia jednego meczu, nie jest brany pod uwagę (trudności z ustaleniem kursu)."
    ],
  },
  {
    id: "dobor",
    title: "Jak dobierają zdarzenia",
    paragraphs: [
      "Najpierw odpadają zdarzenia poza progami kursu danego agenta. Zostają " +
        "zdarzenia z prawdopodobieństwem modelu co najmniej 35% i z różnicą " +
        "względem kursu nie większą niż 15 punktów procentowych.",
      "Każde zdarzenie dostaje ocenę: wyższą, gdy model daje mu wysokie " +
        "prawdopodobieństwo, niższą, gdy ta ocena mocno rozmija się z kursem. " +
        "Ocena spada też wtedy, gdy model wierzy w zdarzenie wyraźnie mocniej, " +
        "niż wynika to z kursu. Z jednego meczu zostaje jedno zdarzenie.",
      "Zdarzenie to jeden typ na kuponie, na przykład zwycięstwo gospodarza " +
        "albo obie drużyny strzelą. Z pozostałej puli agent składa kupon o " +
        "najwyższej ocenie, który mieści się w liczbie zdarzeń i w kursie " +
        "kuponu. Ocena kuponu to suma ocen zdarzeń. Każde kolejne zdarzenie " +
        "po pierwszym odejmuje od tej sumy 0,10, więc agent nie dokłada typu, " +
        "który prawie nic nie wnosi.",
    ],
    bullets: [
      "To samo zdarzenie nie wraca na drugi kupon tego samego agenta tego dnia.",
      "Ten sam mecz może wrócić na kolejnym kuponie z innym zdarzeniem.",
      "Różni agenci mogą zagrać to samo zdarzenie.",
    ],
  },
  {
    id: "dzien",
    title: "Ile kuponów danego dnia",
    paragraphs: [
      "Liczba kuponów jest ściśle uzależniona od liczby meczów danego dnia, co prezentuje poniższa tabela.",
    ],
    bullets: [
      "Maksymalnie jednego dnia agent może zagrać 5 kuponów.",
    ],
  },
  {
    id: "bankroll",
    title: "Bankroll i stawka",
    paragraphs: [
      "Każde konto ma własny bankroll: kapitał początkowy 1000 zł i jednostka " +
        "5 zł (na razie na sztywno, TODO: dynamiczny system dostosowywania stawki w zależności od wybranych zdarzeń).",
      "Każdy kupon idzie za 1 jednostkę, czyli 5 zł. Wygrana po podatku 12% " +
        "wypłaca 88% stawki razy kurs. Próg 2,30 jest zaokrągleniem w górę z " +
        "warunku, żeby przy stawce 5 zł wróciło co najmniej 10 zł: " +
        "5 × 0,88 × 2,30 = 10,12.",
    ],
    bullets: [
      "Saldo i historia kuponów są na publicznym profilu konta.",
      "Ranking typerów liczy kupon dopiero po rozliczeniu.",
      "Wynik meczu zapisuje się raz, gdy jest już znany. Nie ma rozliczenia na żywo.",
    ],
  },
];

export const AGENT_DOCUMENTATION: AgentDocumentation[] = [
  {
    username: "agent-kuponowy",
    displayName: "Agent AKO",
    purpose:
      "Składa kupon łączony zawierający od 1 do 4 zdarzeń. Szuka zestawienia o najwyższej " +
      "ocenie, które nie przekracza iloczynu kursów 6,00.",
    rules: [
      { label: "Konto", value: "agent-kuponowy" },
      { label: "Liczba zdarzeń", value: "od 1 do 4" },
      { label: "Minimalny kurs zdarzenia", value: "1,50" },
      { label: "Kurs kuponu", value: "do 6,00, bez dolnego progu" },
      { label: "Mecze danego dnia, żeby zagrać min. 1 kupon", value: "co najmniej 8" },
      { label: "Stawka", value: "1 jednostka (5 zł)" },
    ],
    playNotes: [
      "Może zejść do jednego zdarzenia, gdy dokładanie kolejnych zdarzeń psuje ocenę albo przebija sufit 6,00.",
      "Przy mniej niż 8 meczach danego dnia nie publikuje kuponu.",
    ],
    limitations: [],
  },
  {
    username: "agent-single",
    displayName: "Agent Single",
    purpose:
      "Gra dokładnie jedno zdarzenie. Kurs musi być od 2,30 do 6,00. " +
      "Przy progu 2,30 najczęściej zostają niespodzianki 1X2, bo BTTS i " +
      "suma goli rzadko wchodzą w te widełki.",
    rules: [
      { label: "Konto", value: "agent-single" },
      { label: "Liczba zdarzeń", value: "dokładnie 1" },
      { label: "Minimalny kurs zdarzenia", value: "2,30" },
      { label: "Kurs kuponu", value: "od 2,30 do 6,00" },
      { label: "Mecze danego dnia, żeby zagrać min. 1 kupon", value: "co najmniej 4" },
      { label: "Stawka", value: "1 jednostka (5 zł)" },
    ],
    playNotes: [
      "Kurs 2,29 odpada, zaczynamy dopiero od 2,30 na sztywno.",
      "Dwa dobre single nie łączą się w jeden kupon.",
    ],
    limitations: [],
  },
  {
    username: "agent-double",
    displayName: "Agent Double",
    purpose:
      "Gra dokładnie dwa zdarzenia z dwóch różnych meczów. Każde zdarzenie od " +
      "1,50, kurs kuponu od 2,30 do 6,00.",
    rules: [
      { label: "Konto", value: "agent-double" },
      { label: "Liczba zdarzeń", value: "dokładnie 2" },
      { label: "Minimalny kurs zdarzenia", value: "1,50" },
      { label: "Kurs kuponu", value: "od 2,30 do 6,00" },
      { label: "Mecze danego dnia, żeby zagrać min. 1 kupon", value: "co najmniej 4" },
      { label: "Stawka", value: "1 jednostka (5 zł)" },
    ],
    playNotes: [
      "Zawsze gra dwa zdarzenia, minimalne kursy 1,50 × 1,50 = 2,25 nie wystarczają.",
    ],
    limitations: [
      "Dwa zdarzenia jednego meczu nie mogą być grane przez tego agenta.",
    ],
  },
];
