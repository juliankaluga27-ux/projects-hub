# Katalog projektów

Katalog pobiera dane o wydaniach z GitHub Releases. Preferuje najnowsze stabilne wydanie. Jeśli projekt ma tylko wydania przedpremierowe, pokazuje je z oznaczeniem. Wersje lokalne mają osobne oznaczenie, a projekty bez potwierdzonego kodu lub plików do pobrania pozostają widoczne na liście.

## Edycja i publikacja

1. Zaktualizuj `catalog.json`. Pole `owner` w rekordzie projektu może wskazać innego właściciela repozytorium.
2. Po uruchomieniu źródeł Cydia i iOSign wpisz ich działające adresy w sekcji `distribution`.
3. W repozytorium GitHub wybierz **Settings → Pages → Source → GitHub Actions**. Workflow odświeża stronę po aktualizacji gałęzi `main` oraz co godzinę.
4. Wydanie projektu opublikowane na GitHubie pojawi się przy następnym odświeżeniu. Ręczne odświeżenie jest dostępne w zakładce **Actions**.

`GITHUB_TOKEN` używa wbudowanych uprawnień GitHub Actions. Lista może pobierać metadane publicznych repozytoriów. Przy przeniesieniu projektu z repozytorium prywatnego pokazuj publiczne pliki dopiero po uzyskaniu zgody na ich publikację.

## Sprawdzenie lokalne

```sh
python3 -m unittest -v
python3 generate.py --offline
python3 -m http.server --directory site 8000
```

W trybie offline katalog generuje się z danych zapisanych w konfiguracji.
