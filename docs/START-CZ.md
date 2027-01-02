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

3. Na V12 soubor nahraj přes Studio do `EE0:/HELLO.P65` (SHELL RECV). Na V11 jej můžeš zkopírovat na SD.
4. V SHELL.P65 spusť `XRUN EE0:/HELLO.P65` (V11: `XRUN SD:/HELLO.P65`), případně po sériovém přenosu `XRUN HELLO`.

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

## Kde hledat funkce ROM a adresy

- [ROM API – kompletní katalog](ROM-REFERENCE.md): adresy od $FF00, parametry v A/X/Y, příznak carry, dostupnost dle ROM profilu, VFS a volání modulů.
- [Paměťová a I/O mapa](MEMORY-MAP.md): kam ukládat data, zero page, volná RAM, banky, ACIA, VIA, PicoVGA a vektory.
- [kernel_api.inc](../include/kernel_api.inc): konstanty a makra pro assembler; není nutné opisovat adresy.

Pro V12 používej jediný produkční kernel APPARTUS_OS.bin, u starší V11 profil F. [Průvodce V12](V12.md) popisuje boot a SPI NOR; [I/O knihovna](IO.md) joystick a audio. Sériový výpis: ROM_PUTS ($FF0C); VGA: PICO_PUTC ($FF60); časovač: OS_TICK_READ ($FF6C); soubory: OS_VFS ($FFB4). Pozor: VFS a rozšířené funkce nejsou dostupné ve všech ROM, ověř ABI, signatury a backend.

- [PicoVGA – programátorská reference](PICOVGA.md): všechny registry, grafické pakety, formát 1024 dlaždic, sprity, palety, audio a SD.
- [Programátorský tahák](PROGRAMMER-SHEET.md): rychlý přehled adres ROM a grafického čipu, bitů a paketů pro práci vedle editoru.
