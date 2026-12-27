/** Public privacy notice route, date, and section copy. */

export { PRIVACY_PATH } from "@/lib/privacyPath";

export interface PrivacyNoticeSection {
  id: string;
  title: string;
  paragraphs: readonly string[];
}

export const PRIVACY_NOTICE_UPDATED_ON = "2026-12-25";

export const PRIVACY_NOTICE_SECTIONS: readonly PrivacyNoticeSection[] = [
  {
    id: "administrator",
    title: "Administrator",
    paragraphs: [
      "Administratorem danych strony EkstraBet jest Radikey, " +
      "Kontakt: https://41761707.github.io/",
    ],
  },
  {
    id: "zakres",
    title: "Jakie dane są przetwarzane",
    paragraphs: [
      "Konto: login, hash hasła, nazwa wyświetlana, publiczny identyfikator, " +
        "flagi konta oraz daty utworzenia i zmiany. Aplikacja nie zbiera " +
        "adresu e-mail ani numeru telefonu.",
      "Preferencje konta: motyw, sposób wyświetlania nazw drużyn i ulubione ligi.",
      "Aktywność w typerach: kupony i ich nogi, typy w Typerze LM, wybory " +
        "długoterminowe oraz zapis zmian tych typów.",
      "Cookie sesji ekstrabet_token, potrzebne do utrzymania logowania.",
      "Adres IP i logi serwera przy korzystaniu z aplikacji.",
      "Treść wiadomości wysyłanych na czacie.",
      "Kopie danych konta znajdują się też w backupie bazy.",
    ],
  },
  {
    id: "cele",
    title: "Cele przetwarzania",
    paragraphs: [
      "Dane służą do logowania, działania zaproszonego konta, rankingu " +
        "typerów i konkursu Typer LM, obsługi czatu oraz bezpieczeństwa serwisu.",
      "Podstawą jest udział w zamkniętym projekcie na zaproszenie oraz " +
        "uzasadniony interes w utrzymaniu bezpieczeństwa logowania i logów. " +
        "Danych nie używamy do marketingu.",
    ],
  },
  {
    id: "przechowywanie",
    title: "Gdzie dane są przechowywane",
    paragraphs: [
      "Konta i dane aplikacji są w bazie MySQL na serwerze VPS. Hasło jest " +
        "zapisane wyłącznie jako hash.",
      "Cookie sesji jest ustawiane tylko dla hosta aplikacji, bez atrybutu Domain.",
      "Backup bazy jest szyfrowany. Retencja: 7 kopii dziennych, 4 tygodniowe " +
        "i 6 miesięcznych.",
      "Logi kontenerów mają rotację Compose. Logi serwera WWW mogą zawierać " +
        "adres IP i są trzymane przez operatora hosta.",
    ],
  },
  {
    id: "odbiorcy",
    title: "Odbiorcy danych",
    paragraphs: [
      "Dane mogą trafić do hostingu VPS oraz do Cloudflare, jeśli DNS albo " +
        "proxy tej usługi jest włączone.",
      "Przy korzystaniu z czatu treść wiadomości jest wysyłana do OpenRouter.",
      "Danych nie sprzedajemy.",
    ],
  },
  {
    id: "czas",
    title: "Jak długo dane są przechowywane",
    paragraphs: [
      "Konto jest trzymane do usunięcia albo dezaktywacji na prośbę użytkownika.",
      "Sesja logowania trwa do 24 godzin.",
      "Backup jest przechowywany według retencji: 7 dni, 4 tygodnie i 6 miesięcy.",
      "Czat nie jest archiwizowany w bazie EkstraBet. Dalsze przechowywanie " +
        "treści zależy od OpenRouter.",
    ],
  },
  {
    id: "prawa",
    title: "Prawa użytkownika",
    paragraphs: [
      "Przysługuje prawo dostępu, sprostowania, usunięcia, ograniczenia " +
        "przetwarzania i sprzeciwu, a także skarga do Prezesa UODO.",
      "Żądania realizujemy po kontakcie z administratorem. Usunięcie konta " +
        "wykonuje administrator ręcznie. Dezaktywacja w panelu nie kasuje " +
        "wiersza konta.",
    ],
  },
  {
    id: "dobrowolnosc",
    title: "Dobrowolność podania danych",
    paragraphs: [
      "Konto powstaje tylko z zaproszenia. Podanie danych konta jest " +
        "dobrowolne, ale bez konta nie ma dostępu do aplikacji poza tą " +
        "stroną i logowaniem.",
    ],
  },
];
