# Zasady rozwoju i publikacji

- GitHub przechowuje kod, historię zmian i wydania. Każdy nowy projekt dostaje własne repozytorium i opis zgodności systemowej.
- Rób commity odpowiadające konkretnym zmianom. Zachowuj historię. Istniejące projekty aktualizuj przez gałęzie i przegląd zmian. Przed migracją zachowaj kopię lub gałąź odzyskiwania.
- Nie usuwaj istniejących funkcji bez zgody właściciela. Zapisuj wersje, zmiany, instrukcje w README i sposób powrotu do wcześniejszego wydania.
- Stabilne i sprawdzone paczki publikuj w GitHub Releases. Wersje testowe oznaczaj jako prerelease. Wynik testów symulatora lub przeglądarki opisuj oddzielnie od testu na fizycznym urządzeniu.
- Przed publikacją IPA sprawdź architekturę, minimalne wersje i wymagane podpisanie. Przed publikacją DEB sprawdź architekturę i wariant rootful lub rootless.
- Repozytoria prywatne pozostają prywatne. Nie zapisuj sekretów w kodzie ani w plikach wydania. Publikacja korzysta z uprawnień zawężonych do danego zadania.
- Dodaj nowe publiczne repozytorium do katalogu i odpowiednich źródeł dystrybucji. Brakujący kod oznacz jako wymagający uzupełnienia. Nie deklaruj działającej integracji przed sprawdzeniem formatu oraz adresu.
