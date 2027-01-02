#ifndef P65_JOYSTICK_H
#define P65_JOYSTICK_H
/* Project65 JP1 standard: CS3 $C030, bits 7..2 R,D,L,U,A,B, active low.
 * Override only for explicitly non-standard, documented hardware. */
#ifndef P65_JOY_PORT
#define P65_JOY_PORT 0xC030u
#endif
#ifndef P65_JOY_RIGHT
#define P65_JOY_RIGHT 0x80u
#endif
#ifndef P65_JOY_DOWN
#define P65_JOY_DOWN 0x40u
#endif
#ifndef P65_JOY_LEFT
#define P65_JOY_LEFT 0x20u
#endif
#ifndef P65_JOY_UP
#define P65_JOY_UP 0x10u
#endif
#ifndef P65_JOY_A
#define P65_JOY_A 0x08u
#endif
#ifndef P65_JOY_B
#define P65_JOY_B 0x04u
#endif
#define P65_JOY_MASK (P65_JOY_RIGHT|P65_JOY_DOWN|P65_JOY_LEFT|P65_JOY_UP|P65_JOY_A|P65_JOY_B)
#define p65_joy_read() ((unsigned char)(~(*(volatile unsigned char*)P65_JOY_PORT) & P65_JOY_MASK))
#endif
