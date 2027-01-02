#include "p65.h"
#include "p65_joystick.h"
#include "p65_audio.h"
int main(void)
{
    unsigned char prev=255, joy, c, audible=0;
    const char* hex="0123456789ABCDEF";
    p65_puts("CS3: Q QUITS, T TONE (AUDIO BOARD ONLY), S STOP\r\n");
    for (;;) {
        joy=p65_joy_read();
        if (joy!=prev) {
            p65_putc(hex[joy>>4]); p65_putc(hex[joy&15]); p65_puts("\r\n");
            prev=joy;
        }
        c=p65_scan();
        if (c=='Q' || c=='q') break;
        if ((c=='T'||c=='t') && (*(volatile unsigned char*)0xC0FFu)==0xA6) {
            p65_audio_all_off(); p65_audio_master(1);
            p65_audio_voice(0,440,0x33,P65_AUDIO_TONE); audible=1;
        }
        if ((c=='S'||c=='s') && audible) {
            p65_audio_all_off(); p65_audio_master(0); audible=0;
        }
    }
    if (audible) { p65_audio_all_off(); p65_audio_master(0); }
    return 0;
}
