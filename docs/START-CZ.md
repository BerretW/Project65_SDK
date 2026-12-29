# Začínáme s Project65 SDK

SDK je pro domácí počítač s 65C02, AppartusOS a rozšířenou bankovanou RAM. PicoVGA potřebujeme pouze pro grafiku (ne pro první program přes sériovou linku).

## Instalace a první program

1. Nainstaluj Python 3.9+ a cc65. Přidej složku s ca65, ld65 a cc65 na PATH.
2. Stáhni SDK:

```powershell
git clone https://github.com/BerretW/Project65_SDK.git
cd Project65_SDK
python sdk.py check
.\build.bat hello
```

3. Soubor `build/HELLO.P65` nahraj přes Studio nebo zkopíruj do kořene SD karty.
4. V SHELL.P65 spusť `XRUN SD:/HELLO.P65`, případně po sériovém přenosu `XRUN HELLO`.

Výsledek: `HELLO FROM P65`, potom `EXRAM OK`.

## Vlastní aplikace

```powershell
python sdk.py new MYAPP projects/myapp
python sdk.py build projects/myapp
python sdk.py inspect build/MYAPP.P65
```

Uprav `main.asm` a opakuj sestavení. Při vývoji nezapomeň před novým nahráním odstranit starou verzi příkazem `XDEL MYAPP`. P65 soubory mají hlavičku, logické banky, vstupní adresu a kontrolní CRC32.

## Doporučené pořadí příkladů

1. HELLO – výpis přes ROM a návrat instrukcí RTS.
2. HELLOC – jednoduché C s cc65.
3. BANKDEMO – volání z jedné banky do druhé.
4. FILEREAD – práce se souborovým systémem přes VFS.
5. ASSET – sprite a paleta z Asset Editoru.
6. STARHUNT – sběr tří hvězd; WASD po sériové lince, Q pro ukončení.
7. GUESS.BAS – jednoduchá logická hra v BASICu.

Kompletní sestavení: `python sdk.py build all`.

[Programování](PROGRAMMING.md) · [Vývoj her](GAMES.md) · [Asset Editor](ASSETS.md) · [Kompatibilita](COMPATIBILITY.md)
