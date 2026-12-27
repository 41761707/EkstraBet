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
      "Administratorem danych strony EkstraBet jest osoba posługująca się pseudonimem Radikey, " +
      "Miejsce do kontaktu: https://x.com/Radikey2115",
    ],
  },
  {
    id: "zakres",
    title: "Jakie dane są przetwarzane",
    paragraphs: [
      "Konto: login, hash hasła, nazwa wyświetlana, publiczny identyfikator, " +
        "daty utworzenia i ostatniej modyfikacji. Aplikacja nie zbiera " +
        "żadnych danych typu adres-email, numer telefonu, miejsce zamieszkania, daty urodzenia.",
      "Preferencje konta: motyw, sposób wyświetlania nazw drużyn i ulubione ligi.",
      "Aktywność w typerach: kupony i ich zdarzenia, typy w specjalnych grach nazywanych typerami",
      "Cookie sesji ekstrabet_token, potrzebne do utrzymania logowania.",
      "Adres IP i logi serwera przy korzystaniu z aplikacji.",
      "Treść wiadomości wysyłanych na czacie z czatbotem.",
      "Kopie danych konta znajdują się też w backupie bazy.",
    ],
  },
  {
    id: "cele",
    title: "Cele przetwarzania",
    paragraphs: [
      "Dane służą do poprawnej obsługi konta użytkownika oraz do tworzenia rankingów " +
        "typerów i konkursów typerskich. Dodatkowo informacje o historii czatu są niezbędne do tworzenia kontekstowych odpowiedzi agenta.",
      "Podstawą jest udział w zamkniętym projekcie (invite-only). Danych nie używamy do marketingu, ani nie udostepniamy żadnym niepowołwanym osobom trzecim.",
    ],
  },
  {
    id: "przechowywanie",
    title: "Gdzie dane są przechowywane",
    paragraphs: [
      "Konta i dane aplikacji są w bazie MySQL na serwerze VPS. Hasło jest " +
        "zapisane wyłącznie jako hash.",
      "Cookie sesji jest ustawiane tylko dla hosta aplikacji.",
      "Backup bazy jest szyfrowany. Retencja: 7 kopii dziennych, 4 tygodniowe " +
        "i 6 miesięcznych.",
      "Logi serwera WWW zawierają adres IP i są trzymane przez operatora hosta.",
    ],
  },
  {
    id: "odbiorcy",
    title: "Odbiorcy danych",
    paragraphs: [
      "Podmiot hostujący VPS: cookie sesji, " +
        "treść czatu, logi z adresem IP oraz baza MySQL z lokalnym backupem.",
      "Cloudflare: adres IP, cookie sesji oraz treść żądań i odpowiedzi HTTPS, " +
        "w tym logowanie i wiadomości wysyłane na czacie.",
      "OpenRouter: treść wiadomości,  dane sportowe " +
        "pobrane przez asystenta EkstraBet."
    ],
  },
  {
    id: "czas",
    title: "Jak długo dane są przechowywane",
    paragraphs: [
      "Konto jest utrzymywane w serwisie aż do usunięcia albo dezaktywacji na prośbę użytkownika.",
      "Sesja logowania trwa do 24 godzin.",
    ],
  },
  {
    id: "prawa",
    title: "Prawa użytkownika",
    paragraphs: [
      "Użytkownikowi przysługuje prawo dostępu do konta, oraz jego usunięcia bądź tymczasowego zawieszenia.",
      "Żądania realizujemy po kontakcie z administratorem. (patrz: Administrator)"
    ],
  },
  {
    id: "dobrowolnosc",
    title: "Dobrowolność podania danych",
    paragraphs: [
      "Konto powstaje tylko na podstawie otrzymanego zaproszenia. Podanie danych konta jest w pełni " +
        "dobrowolne"
    ],
  },
];
