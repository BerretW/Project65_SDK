#include "p65.h"

int main(void)
{
    unsigned char i;
    p65_puts("HELLO FROM C\r\n");
    for (i = 0; i < 3; ++i) {
        p65_putc('0' + i);
        p65_putc(' ');
    }
    p65_puts("\r\n");
    return 0;
}
