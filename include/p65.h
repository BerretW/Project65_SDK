#ifndef P65_H
#define P65_H

/* Small cc65 SDK bridge. No hosted stdio, heap, argv, or OS C library. */
void __fastcall__ p65_putc(unsigned char c);
void __fastcall__ p65_puts(const char *text);
unsigned char p65_getc(void);
unsigned char p65_scan(void);

#endif
